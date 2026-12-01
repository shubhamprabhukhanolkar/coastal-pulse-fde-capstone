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
