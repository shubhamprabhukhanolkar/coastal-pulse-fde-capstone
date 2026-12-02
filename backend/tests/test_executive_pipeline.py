import json
from types import SimpleNamespace
import httpx
import pytest
from app.main import app
from app.config import settings
from app.agents.intake import IntakeSandboxGate, identify_doc
from app.agents.evidence import scan_fields
from app.agents.extractor import ExtractorCrossDocAgent
from app.services import demo_bundles
from app.services.llm_router import LLMGatewayRouter
from app.seed import snapshot


@pytest.mark.parametrize('role',['cfo','ciso','cro'])
async def test_executive_run_executes_real_orchestration_with_mocked_providers_and_preserves_queue(monkeypatch,role):
    bundle=next(b for b in demo_bundles.catalog()['bundles'] if b['number']=='04')
    _,_,staged=demo_bundles.load_bundle(bundle['id'])
    docs=[]
    for name,data in staged:
        indexed=IntakeSandboxGate().extract(data,name)
        docs.append(SimpleNamespace(name=name,doc_type=identify_doc(indexed['pages']),pages=indexed['pages']))
    fields=scan_fields(docs)
    flags,_=ExtractorCrossDocAgent().diagnostic(snapshot('Pune Precision Auto','Precision steel shafts Grade 41Cr4'),docs)
    actions=[]
    async def call(self,db,**kwargs):
        action=kwargs['action'];actions.append(action)
        meta={'mode':'LIVE','provider':'MOCK','model':'mock'}
        from app.services.cost_ledger import CostLedgerService
        await CostLedgerService().record(db,lc=kwargs['lc'],centre_id=kwargs['centre_id'],action=action,
            provider='MOCK',model='gemini-3.5-flash-lite',usage={'input_tokens':100,'output_tokens':20,'thinking_tokens':0,'cached_tokens':0},latency_ms=1)
        if role=='cfo':
            # A separate API session cannot see uncommitted ledger rows: running
            # progress must use the authorized active-run snapshot instead.
            progress=(await c.get('/api/v1/executive-pipeline/runs/'+kwargs['lc'].id,headers=h)).json()
            assert progress['status']=='RUNNING'
            assert len(progress['costs'])==len(actions)
        if action=='synthetic_fields':return {'fields':fields,'gaps':[]},meta
        if action=='synthetic_semantics':return {'findings':flags,'checked_types':['GOODS_MISMATCH','MISSING_ENDORSEMENT','CROSS_DOCUMENT'],'gaps':[]},meta
        if action=='synthetic_critic':return {'decisions':[{'index':i,'supported':True,'reason':'Source supported'} for i in range(len(flags))]},meta
        raise AssertionError(action)
    monkeypatch.setattr(settings(),'synthetic_precheck_live',True)
    monkeypatch.setattr(settings(),'gemini_api_key','mock')
    monkeypatch.setattr(LLMGatewayRouter,'call',call)
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app),base_url='http://local') as c:
        async def auth(persona):
            return {'Authorization':'Bearer '+(await c.post('/api/v1/auth/login',json={'persona':persona})).json()['access_token']}
        checker=await auth('checker');h=await auth(role)
        before=(await c.get('/api/v1/presentations',headers=checker)).json()
        source=(await c.get('/api/v1/presentations/LC-DEMO-20261128-04',headers=checker)).json()
        r=await c.post('/api/v1/executive-pipeline/run',headers=h,json={'bundle_id':bundle['id']})
        assert r.status_code==200
        events=[json.loads(line[6:]) for line in r.text.splitlines() if line.startswith('data: ')]
        assert events[-1]['event']=='complete',events
        result=events[-1]['result']
        assert actions==['synthetic_fields','synthetic_semantics','synthetic_critic']
        assert result['mode']=='LIVE' and result['finding_count']==2
        assert any(e.get('agent')=='SemanticEvidenceCritic' and e.get('status')=='RUNNING' for e in events)
        assert any(e.get('agent')=='AuditArchive' and e.get('status')=='DONE' for e in events)
        assert ('costs' in result)==(role=='cfo')
        updates=[e for e in events if e.get('event')=='cost_update']
        if role=='cfo':
            from app.services.executive_pipeline import RUNNING_COSTS
            assert [len(e['costs']) for e in updates]==[1,2,3]
            assert updates[-1]['known_cost_inr']==result['known_cost_inr']
            assert updates[-1]['costs']==result['costs']
            assert all(e['provisional'] and e['run_id']==result['run_id'] for e in updates)
            assert events.index(updates[0]) < next(i for i,e in enumerate(events) if e.get('agent')=='SemanticEvidenceCritic')
            assert result['run_id'] not in RUNNING_COSTS
        else:
            assert not updates
        if role=='cfo':
            from decimal import Decimal
            assert Decimal(result['allocated_cost_inr']) == Decimal(result['known_cost_inr']) + Decimal(result['side_allocation_inr'])
            metrics=(await c.get('/api/v1/exec/cfo',headers=h)).json()['processing_costs']
            assert metrics['pipeline_runs'] >= 1
            assert Decimal(metrics['allocated_per_case_inr']) >= Decimal('12')
        assert ('findings' in result)==(role=='cro')
        assert len((await c.get('/api/v1/presentations',headers=checker)).json())==len(before)
        assert (await c.get('/api/v1/presentations/LC-DEMO-20261128-04',headers=checker)).json()['findings']==source['findings']
        assert (await c.post('/api/v1/presentations/'+result['run_id']+'/heartbeat',headers=checker,json={})).status_code==403
        assert (await c.get('/api/v1/executive-pipeline/runs/'+result['run_id'],headers=h)).status_code==200
        assert (await c.get('/api/v1/executive-pipeline/runs/'+result['run_id'],headers=await auth('cro' if role!='cro' else 'cfo'))).status_code==404


async def test_checker_cannot_run_executive_demo_and_disabled_gateway_is_explicit():
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app),base_url='http://local') as c:
        for role,expected in [('checker',403),('cfo',503)]:
            token=(await c.post('/api/v1/auth/login',json={'persona':role})).json()['access_token']
            response=await c.post('/api/v1/executive-pipeline/run',headers={'Authorization':'Bearer '+token},json={'bundle_id':'anything'})
            assert response.status_code==expected


def test_cost_snapshots_include_billed_retries_and_mark_unknown_usage():
    from decimal import Decimal
    from app.services.executive_pipeline import cost_snapshot
    def row(id, value, status):
        return SimpleNamespace(id=id, action='synthetic_fields', model_id='test', is_fallback=False,
            input_tokens=100, cached_tokens=0, output_tokens=20, thinking_tokens=0,
            cost_inr=Decimal(value), status=status)
    snapshot=cost_snapshot([row('rejected','.3','SCHEMA_REJECTED'),row('retry','.2','SUCCESS'),
                            row('unknown','0','FAILED_USAGE_UNKNOWN')])
    assert Decimal(snapshot['known_cost_inr'])==Decimal('.5')
    assert Decimal(snapshot['allocated_cost_inr'])==Decimal('12.5')
    assert not snapshot['cost_complete'] and len(snapshot['costs'])==3
    precise=cost_snapshot([row('rounding','.1234565','SUCCESS')])
    assert precise['known_cost_inr']=='0.123457'
    assert precise['costs'][0]['inr']=='0.123457'
