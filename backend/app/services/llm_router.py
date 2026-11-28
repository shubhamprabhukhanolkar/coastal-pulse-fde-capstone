import asyncio
import json
import time
from decimal import Decimal
from pydantic import BaseModel, Field
from google import genai
from google.genai import types
import groq
from .cost_ledger import CostLedgerService, PRICES, calculate_cost
from ..config import settings

class EvidenceReference(BaseModel):
    doc_name: str
    page_number: int
    verbatim_quote: str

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
    related_evidence: list[EvidenceReference] = Field(default_factory=list)

class CitedField(EvidenceReference):
    key: str
    value: str

class FieldExtractionResult(BaseModel):
    fields: list[CitedField]
    gaps: list[str] = Field(default_factory=list)

class SemanticResult(BaseModel):
    findings: list[ModelFlag]
    checked_types: list[str]
    gaps: list[str] = Field(default_factory=list)

class FindingDecision(BaseModel):
    index: int
    supported: bool
    reason: str

class EvidenceReviewResult(BaseModel):
    decisions: list[FindingDecision]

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

    async def call(self, db, *, lc, centre_id, action, system, prompt, schema, force_fallback=False, max_output_tokens=2048):
        cfg = settings()
        if cfg.google_genai_use_vertexai: raise RuntimeError('Vertex AI is prohibited for this local slice')
        synthetic_scope = bool(lc and lc.snapshot.get('synthetic_demo')) and cfg.synthetic_precheck_live and action in {'synthetic_fields', 'synthetic_semantics', 'synthetic_critic'}
        live_allowed = cfg.allow_external_ai or synthetic_scope or (cfg.portal_assistant_live and action in {'portal_query','portal_assistant','portal_critic'})
        if not live_allowed or not (cfg.gemini_api_key or cfg.groq_api_key):
            return None, {'mode': 'DIAGNOSTIC', 'provider': 'LOCAL', 'reason': 'External AI disabled or no API keys; no remote request made'}
        # A row lock serializes per-LC spend across every action. Conservative upper-bound reservation includes retries.
        if lc:
            from sqlalchemy import select
            from ..models import Presentation
            lc = (await db.scalars(select(Presentation).where(Presentation.id == lc.id).with_for_update().execution_options(populate_existing=True))).one()
        if len(prompt) > 250_000: raise ValueError('Text exceeds gateway context cap')
        max_output_tokens = min(8192, max(256, max_output_tokens))
        tokens_bound = len((system + prompt).encode('utf-8')) + max_output_tokens
        configured_models = ([cfg.gemini_primary_model] if cfg.gemini_api_key and not force_fallback else []) + ([cfg.groq_model] if cfg.groq_api_key else [])
        if not configured_models:
            return None, {'mode':'DIAGNOSTIC','provider':'LOCAL','reason':'Groq fallback key unavailable'}
        if any(model not in PRICES for model in configured_models):
            raise ValueError('Only price-seeded models may be used')
        max_cost = max(calculate_cost(tokens_bound, max_output_tokens, 0, 0, PRICES[model], cfg.usd_to_inr_rate)[1] for model in configured_models)
        if lc and Decimal(str(cfg.infra_side_cost_inr)) + lc.ai_spend_inr + max_cost * 4 > Decimal(str(cfg.cfo_target_cap_inr_per_lc)):
            return None, {'mode': 'BUDGET_HOLD', 'provider': 'LOCAL', 'reason': 'Conservative remaining call budget exceeds INR 85/LC'}
        providers = [] if force_fallback or not cfg.gemini_api_key else ['gemini', 'gemini']
        if cfg.groq_api_key: providers += ['groq', 'groq']
        failures = []
        skip_providers = set()
        for provider in providers:
            if provider in skip_providers: continue
            start = time.perf_counter()
            model = cfg.gemini_primary_model if provider == 'gemini' else cfg.groq_model
            fallback = provider == 'groq'
            usage = dict(input_tokens=0, output_tokens=0, thinking_tokens=0, cached_tokens=0)
            if model not in PRICES: raise ValueError('Only price-seeded models may be used')
            try:
                if provider == 'gemini':
                    async with genai.Client(api_key=cfg.gemini_api_key, vertexai=False).aio as client:
                        result = await asyncio.wait_for(client.models.generate_content(model=model, contents=prompt,
                            config=types.GenerateContentConfig(system_instruction=system, response_mime_type='application/json',
                                response_schema=schema, max_output_tokens=max_output_tokens,
                                thinking_config=types.ThinkingConfig(thinking_level='minimal') if model.startswith('gemini-3') else types.ThinkingConfig(thinking_budget=0))), 35)
                    meta = result.usage_metadata
                    usage = dict(input_tokens=meta.prompt_token_count or 0, output_tokens=meta.candidates_token_count or 0,
                                 thinking_tokens=meta.thoughts_token_count or 0, cached_tokens=meta.cached_content_token_count or 0)
                    raw = result.text
                else:
                    async with groq.AsyncGroq(api_key=cfg.groq_api_key, timeout=35, max_retries=0) as client:
                        result = await client.chat.completions.create(model=model, max_completion_tokens=max_output_tokens,
                            reasoning_effort='low', response_format={'type':'json_object'},
                            messages=[{'role':'system','content':system},
                                      {'role': 'user', 'content': prompt + '\nReturn only JSON matching: ' + json.dumps(schema.model_json_schema())}])
                    u = result.usage
                    if u is None: raise ValueError('Groq did not return usage metadata')
                    cached = getattr(getattr(u, 'prompt_tokens_details', None), 'cached_tokens', 0) or 0
                    thinking = getattr(getattr(u, 'completion_tokens_details', None), 'reasoning_tokens', 0) or 0
                    # Groq completion_tokens includes reasoning; store it separately without double billing.
                    if thinking > u.completion_tokens: raise ValueError('Invalid Groq reasoning token usage')
                    usage = dict(input_tokens=u.prompt_tokens, output_tokens=u.completion_tokens-thinking, thinking_tokens=thinking, cached_tokens=cached)
                    raw = result.choices[0].message.content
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
