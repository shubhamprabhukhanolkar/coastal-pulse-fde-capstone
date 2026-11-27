from types import SimpleNamespace as NS
from unittest.mock import AsyncMock,MagicMock,patch
import pytest
from app.config import settings
from app.services.llm_router import LLMGatewayRouter,ChatResult

@pytest.fixture
def cfg(monkeypatch):
    cfg=settings();monkeypatch.setattr(cfg,'allow_external_ai',True);monkeypatch.setattr(cfg,'gemini_api_key','test-not-real');monkeypatch.setattr(cfg,'anthropic_api_key','test-not-real');return cfg

def gemini_client(result=None,error=None):
    model=NS(generate_content=AsyncMock(return_value=result,side_effect=error))
    ctx=MagicMock();ctx.__aenter__=AsyncMock(return_value=NS(models=model));ctx.__aexit__=AsyncMock(return_value=None)
    return NS(aio=ctx),model

def claude_client():
    response=NS(content=[NS(type='text',text='{"text":"Human review required","citations":[]}')],usage=NS(input_tokens=31,output_tokens=12,cache_read_input_tokens=0,cache_creation_input_tokens=0))
    ctx=MagicMock();ctx.__aenter__=AsyncMock(return_value=NS(messages=NS(create=AsyncMock(return_value=response))));ctx.__aexit__=AsyncMock(return_value=None)
    return ctx

@pytest.mark.parametrize('force,primary_key',[(False,'test'),(True,'test'),(False,'')])
async def test_fallback_on_429_force_or_missing_primary(cfg,monkeypatch,force,primary_key):
    monkeypatch.setattr(cfg,'gemini_api_key',primary_key)
    g,model=gemini_client(error=TimeoutError())
    router=LLMGatewayRouter();router.ledger.record=AsyncMock()
    with patch('app.services.llm_router.genai.Client',return_value=g) as gp,patch('app.services.llm_router.anthropic.AsyncAnthropic',return_value=claude_client()) as cp:
        result,meta=await router.call(NS(),lc=None,centre_id=1,action='test',system='locked',prompt='question',schema=ChatResult,force_fallback=force)
    assert result['text']=='Human review required' and meta['fallback']
    assert cp.called
    if force or not primary_key: assert not gp.called
    calls=router.ledger.record.await_args_list
    assert calls[-1].kwargs['usage']['input_tokens']==31
    assert calls[-1].kwargs['fallback']

async def test_schema_rejections_are_costed_before_fallback(cfg):
    response=NS(text='invalid json',usage_metadata=NS(prompt_token_count=30,candidates_token_count=10,thoughts_token_count=4,cached_content_token_count=3))
    g,_=gemini_client(result=response);router=LLMGatewayRouter();router.ledger.record=AsyncMock()
    with patch('app.services.llm_router.genai.Client',return_value=g),patch('app.services.llm_router.anthropic.AsyncAnthropic',return_value=claude_client()):
        result,meta=await router.call(NS(),lc=None,centre_id=1,action='test',system='locked',prompt='question',schema=ChatResult)
    assert meta['fallback']
    assert router.ledger.record.await_args_list[0].kwargs['status']=='SCHEMA_REJECTED'
    assert router.ledger.record.await_args_list[0].kwargs['usage']['thinking_tokens']==4

async def test_no_keys_diagnostic_makes_no_calls(cfg,monkeypatch):
    monkeypatch.setattr(cfg,'gemini_api_key','');monkeypatch.setattr(cfg,'anthropic_api_key','')
    router=LLMGatewayRouter();router.ledger.record=AsyncMock()
    with patch('app.services.llm_router.genai.Client') as gp,patch('app.services.llm_router.anthropic.AsyncAnthropic') as cp:
        result,meta=await router.call(NS(),lc=None,centre_id=1,action='test',system='',prompt='',schema=ChatResult)
    assert result is None and meta['mode']=='DIAGNOSTIC'
    assert not gp.called and not cp.called and not router.ledger.record.called

@pytest.mark.parametrize('status',[429,500,503])
async def test_retryable_http_failure_uses_claude(cfg,status):
    error=RuntimeError('synthetic provider failure')
    error.status_code=status
    g,_=gemini_client(error=error)
    router=LLMGatewayRouter();router.ledger.record=AsyncMock()
    with patch('app.services.llm_router.genai.Client',return_value=g),patch('app.services.llm_router.anthropic.AsyncAnthropic',return_value=claude_client()):
        response,meta=await router.call(NS(),lc=None,centre_id=1,action='failure_test',system='locked',prompt='question',schema=ChatResult)
    assert meta['provider']=='anthropic' and response['text']=='Human review required'
