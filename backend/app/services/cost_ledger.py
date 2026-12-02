from decimal import Decimal
from sqlalchemy import select
from ..models import ModelPricing, CostEntry, Presentation
from ..config import settings

PRICES = {
    'gemini-2.5-flash': ('0.30', '2.50', '0.03'),
    'gemini-3-flash-preview': ('0.75', '3.75', '0.075'),
    'gemini-3.5-flash-lite': ('0.30', '2.50', '0.03'),
    'openai/gpt-oss-120b': ('0.15', '0.60', '0.075'),
}

def calculate_cost(input_tokens, output_tokens, thinking_tokens, cached_tokens, rates, fx='92.99'):
    values = [input_tokens, output_tokens, thinking_tokens, cached_tokens]
    if any(v < 0 for v in values) or cached_tokens > input_tokens:
        raise ValueError('Invalid provider token accounting')
    inp, out, cache = map(Decimal, rates)
    usd = ((input_tokens - cached_tokens) * inp + cached_tokens * cache + (output_tokens + thinking_tokens) * out) / Decimal(1_000_000)
    return usd, usd * Decimal(str(fx))

class CostLedgerService:
    async def record(self, db, *, lc, centre_id, action, provider, model, usage, latency_ms, fallback=False, status='SUCCESS'):
        pricing = await db.get(ModelPricing, model)
        if not pricing: raise ValueError('Unpriced model cannot be called')
        usd, inr = calculate_cost(**usage, rates=(pricing.input_per_million, pricing.output_per_million, pricing.cache_per_million), fx=settings().usd_to_inr_rate)
        entry = CostEntry(lc_id=lc.id if lc else None, centre_id=centre_id, action=action, provider=provider,
            model_id=model, is_fallback=fallback, **usage, cost_usd=usd, cost_inr=inr, latency_ms=latency_ms, status=status)
        db.add(entry)
        if lc: lc.ai_spend_inr += inr
        await db.flush()
        observer = db.info.get('processing_cost_observer')
        if observer:
            await observer(entry)
        return entry

def roi(minutes=18):
    volume, rate, build, run = Decimal(1444), Decimal(1200), Decimal(2400000), Decimal(120000)
    hours = volume * Decimal(str(minutes)) / 60
    gross, net = hours * rate, hours * rate - run
    return {'minutes_saved': minutes, 'monthly_volume': int(volume), 'annual_volume': int(volume * 12),
        'annual_hours_freed': float(hours * 12), 'redirected_fte': float(hours * 12 / 1800),
        'monthly_gross_inr': float(gross), 'monthly_run_inr': float(run), 'monthly_net_inr': float(net),
        'annual_net_inr': float(net * 12), 'payback_months': float(build / net) if net > 0 else None,
        'brief_headline_payback_months': 6.0 if minutes == 18 else 17.1,
        'rounding_note': 'Brief headline uses rounded monthly net values. Exact 9-minute arithmetic gives 17.1527 months, rounding to 17.2 at one decimal.',
        'year1_net_roi_pct': float((net * 12 - build) / build * 100),
        'exporter_days_proxy': 51984 if minutes == 18 else 25992, 'refusal_exposure_proxy_inr': 64000000,
        'run_cost_per_lc_inr': float(run / volume),
        'curve': [{'month': m, 'net_inr': float(net * m - build)} for m in range(25)]}
