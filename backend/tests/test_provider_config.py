from decimal import Decimal
from app.config import Settings
from app.services.cost_ledger import PRICES, calculate_cost

def test_user_env_model_aliases_and_groq(monkeypatch):
    monkeypatch.setenv('GEMINI_MODEL_NAME','gemini-3.5-flash-lite')
    monkeypatch.setenv('GEMINI_PRIMARY_MODEL','gemini-2.5-flash')
    monkeypatch.setenv('GROQ_MODEL','openai/gpt-oss-120b')
    monkeypatch.setenv('GROQ_API_KEY','fake-test-key')
    cfg=Settings(_env_file=None)
    assert cfg.gemini_primary_model=='gemini-3.5-flash-lite'
    assert cfg.groq_model=='openai/gpt-oss-120b' and cfg.groq_api_key=='fake-test-key'
    assert not cfg.allow_external_ai

def test_legacy_gemini_alias_remains_supported(monkeypatch):
    monkeypatch.delenv('GEMINI_MODEL_NAME',raising=False)
    monkeypatch.setenv('GEMINI_PRIMARY_MODEL','gemini-2.5-flash')
    assert Settings(_env_file=None).gemini_primary_model=='gemini-2.5-flash'

def test_groq_reasoning_and_cached_costs():
    usd,inr=calculate_cost(100,12,8,40,PRICES['openai/gpt-oss-120b'])
    assert usd==Decimal('.000024')
    assert inr==usd*Decimal('92.99')
