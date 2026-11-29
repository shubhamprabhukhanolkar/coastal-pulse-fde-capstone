import json
import html
from datetime import datetime
from types import SimpleNamespace
from zoneinfo import ZoneInfo
from unittest.mock import AsyncMock, patch
import httpx
import pytest
from sqlalchemy import select
from app.main import app
from app.config import settings
from app.db import Session
from app.models import Presentation, WormRecord
from app.seed import snapshot, bundle_lines
from app.benchmark import mock_doc
from app.agents.evidence import scan_fields, validate_fields, attach_fields, goods_relation
from app.agents.extractor import ExtractorCrossDocAgent
from app.agents.critic import CritiqueAgent
from app.agents.sanctions import SanctionsPreScreenService
from app.agents.field_extractor import CitedFieldExtractionAgent
from app.agents.semantic_checker import SemanticComparisonAgent
from app.services.prompt_registry import PromptRegistry
from app.services.prototype_workflow import queue_status
from app.services.llm_router import LLMGatewayRouter
from app.services import demo_bundles
from app.agents.intake import IntakeSandboxGate, identify_doc

@pytest.fixture
async def client():
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url='http://local') as c: yield c

async def auth(client, persona='checker'):
    response = await client.post('/api/v1/auth/login', json={'persona': persona})
    return {'Authorization': 'Bearer ' + response.json()['access_token']}

def fixture_docs():
    snap = snapshot('Synthetic Exporter')
    docs = [mock_doc(kind, lines) for kind, lines in bundle_lines(snap['exporter'], snap['goods_description']).items()]
    for doc in docs:
        for page in doc.pages: page['sandbox'] = '<UNTRUSTED_TRADE_DOC>' + html.escape(page['text']) + '</UNTRUSTED_TRADE_DOC>'
    return snap, docs

def test_equivalent_goods_and_numeric_formatting_do_not_create_noise():
    snap, docs = fixture_docs()
    docs[0] = mock_doc('Commercial Invoice', ['Goods: Knitted garments made from 100% cotton', 'Weight kg: 2,500.00', 'Units: 1000.0'])
    assert goods_relation('Knitted garments made from 100% cotton', snap['goods_description']) == 'MATCH'
    flags, gaps = ExtractorCrossDocAgent().diagnostic(snap, docs)
    assert not flags and not gaps
    assert goods_relation('Precision shafts Grade 41Cr4', 'Precision shafts Grade 42CrMo4') == 'DIFFERENCE'
    assert goods_relation('Cotton knitted shirts', 'Cotton knitted garments') == 'UNCERTAIN'

def test_critic_rejects_irrelevant_and_equivalent_goods_evidence():
    doc = mock_doc('Commercial Invoice', ['Applicant: Meridian Imports Limited', 'Goods: 100% cotton knitted garments'])
    flag = {'kind': 'GOODS_MISMATCH', 'title': 'Unsupported claim', 'article': '18(c)', 'doc_name': doc.name,
        'page_number': 1, 'verbatim_quote': 'Applicant: Meridian Imports Limited', 'lc_clause': '100% cotton knitted garments', 'source': 'TEXT_LLM'}
    assert CritiqueAgent().inspect(flag, [doc])[0] is None
    assert CritiqueAgent().inspect({**flag, 'verbatim_quote': 'Goods: 100% cotton knitted garments'}, [doc])[0] is None
    bl = mock_doc('Bill of Lading', ['Goods: Steel shafts'])
    assert CritiqueAgent().inspect({**flag, 'doc_name': bl.name, 'verbatim_quote': 'Goods: Steel shafts'}, [bl])[0] is None

def test_extraction_rejects_invented_values_wrong_field_binding_and_duplicates():
    doc = mock_doc('Bill of Lading', ['Port of Loading: Chennai', 'Applicant: Meridian', 'On board date: 18 November 2026', 'Endorsement: Missing'])
    fields = scan_fields([doc])
    accepted, errors = validate_fields(fields, [doc])
    assert not errors and next(f for f in accepted if f['key'] == 'On board date')['normalized_value'] == '2026-11-18'
    wrong = {**fields[1], 'key': 'Goods'}
    assert validate_fields([wrong], [doc])[1]
    invented = {**fields[0], 'value': 'Singapore'}
    assert validate_fields([invented], [doc])[1]
    assert validate_fields(fields + [fields[0]], [doc])[1]


def test_cross_document_ai_finding_requires_relevant_counterpart():
    invoice = mock_doc('Commercial Invoice', ['Weight kg: 2500', 'Applicant: Meridian'])
    packing = mock_doc('Packing List', ['Weight kg: 2600'])
    flag = {'kind': 'ENDORSEMENT_CROSSDOC', 'title': 'Packing weight differs', 'article': '14(d)',
        'doc_name': packing.name, 'page_number': 1, 'verbatim_quote': 'Weight kg: 2600', 'lc_clause': 'Invoice weight 2500', 'source': 'TEXT_LLM'}
    assert CritiqueAgent().inspect(flag, [invoice, packing])[0] is None
    related = {'doc_name': invoice.name, 'page_number': 1, 'verbatim_quote': 'Applicant: Meridian'}
    assert CritiqueAgent().inspect({**flag, 'related_evidence': [related]}, [invoice, packing])[0] is None
    assert CritiqueAgent().inspect({**flag, 'related_evidence': [{**related, 'verbatim_quote': 'Weight kg: 2500'}]}, [invoice, packing])[0]


async def test_independent_semantic_critic_can_withhold_a_quoted_claim(monkeypatch):
    snap, docs = fixture_docs()
    docs[0] = mock_doc('Commercial Invoice', ['Goods: Precision steel shafts Grade 42CrMo4'])
    flag = {'kind': 'GOODS_MISMATCH', 'title': 'Potential goods difference', 'article': '18(c)',
        'doc_name': docs[0].name, 'page_number': 1, 'verbatim_quote': 'Goods: Precision steel shafts Grade 42CrMo4',
        'lc_clause': snap['goods_description'], 'source': 'TEXT_LLM'}
    monkeypatch.setattr(PromptRegistry, 'active', AsyncMock(return_value=SimpleNamespace(content='Compare evidence only', version='test')))
    meta = {'mode': 'LIVE', 'provider': 'MOCK'}
    gateway = AsyncMock(side_effect=[({'findings': [flag], 'checked_types': ['GOODS_MISMATCH', 'MISSING_ENDORSEMENT', 'CROSS_DOCUMENT'], 'gaps': []}, meta),
        ({'decisions': [{'index': 0, 'supported': False, 'reason': 'Independent mocked review withheld this claim'}]}, meta)])
    monkeypatch.setattr(LLMGatewayRouter, 'call', gateway)
    accepted, gaps, _, _, rejected = await SemanticComparisonAgent().run(None, SimpleNamespace(snapshot=snap, centre_id=1), docs, scan_fields(docs))
    assert not accepted and gaps and len(rejected) == 1 and gateway.await_count == 2

@pytest.mark.parametrize('label', ['Port of Loading', 'Port of Discharge', 'Loading port', 'Transshipment port'])
async def test_sanctions_port_aliases_and_source_citations(label):
    doc = mock_doc('Bill of Lading', [label + ': SYNTHETIC BLOCKED'])
    screening = await SanctionsPreScreenService().screen([doc], {'exporter': 'Synthetic Exporter'})
    assert screening['potential_hit'] and not screening['auto_cleared']
    assert screening['entities'][-1]['verbatim_quote'] == label + ': SYNTHETIC BLOCKED'
    assert screening['entities'][-1]['page_number'] == 1

async def test_sanctions_bare_imo_is_screened():
    result = await SanctionsPreScreenService().screen([mock_doc('Bill of Lading', ['IMO: 9074729'])], {'exporter': 'Synthetic Exporter'})
    assert result['potential_hit']

def test_simulated_sla_excludes_weekend_and_is_not_measured_time_savings():
    zone = ZoneInfo('Asia/Kolkata')
    lc = SimpleNamespace(created_at=datetime(2026, 11, 27, 17, tzinfo=zone), snapshot={}, attested=False)
    result = queue_status(lc, datetime(2026, 11, 30, 10, tzinfo=zone))
    assert result['age_business_minutes'] == 120
    assert result['due_at'].startswith('2026-11-30T17:00')
    assert result['simulation'] and result['sla_status'] == 'ON_TRACK'
    assert queue_status(lc, datetime(2026, 12, 1, 10, tzinfo=zone))['sla_status'] == 'OVERDUE'

async def test_synthetic_ai_scope_never_enables_ordinary_uploads(monkeypatch):
    cfg = settings()
    monkeypatch.setattr(cfg, 'synthetic_precheck_live', True)
    monkeypatch.setattr(cfg, 'gemini_api_key', 'test-not-real')
    lc = SimpleNamespace(snapshot={}, centre_id=1)
    with patch('app.services.llm_router.genai.Client') as provider:
        result, meta = await LLMGatewayRouter().call(None, lc=lc, centre_id=1, action='synthetic_fields', system='test', prompt='test', schema=SimpleNamespace())
    assert result is None and meta['mode'] == 'DIAGNOSTIC'
    provider.assert_not_called()

async def test_field_agent_has_one_bounded_correction_attempt(monkeypatch):
    snap, docs = fixture_docs()
    fields = scan_fields(docs)
    cfg = SimpleNamespace(snapshot=snap, centre_id=1)
    bad = [dict(fields[0], verbatim_quote='invented source')]
    gateway = AsyncMock(side_effect=[({'fields': bad, 'gaps': []}, {'mode': 'LIVE', 'provider': 'MOCK'}), ({'fields': fields, 'gaps': []}, {'mode': 'LIVE', 'provider': 'MOCK'})])
    monkeypatch.setattr(LLMGatewayRouter, 'call', gateway)
    extracted, gaps, meta = await CitedFieldExtractionAgent().run(None, cfg, docs, ai_demo=True)
    assert not gaps and meta['attempts'] == 2 and extracted
    assert gateway.await_count == 2
    gateway.reset_mock(side_effect=True)
    gateway.return_value = ({'fields': bad, 'gaps': []}, {'mode': 'LIVE', 'provider': 'MOCK'})
    _, gaps, meta = await CitedFieldExtractionAgent().run(None, cfg, docs, ai_demo=True)
    assert gaps and meta['attempts'] == 2 and gateway.await_count == 2

async def test_agentic_api_cited_fields_semantics_critic_and_preserved_original(client, monkeypatch):
    catalog = demo_bundles.catalog()
    bundle = next(b for b in catalog['bundles'] if b['number'] == '04')
    _, _, staged = demo_bundles.load_bundle(bundle['id'])
    docs = []
    for name, content in staged:
        indexed = IntakeSandboxGate().extract(content, name)
        docs.append(SimpleNamespace(name=name, doc_type=identify_doc(indexed['pages']), pages=indexed['pages']))
    fields = scan_fields(docs)
    snap = snapshot('Pune Precision Auto', 'Precision steel shafts Grade 41Cr4')
    flags, _ = ExtractorCrossDocAgent().diagnostic(snap, docs)
    actions = []
    async def call(self, db, **kwargs):
        actions.append(kwargs['action'])
        meta = {'mode': 'LIVE', 'provider': 'MOCK', 'model': 'mock-text'}
        if kwargs['action'] == 'synthetic_fields': return {'fields': fields, 'gaps': []}, meta
        if kwargs['action'] == 'synthetic_semantics':
            return {'findings': flags, 'checked_types': ['GOODS_MISMATCH', 'MISSING_ENDORSEMENT', 'CROSS_DOCUMENT'], 'gaps': []}, meta
        if kwargs['action'] == 'synthetic_critic':
            return {'decisions': [{'index': i, 'supported': True, 'reason': 'Mocked, material cited difference'} for i in range(len(flags))]}, meta
        raise AssertionError(kwargs['action'])
    monkeypatch.setattr(settings(), 'synthetic_precheck_live', True)
    monkeypatch.setattr(LLMGatewayRouter, 'call', call)
    h = await auth(client)
    original = (await client.get('/api/v1/presentations/LC-DEMO-20261128-04', headers=h)).json()
    response = await client.post('/api/v1/demo-bundles/analyze', headers=h, json={'bundle_id': bundle['id']})
    events = [json.loads(line[6:]) for line in response.text.splitlines() if line.startswith('data: ')]
    assert events[-1]['event'] == 'complete', events
    assert events[-1]['lane'] == 'CITED_PRECHECK'
    result = (await client.get('/api/v1/presentations/' + events[-1]['lc_id'], headers=h)).json()
    assert result['id'] != original['id'] and not result['attested']
    assert result['snapshot']['ai_mode'] == 'LIVE'
    assert actions == ['synthetic_fields', 'synthetic_semantics', 'synthetic_critic']
    assert len(result['findings']) == 2 and len(result['evidence']['rows']) == 11
    assert all(f['source'] == 'TEXT_LLM' for f in result['evidence']['fields'])
    assert any(r['label'] == 'Invoice goods' and r['status'] == 'POTENTIAL_DIFFERENCE' for r in result['evidence']['rows'])
    assert any(t['agent'] == 'SemanticEvidenceCritic' for t in result['trace'])
    assert (await client.get('/api/v1/presentations/' + original['id'], headers=h)).json()['findings'] == original['findings']
    async with Session() as db:
        audit = (await db.scalars(select(WormRecord).where(WormRecord.lc_id == result['id']))).one()
        assert audit.payload['lc_read_api_snapshot']['extracted_fields']

async def test_ai_unavailable_routes_manual_and_assignments_are_scoped(client, monkeypatch):
    h = await auth(client)
    bundle = demo_bundles.catalog()['bundles'][0]['id']
    assert (await client.post('/api/v1/demo-bundles/analyze', headers=h, json={'bundle_id': bundle})).status_code == 503
    monkeypatch.setattr(settings(), 'synthetic_precheck_live', True)
    monkeypatch.setattr(LLMGatewayRouter, 'call', AsyncMock(return_value=(None, {'mode': 'DIAGNOSTIC', 'provider': 'LOCAL'})))
    response = await client.post('/api/v1/demo-bundles/analyze', headers=h, json={'bundle_id': bundle})
    done = [json.loads(line[6:]) for line in response.text.splitlines() if line.startswith('data: ')][-1]
    assert done['lane'] == 'STANDARD_MANUAL_QUEUE'
    lc_id = done['lc_id']
    route = '/api/v1/presentations/' + lc_id + '/assign'
    result = await client.post(route, headers=h, json={'checker_id': 'demo-leela'})
    assert result.status_code == 200 and result.json()['queue_simulation']['assignment']['name'] == 'Leela Menon'
    assert (await client.post(route, headers=h, json={'checker_id': 'unknown'})).status_code == 400
    assert (await client.post('/api/v1/presentations/LC-2026-9901/assign', headers=h, json={'checker_id': 'demo-leela'})).status_code == 404
    executive = await auth(client, 'ciso')
    assert (await client.post(route, headers=executive, json={'checker_id': 'demo-leela'})).status_code == 403
    assert (await client.post(route, headers=h, json={'checker_id': None})).status_code == 200
    async with Session() as db:
        records = (await db.scalars(select(WormRecord).where(WormRecord.lc_id == lc_id, WormRecord.event == 'SIMULATED_ASSIGNMENT'))).all()
        assert len(records) == 2


async def test_rendered_golden_pdf_set_matches_capstone_composition(client):
    h = await auth(client, 'cro')
    response = await client.post('/api/v1/benchmark/pdfs', headers=h, json={})
    assert response.status_code == 200
    report = response.json()
    assert report['composition'] == {'clean': 16, 'discrepant': 29, 'adversarial': 5}
    assert report['passed'] == report['bundles'] == 50
    assert report['injection_blocks'] == 5 and not report['live_model_evaluated']
    assert report['precision'] == report['recall'] == report['groundedness'] == 1
