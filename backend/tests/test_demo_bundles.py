"""Exercise the supplied PDFs through the same persisted intake path as uploads."""
import hashlib
import json
from datetime import datetime, timezone
from unittest.mock import AsyncMock

import httpx
import pytest
from sqlalchemy import select

from app.auth import token
from app.db import Session
from app.main import app
from app.models import User, WormRecord
from app.services import demo_bundles
from app.services.audit import sign

ROOT = demo_bundles.BUNDLE_ROOT
MANIFEST = json.loads((ROOT / 'manifest.json').read_text(encoding='utf-8'))


@pytest.fixture
async def client():
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url='http://local') as client:
        yield client


async def headers(client, persona='checker'):
    response = await client.post('/api/v1/auth/login', json={'persona': persona})
    return {'Authorization': 'Bearer ' + response.json()['access_token']}


async def test_demo_catalog_auth_scope_and_invalid_ids(client):
    assert (await client.get('/api/v1/demo-bundles')).status_code == 401
    checker = await headers(client)
    response = await client.get('/api/v1/demo-bundles', headers=checker)
    assert response.status_code == 200
    data = response.json()
    assert data['as_of_date'] == '2026-11-28'
    assert len(data['bundles']) == 25
    assert sum(b['file_count'] for b in data['bundles']) == 177
    assert all('expected_triage_lane' not in b for b in data['bundles'])
    for identifier in ('../../.env', 'unknown'):
        assert (await client.post('/api/v1/demo-bundles/import', headers=checker,
                                  json={'bundle_id': identifier})).status_code == 404
    executive = await headers(client, 'cfo')
    assert (await client.get('/api/v1/demo-bundles', headers=executive)).status_code == 403
    assert (await client.post('/api/v1/demo-bundles/import', headers=executive,
                              json={'bundle_id': data['bundles'][0]['id']})).status_code == 403
    async with Session() as db:
        other_user = await db.get(User, 'checker2')
        other = {'Authorization': 'Bearer ' + token(other_user)}
    assert (await client.get('/api/v1/demo-bundles', headers=other)).json()['bundles'] == []
    assert (await client.post('/api/v1/demo-bundles/import', headers=other,
                              json={'bundle_id': data['bundles'][0]['id']})).status_code == 404


@pytest.mark.parametrize('case', MANIFEST['bundles'], ids=lambda case: case['folder'].split('__')[0])
async def test_demo_import_real_pdfs_findings_and_signed_audit(client, monkeypatch, case):
    import app.main
    from app.services.llm_router import LLMGatewayRouter
    # The fixture replay remains valid after expiry; ordinary uploads still use today's date.
    class FutureDateTime(datetime):
        @classmethod
        def now(cls, tz=None):
            value = datetime(2027, 2, 1, 8, tzinfo=timezone.utc)
            return value.astimezone(tz) if tz else value.replace(tzinfo=None)
    monkeypatch.setattr(app.main, 'datetime', FutureDateTime)
    gateway = AsyncMock(side_effect=AssertionError('Demo intake must remain local'))
    monkeypatch.setattr(LLMGatewayRouter, 'call', gateway)
    auth = await headers(client)
    response = await client.post('/api/v1/demo-bundles/import', headers=auth, json={'bundle_id': case['folder']})
    assert response.status_code == 200
    events = [json.loads(line[6:]) for line in response.text.splitlines() if line.startswith('data: ')]
    done = events[-1]
    assert done['event'] == 'complete', events
    assert done['lane'] == case['expected_triage_lane']
    detail = (await client.get('/api/v1/presentations/' + done['lc_id'], headers=auth)).json()
    assert {f['kind'] for f in detail['findings']} == set(case['expected_finding_kinds'])
    assert detail['snapshot']['presentation_date'] == MANIFEST['generated_as_of_date']
    assert detail['snapshot']['read_api_source_lc_id'] == case['source_lc_id_to_select_in_queue_upload']
    assert detail['snapshot']['synthetic_demo']['bundle_id'] == case['folder']
    assert detail['exporter'] == case['folder'].split('__')[0][3:].replace('_', ' ')
    assert not detail['attested'] and detail['active_review_seconds'] == 0
    if done['lane'] == 'SECURITY_BLOCKED':
        assert not detail['documents'] and 'injection' in done['reason'].lower()
    else:
        assert len(detail['documents']) == case['file_count']
        assert any(e.get('agent') == 'CritiqueAgent' for e in events)
    for finding in detail['findings']:
        doc = next(d for d in detail['documents'] if d['name'] == finding['doc_name'])
        page = next(p for p in doc['pages'] if p['page_number'] == finding['page_number'])
        assert finding['verbatim_quote'] in page['lines'][finding['line_number'] - 1]
    if detail['documents']:
        doc = detail['documents'][0]
        pdf = await client.get('/api/v1/documents/' + doc['id'] + '/pdf', headers=auth)
        assert pdf.status_code == 200
        assert hashlib.sha256(pdf.content).hexdigest() == doc['sha256']
    async with Session() as db:
        records = (await db.scalars(select(WormRecord).where(WormRecord.lc_id == done['lc_id']))).all()
        assert len(records) == 1
        record = records[0]
        assert record.signature == sign(record.payload)
        assert record.payload['lc_read_api_snapshot']['synthetic_demo']['bundle_id'] == case['folder']
        assert record.payload['model_calls'] == []
    gateway.assert_not_awaited()


async def test_missing_or_invalid_demo_catalog_fails_safely(client, monkeypatch, tmp_path):
    monkeypatch.setattr(demo_bundles, 'BUNDLE_ROOT', tmp_path)
    auth = await headers(client)
    assert (await client.get('/api/v1/demo-bundles', headers=auth)).json()['bundles'] == []
    manifest = {**MANIFEST, 'bundles': [{**MANIFEST['bundles'][0], 'folder': '../outside'}]}
    (tmp_path / 'manifest.json').write_text(json.dumps(manifest), encoding='utf-8')
    assert (await client.get('/api/v1/demo-bundles', headers=auth)).status_code == 503


async def test_previously_submitted_cases_are_ready_on_first_queue_load(client, monkeypatch):
    from app.seed import seed_customer_submissions
    from app.services import presentation_intake
    from app.models import Document
    auth = await headers(client)
    response = await client.get('/api/v1/presentations', headers=auth)
    rows = {row['id']: row for row in response.json()}
    for case in MANIFEST['bundles']:
        identifier = 'LC-DEMO-20261128-' + case['folder'][:2]
        row = rows[identifier]
        assert row['snapshot']['synthetic_demo']['preloaded_submission'] is True
        assert row['snapshot']['synthetic_demo']['submitted_at'].startswith('2026-11-28T')
        assert row['snapshot']['read_api_source_lc_id'] == case['source_lc_id_to_select_in_queue_upload']
        assert row['triage_lane'] == case['expected_triage_lane']
        assert not row['attested'] and row['active_review_seconds'] == 0
        assert row['document_count'] == (0 if row['triage_lane'] == 'SECURITY_BLOCKED' else case['file_count'])
        detail = (await client.get('/api/v1/presentations/' + identifier, headers=auth)).json()
        assert {f['kind'] for f in detail['findings']} == set(case['expected_finding_kinds'])
        assert all(f['status'] == 'PENDING' for f in detail['findings'])
        if row['triage_lane'] != 'SECURITY_BLOCKED':
            assert any(step['agent'] == 'TriageRouter' and step['status'] == 'DONE' for step in row['trace'])
            assert all(doc['pages'] for doc in detail['documents'])
    # Restarting the demo must preserve completed extraction, analyst work and audit history.
    process = AsyncMock(side_effect=AssertionError('Existing submissions must not run again'))
    monkeypatch.setattr(presentation_intake, 'process_documents', process)
    async with Session() as db:
        before_docs = (await db.scalars(select(Document.id).where(Document.lc_id.like('LC-DEMO-%')))).all()
        before_audit = (await db.scalars(select(WormRecord.id).where(WormRecord.lc_id.like('LC-DEMO-%')))).all()
        assert await seed_customer_submissions(db) == []
        assert set(before_docs) == set((await db.scalars(select(Document.id).where(Document.lc_id.like('LC-DEMO-%')))).all())
        assert set(before_audit) == set((await db.scalars(select(WormRecord.id).where(WormRecord.lc_id.like('LC-DEMO-%')))).all())
    process.assert_not_awaited()
