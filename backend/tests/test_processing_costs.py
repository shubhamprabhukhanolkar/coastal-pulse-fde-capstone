from decimal import Decimal
from types import SimpleNamespace as Row
from app.services.processing_costs import processing_cost_summary


def test_processing_cohort_counts_repeated_runs_and_excludes_chat_pending_and_unknown_spend():
    cases = [Row(id=i, channel=channel, snapshot={'executive_run_status': status}) for i, channel, status in [
        ('customer', 'DIGITAL_PORTAL', ''), ('run1', 'EXECUTIVE_DEMO', 'COMPLETE'),
        ('run2', 'EXECUTIVE_DEMO', 'COMPLETE'), ('pending', 'EXECUTIVE_DEMO', 'RUNNING'),
        ('diagnostic', 'DIGITAL_PORTAL', '')]]
    def cost(lc, value, action='synthetic_fields', status='SUCCESS'):
        return Row(lc_id=lc, cost_inr=Decimal(value), action=action, status=status,
                   input_tokens=100, cached_tokens=30, output_tokens=20, thinking_tokens=10, model_id='test-model')
    costs = [cost('customer', '1'), cost('run1', '2'), cost('run1', '.5', 'synthetic_critic'),
             cost('run2', '3'), cost('run2', '99', status='FAILED_USAGE_UNKNOWN'),
             cost('customer', '10', 'portal_assistant'), cost('pending', '20'), cost('other-centre', '50')]
    findings = [Row(lc_id='run1'), Row(lc_id='run1'), Row(lc_id='customer'), Row(lc_id='diagnostic')]
    result = processing_cost_summary(cases, costs, findings, '12')
    assert result['case_count'] == 3 and result['pipeline_runs'] == 2
    assert result['operational_cases'] == 1 and result['unknown_usage_calls'] == 1
    assert Decimal(result['known_ai_inr']) == Decimal('6.5')
    assert Decimal(result['allocated_total_inr']) == Decimal('42.5')
    assert result['finding_count'] == 3 and result['discrepant_cases'] == 2
    assert Decimal(result['discrepant_ai_inr']) == Decimal('3.5')
    assert Decimal(result['ai_per_discrepant_case_inr']) == Decimal('1.75')
    usage = result['tokenomics']
    assert usage['known_calls'] == 4
    assert usage['models'] == ['test-model']
    assert usage['totals'] == {'input_tokens':400, 'cached_tokens':120, 'output_tokens':80, 'thinking_tokens':40, 'total_tokens':520}
    assert Decimal(usage['per_case']['total_tokens']) == Decimal(520) / 3
    assert Decimal(usage['calls_per_case']) == Decimal(4) / 3


def test_empty_processing_cohort_has_no_invented_unit_cost():
    result = processing_cost_summary([], [], [], '12')
    assert result['case_count'] == 0
    assert result['ai_per_case_inr'] is None
    assert result['allocated_per_case_inr'] is None
    assert result['ai_per_finding_inr'] is None
    assert result['tokenomics']['per_case']['total_tokens'] is None
    assert result['tokenomics']['calls_per_case'] is None
    assert result['tokenomics']['known_calls'] == 0
