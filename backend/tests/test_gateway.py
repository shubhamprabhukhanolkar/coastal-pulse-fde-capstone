from types import SimpleNamespace as NS
from unittest.mock import AsyncMock,MagicMock,patch
import pytest
from app.config import settings
from app.services.llm_router import LLMGatewayRouter,ChatResult

@pytest.fixture
def cfg(monkeypatch):
    cfg=settings();monkeypatch.setattr(cfg,'allow_external_ai',True);monkeypatch.setattr(cfg,'gemini_api_key','test-not-real');monkeypatch.setattr(cfg,'groq_api_key','test-not-real');return cfg

def gemini_client(result=None,error=None):
    model=NS(generate_content=AsyncMock(return_value=result,side_effect=error))
    ctx=MagicMock();ctx.__aenter__=AsyncMock(return_value=NS(models=model));ctx.__aexit__=AsyncMock(return_value=None)
    return NS(aio=ctx),model

def groq_client():
    response=NS(choices=[NS(message=NS(content='{"text":"Human review required","citations":[]}'))],usage=NS(prompt_tokens=31,completion_tokens=12,prompt_tokens_details=NS(cached_tokens=5),completion_tokens_details=NS(reasoning_tokens=4)))
    ctx=MagicMock();ctx.__aenter__=AsyncMock(return_value=NS(chat=NS(completions=NS(create=AsyncMock(return_value=response)))));ctx.__aexit__=AsyncMock(return_value=None)
    return ctx

@pytest.mark.parametrize('force,primary_key',[(False,'test'),(True,'test'),(False,'')])
async def test_fallback_on_429_force_or_missing_primary(cfg,monkeypatch,force,primary_key):
    monkeypatch.setattr(cfg,'gemini_api_key',primary_key)
    g,model=gemini_client(error=TimeoutError())
    router=LLMGatewayRouter();router.ledger.record=AsyncMock()
    with patch('app.services.llm_router.genai.Client',return_value=g) as gp,patch('app.services.llm_router.groq.AsyncGroq',return_value=groq_client()) as cp:
        result,meta=await router.call(NS(),lc=None,centre_id=1,action='test',system='locked',prompt='question',schema=ChatResult,force_fallback=force)
    assert result['text']=='Human review required' and meta['fallback']
    assert cp.called
    if force or not primary_key: assert not gp.called
    calls=router.ledger.record.await_args_list
    assert calls[-1].kwargs['usage']['input_tokens']==31
    assert calls[-1].kwargs['usage']['output_tokens']==8
    assert calls[-1].kwargs['usage']['thinking_tokens']==4
    assert calls[-1].kwargs['usage']['cached_tokens']==5
    assert calls[-1].kwargs['fallback']

async def test_schema_rejections_are_costed_before_fallback(cfg):
    response=NS(text='invalid json',usage_metadata=NS(prompt_token_count=30,candidates_token_count=10,thoughts_token_count=4,cached_content_token_count=3))
    g,_=gemini_client(result=response);router=LLMGatewayRouter();router.ledger.record=AsyncMock()
    with patch('app.services.llm_router.genai.Client',return_value=g),patch('app.services.llm_router.groq.AsyncGroq',return_value=groq_client()):
        result,meta=await router.call(NS(),lc=None,centre_id=1,action='test',system='locked',prompt='question',schema=ChatResult)
    assert meta['fallback']
    assert router.ledger.record.await_args_list[0].kwargs['status']=='SCHEMA_REJECTED'
    assert router.ledger.record.await_args_list[0].kwargs['usage']['thinking_tokens']==4

async def test_no_keys_diagnostic_makes_no_calls(cfg,monkeypatch):
    monkeypatch.setattr(cfg,'gemini_api_key','');monkeypatch.setattr(cfg,'groq_api_key','')
    router=LLMGatewayRouter();router.ledger.record=AsyncMock()
    with patch('app.services.llm_router.genai.Client') as gp,patch('app.services.llm_router.groq.AsyncGroq') as cp:
        result,meta=await router.call(NS(),lc=None,centre_id=1,action='test',system='',prompt='',schema=ChatResult)
    assert result is None and meta['mode']=='DIAGNOSTIC'
    assert not gp.called and not cp.called and not router.ledger.record.called

@pytest.mark.parametrize('status',[429,500,503])
async def test_retryable_http_failure_uses_groq(cfg,status):
    error=RuntimeError('synthetic provider failure')
    error.status_code=status
    g,_=gemini_client(error=error)
    router=LLMGatewayRouter();router.ledger.record=AsyncMock()
    with patch('app.services.llm_router.genai.Client',return_value=g),patch('app.services.llm_router.groq.AsyncGroq',return_value=groq_client()):
        response,meta=await router.call(NS(),lc=None,centre_id=1,action='failure_test',system='locked',prompt='question',schema=ChatResult)
    assert meta['provider']=='groq' and response['text']=='Human review required'

async def test_real_groq_sdk_request_and_usage_without_network(cfg):
    import httpx,json,groq
    real_client=groq.AsyncGroq
    requests=[]
    def respond(request):
        requests.append(json.loads(request.content))
        assert request.url.host=='api.groq.com'
        return httpx.Response(200,json={'id':'synthetic','object':'chat.completion','created':0,'model':'openai/gpt-oss-120b',
            'choices':[{'index':0,'message':{'role':'assistant','content':'{"text":"Cited guidance","citations":[]}'},'finish_reason':'stop'}],
            'usage':{'prompt_tokens':100,'completion_tokens':20,'total_tokens':120,'prompt_tokens_details':{'cached_tokens':40},'completion_tokens_details':{'reasoning_tokens':8}}})
    router=LLMGatewayRouter();router.ledger.record=AsyncMock()
    def factory(**kwargs):
        return real_client(**kwargs,http_client=httpx.AsyncClient(transport=httpx.MockTransport(respond)))
    with patch('app.services.llm_router.groq.AsyncGroq',side_effect=factory),patch('app.services.llm_router.genai.Client') as primary:
        result,meta=await router.call(NS(),lc=None,centre_id=1,action='test',system='locked envelope',prompt='question',schema=ChatResult,force_fallback=True)
    assert not primary.called and result['text']=='Cited guidance' and meta['provider']=='groq'
    assert requests[0]['response_format']=={'type':'json_object'}
    assert requests[0]['messages'][0]['content']=='locked envelope' and 'tools' not in requests[0]
    assert router.ledger.record.await_args.kwargs['usage']==dict(input_tokens=100,output_tokens=12,thinking_tokens=8,cached_tokens=40)

async def test_forced_fallback_without_groq_key_stays_local(cfg,monkeypatch):
    monkeypatch.setattr(cfg,'groq_api_key','')
    with patch('app.services.llm_router.genai.Client') as primary,patch('app.services.llm_router.groq.AsyncGroq') as fallback:
        result,meta=await LLMGatewayRouter().call(NS(),lc=None,centre_id=1,action='test',system='',prompt='',schema=ChatResult,force_fallback=True)
    assert result is None and meta['mode']=='DIAGNOSTIC' and not primary.called and not fallback.called

async def test_portal_only_live_setting_does_not_enable_other_actions(cfg,monkeypatch):
    monkeypatch.setattr(cfg,'allow_external_ai',False)
    monkeypatch.setattr(cfg,'portal_assistant_live',True)
    response=NS(text='{"text":"A grounded answer","citations":[]}',usage_metadata=NS(prompt_token_count=30,candidates_token_count=10,thoughts_token_count=0,cached_content_token_count=0))
    g,_=gemini_client(result=response);router=LLMGatewayRouter();router.ledger.record=AsyncMock()
    with patch('app.services.llm_router.genai.Client',return_value=g) as provider:
        result,meta=await router.call(NS(),lc=None,centre_id=1,action='cross_document_precheck',system='',prompt='',schema=ChatResult)
        assert result is None and not provider.called
        result,meta=await router.call(NS(),lc=None,centre_id=1,action='portal_assistant',system='',prompt='',schema=ChatResult)
    assert result['text']=='A grounded answer' and meta['mode']=='LIVE'
