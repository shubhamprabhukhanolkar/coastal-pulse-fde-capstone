"""Recorded processing economics, separate from ROI and general assistant spend."""
from collections import Counter, defaultdict
from decimal import Decimal

PROCESSING_ACTIONS = {'synthetic_fields', 'synthetic_semantics', 'synthetic_critic', 'cross_document_precheck'}


def processing_cost_summary(cases, costs, findings, side_allocation):
    by_id = {case.id: case for case in cases}
    entries = [c for c in costs if c.lc_id in by_id and c.action in PROCESSING_ACTIONS
               and (by_id[c.lc_id].channel != 'EXECUTIVE_DEMO'
                    or by_id[c.lc_id].snapshot.get('executive_run_status') == 'COMPLETE')]
    ids = {c.lc_id for c in entries}
    # A completed execution without usage is retained, with coverage visible below.
    ids.update(c.id for c in cases if c.channel == 'EXECUTIVE_DEMO'
               and c.snapshot.get('executive_run_status') == 'COMPLETE')
    spend = defaultdict(Decimal)
    for entry in entries:
        if entry.status != 'FAILED_USAGE_UNKNOWN':
            spend[entry.lc_id] += entry.cost_inr
    counts = Counter(f.lc_id for f in findings if f.lc_id in ids)
    flagged = {case_id for case_id in ids if counts[case_id]}
    total = sum(spend.values(), Decimal(0))
    flagged_spend = sum((spend[i] for i in flagged), Decimal(0))
    finding_count = sum(counts.values())
    side = Decimal(str(side_allocation))
    known_entries = [entry for entry in entries if entry.status != 'FAILED_USAGE_UNKNOWN']
    token_totals = {key: sum(getattr(entry, key) for entry in known_entries)
                    for key in ('input_tokens', 'cached_tokens', 'output_tokens', 'thinking_tokens')}
    # Cached input is already part of input_tokens; do not add it twice.
    token_totals['total_tokens'] = token_totals['input_tokens'] + token_totals['output_tokens'] + token_totals['thinking_tokens']
    tokenomics = {
        'known_calls': len(known_entries),
        'models': sorted({entry.model_id for entry in known_entries}),
        'totals': token_totals,
        'per_case': {key: str(Decimal(value) / len(ids)) if ids else None for key, value in token_totals.items()},
        'calls_per_case': str(Decimal(len(known_entries)) / len(ids)) if ids else None,
    }
    return {
        'case_count': len(ids), 'operational_cases': sum(by_id[i].channel != 'EXECUTIVE_DEMO' for i in ids),
        'pipeline_runs': sum(by_id[i].channel == 'EXECUTIVE_DEMO' for i in ids),
        'metered_cases': len({c.lc_id for c in entries if c.status != 'FAILED_USAGE_UNKNOWN'}),
        'tokenomics': tokenomics,
        'unknown_usage_calls': sum(c.status == 'FAILED_USAGE_UNKNOWN' for c in entries),
        'known_ai_inr': str(total), 'allocated_total_inr': str(total + side * len(ids)),
        'ai_per_case_inr': str(total / len(ids)) if ids else None,
        'allocated_per_case_inr': str(total / len(ids) + side) if ids else None,
        'discrepant_cases': len(flagged), 'finding_count': finding_count,
        'discrepant_ai_inr': str(flagged_spend),
        'ai_per_discrepant_case_inr': str(flagged_spend / len(flagged)) if flagged else None,
        'ai_per_finding_inr': str(flagged_spend / finding_count) if finding_count else None,
    }
