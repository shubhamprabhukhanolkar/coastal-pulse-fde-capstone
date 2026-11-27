import asyncio
import json
import time
from decimal import Decimal
from pydantic import BaseModel, Field
from google import genai
from google.genai import types
import anthropic
from .cost_ledger import CostLedgerService, PRICES, calculate_cost
from ..config import settings

class ModelFlag(BaseModel):
    kind: str
    title: str
    article: str
    doc_name: str
    page_number: int
    line_number: int = 1
    verbatim_quote: str
    lc_clause: str
    source: str = 'TEXT_LLM'

class ExtractionResult(BaseModel):
    findings: list[ModelFlag]
    checked_types: list[str]
    gaps: list[str] = Field(default_factory=list)

class Citation(BaseModel):
    doc_name: str
    page_number: int
    verbatim_quote: str

class ChatResult(BaseModel):
    text: str
    citations: list[Citation] = Field(default_factory=list)

class LLMGatewayRouter:
    def __init__(self):
        self.ledger = CostLedgerService()

    async def call(self, db, *, lc, centre_id, action, system, prompt, schema, force_fallback=False):
        cfg = settings()
        if cfg.google_genai_use_vertexai: raise RuntimeError('Vertex AI is prohibited for this local slice')
        if not cfg.allow_external_ai or not (cfg.gemini_api_key or cfg.anthropic_api_key):
            return None, {'mode': 'DIAGNOSTIC', 'provider': 'LOCAL', 'reason': 'External AI disabled or no API keys; no remote request made'}
        # A row lock serializes per-LC spend across every action. Conservative upper-bound reservation includes retries.
        if lc:
            from sqlalchemy import select
            from ..models import Presentation
            lc = (await db.scalars(select(Presentation).where(Presentation.id == lc.id).with_for_update().execution_options(populate_existing=True))).one()
        if len(prompt) > 250_000: raise ValueError('Text exceeds gateway context cap')
        tokens_bound = len((system + prompt).encode('utf-8')) + 2048
        rates = PRICES[cfg.claude_fallback_model]
        _, max_cost = calculate_cost(tokens_bound, 2048, 0, 0, rates, cfg.usd_to_inr_rate)
        if lc and Decimal(str(cfg.infra_side_cost_inr)) + lc.ai_spend_inr + max_cost * 4 > Decimal(str(cfg.cfo_target_cap_inr_per_lc)):
            return None, {'mode': 'BUDGET_HOLD', 'provider': 'LOCAL', 'reason': 'Conservative remaining call budget exceeds INR 85/LC'}
        providers = [] if force_fallback or not cfg.gemini_api_key else ['gemini', 'gemini']
        if cfg.anthropic_api_key: providers += ['anthropic', 'anthropic']
        failures = []
        skip_providers = set()
        for provider in providers:
            if provider in skip_providers: continue
            start = time.perf_counter()
            model = cfg.gemini_primary_model if provider == 'gemini' else cfg.claude_fallback_model
            fallback = provider == 'anthropic'
            usage = dict(input_tokens=0, output_tokens=0, thinking_tokens=0, cached_tokens=0)
            if model not in PRICES: raise ValueError('Only price-seeded models may be used')
            try:
                if provider == 'gemini':
                    async with genai.Client(api_key=cfg.gemini_api_key, vertexai=False).aio as client:
                        result = await asyncio.wait_for(client.models.generate_content(model=model, contents=prompt,
                            config=types.GenerateContentConfig(system_instruction=system, response_mime_type='application/json',
                                response_schema=schema, max_output_tokens=2048, thinking_config=types.ThinkingConfig(thinking_budget=0))), 35)
                    meta = result.usage_metadata
                    usage = dict(input_tokens=meta.prompt_token_count or 0, output_tokens=meta.candidates_token_count or 0,
                                 thinking_tokens=meta.thoughts_token_count or 0, cached_tokens=meta.cached_content_token_count or 0)
                    raw = result.text
                else:
                    async with anthropic.AsyncAnthropic(api_key=cfg.anthropic_api_key, timeout=35, max_retries=0) as client:
                        result = await client.messages.create(model=model, max_tokens=2048, system=system,
                            messages=[{'role': 'user', 'content': prompt + '\nReturn only JSON matching: ' + json.dumps(schema.model_json_schema())}])
                    u = result.usage
                    cached = getattr(u, 'cache_read_input_tokens', 0) or 0
                    creation = getattr(u, 'cache_creation_input_tokens', 0) or 0
                    # Cache creation is not requested; reject unexpected accounting rather than silently underprice.
                    if creation: raise ValueError('Unexpected cache creation usage')
                    usage = dict(input_tokens=u.input_tokens + cached, output_tokens=u.output_tokens, thinking_tokens=0, cached_tokens=cached)
                    raw = ''.join(b.text for b in result.content if b.type == 'text')
                try:
                    parsed = schema.model_validate_json(raw)
                except Exception:
                    await self.ledger.record(db, lc=lc, centre_id=centre_id, action=action, provider=provider, model=model,
                        usage=usage, latency_ms=int((time.perf_counter()-start)*1000), fallback=fallback, status='SCHEMA_REJECTED')
                    failures.append(provider + ': schema rejected')
                    continue
                await self.ledger.record(db, lc=lc, centre_id=centre_id, action=action, provider=provider, model=model,
                    usage=usage, latency_ms=int((time.perf_counter()-start)*1000), fallback=fallback)
                return parsed.model_dump(), {'mode': 'LIVE', 'provider': provider, 'model': model, 'fallback': fallback}
            except Exception as exc:
                await self.ledger.record(db, lc=lc, centre_id=centre_id, action=action, provider=provider, model=model,
                    usage=usage, latency_ms=int((time.perf_counter()-start)*1000), fallback=fallback, status='FAILED_USAGE_UNKNOWN')
                if lc:
                    # A timed-out request can be billed without returning usage. Hold its worst-case
                    # allowance against the remaining LC budget instead of assuming the call was free.
                    lc.ai_spend_inr += max_cost
                failures.append(provider + ': ' + type(exc).__name__)
                code = getattr(exc, 'status_code', getattr(exc, 'code', None))
                if code and code != 429 and isinstance(code, int) and code < 500 and code not in (408,):
                    # Invalid credentials and permanent failures bypass same-provider retry.
                    skip_providers.add(provider)
        return None, {'mode': 'DIAGNOSTIC', 'provider': 'LOCAL', 'reason': '; '.join(failures) or 'Fallback key unavailable'}
