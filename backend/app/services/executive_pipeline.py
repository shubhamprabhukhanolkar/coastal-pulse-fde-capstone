"""Stored results for isolated executive synthetic AI executions."""
from decimal import Decimal, ROUND_HALF_UP
from sqlalchemy import select
from ..models import CostEntry, Document, Finding
from ..config import settings

# Only active CFO runs are retained here; final results use committed ledger rows.
RUNNING_COSTS = {}


def cost_snapshot(costs):
    def inr_value(entry):
        # Match PostgreSQL Numeric(18,6) even before the transaction commits.
        return entry.cost_inr.quantize(Decimal('0.000001'), rounding=ROUND_HALF_UP)
    known = sum((inr_value(c) for c in costs if c.status != 'FAILED_USAGE_UNKNOWN'), Decimal(0))
    side = Decimal(str(settings().infra_side_cost_inr))
    return {
        'costs': [{'id': c.id, 'action': c.action, 'model': c.model_id, 'fallback': c.is_fallback,
                   'input': c.input_tokens, 'cached': c.cached_tokens, 'output': c.output_tokens,
                   'reasoning': c.thinking_tokens, 'inr': str(inr_value(c)), 'status': c.status} for c in costs],
        'known_cost_inr': str(known), 'side_allocation_inr': str(side),
        'allocated_cost_inr': str(known + side), 'cap_inr': str(settings().cfo_target_cap_inr_per_lc),
        'cost_complete': not any(c.status == 'FAILED_USAGE_UNKNOWN' for c in costs),
    }


async def run_result(db, lc, user):
    costs=(await db.scalars(select(CostEntry).where(CostEntry.lc_id==lc.id))).all()
    flags=(await db.scalars(select(Finding).where(Finding.lc_id==lc.id))).all()
    result={'run_id':lc.id,'status':lc.snapshot.get('executive_run_status','RUNNING'),
        'lane':lc.triage_lane,'mode':lc.snapshot.get('ai_mode','PENDING'), 'trace':lc.trace,
        'finding_count':len(flags),'bundle_id':lc.snapshot['synthetic_demo']['bundle_id'],
        'document_count':len((await db.scalars(select(Document.id).where(Document.lc_id==lc.id))).all()),
        'evidence_gaps':lc.snapshot.get('evidence_gaps',[])}
    if user.role=='CFO':
        result.update(RUNNING_COSTS.get(lc.id, cost_snapshot(costs))
                      if result['status']=='RUNNING' else cost_snapshot(costs))
    if user.role=='CRO':
        result['findings']=[{'title':f.title,'quote':f.verbatim_quote,'document':f.doc_name,'clause':f.lc_clause} for f in flags]
    return result
