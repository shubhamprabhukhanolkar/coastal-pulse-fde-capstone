# CHECKER metric knowledge
Version: 1.0.0. Reviewed: 30 November 2026. Scope: current Coastal Pulse prototype.

Definitions, formulas, targets and scenario assumptions are not live readings. An em dash in a dashboard reading is not zero. Never invent a current value from a target.

## checker_metric_queue_counts | Triage queue lane counts
Roles: CHECKER
Category: CHECKER metrics
Keywords: triage queue lane counts metric dashboard explain definition formula target meaning 
Q: What does triage queue lane counts mean?
A: All bundles counts the centre-scoped presentations across all pages. Lane filters split fast-track ready, cited pre-check, sanctions hold, manual and security-blocked cases. A fast-track label does not waive human review or sanctions restrictions. A dash in a current reading is not zero; use verified dashboard values for current readings, and keep targets and scenarios distinct.
Next: /queue | Open CHECKER workspace

## checker_metric_invoice | Invoice amount versus LC limit
Roles: CHECKER
Category: CHECKER metrics
Keywords: invoice amount versus lc limit metric dashboard explain definition formula target meaning 
Q: What does invoice amount versus lc limit mean?
A: The queue and Case Workbench display the current submitted invoice total and invoice/shipment dates separately from trusted LC terms. The LC limit is the authorized available amount, not the submitted invoice amount. A lower invoice need not change the credit limit; an invoice above it may raise an overdraw finding. A dash in a current reading is not zero; use verified dashboard values for current readings, and keep targets and scenarios distinct.
Next: /queue | Open CHECKER workspace

## checker_metric_flags | Finding counts and review status
Roles: CHECKER
Category: CHECKER metrics
Keywords: finding counts and review status metric dashboard explain definition formula target meaning 
Q: What does finding counts and review status mean?
A: Cited findings are potential observations supported by source quotes, not autonomous legal decisions. Pending findings await a qualified checker response; confirmed and dismissed findings are reviewed. Confirm or dismiss only after inspecting the LC clause and exact document citation. A dash in a current reading is not zero; use verified dashboard values for current readings, and keep targets and scenarios distinct.
Next: /queue | Open CHECKER workspace

## checker_metric_timer | Human review timer
Roles: CHECKER
Category: CHECKER metrics
Keywords: human review timer metric dashboard explain definition formula target meaning 180 3 minutes seconds human timer active credited floor
Q: What does human review timer mean?
A: The visible clock advances by seconds, while the server grants bounded active-review credit. Attestation requires at least 180 credited seconds, all findings resolved, an eligible lane and the CDCS checkbox. Waiting on an idle tab does not satisfy the review floor. A dash in a current reading is not zero; use verified dashboard values for current readings, and keep targets and scenarios distinct.
Next: /queue | Open CHECKER workspace

## checker_metric_sla | Queue business age and SLA
Roles: CHECKER
Category: CHECKER metrics
Keywords: queue business age and sla metric dashboard explain definition formula target meaning 
Q: What does queue business age and sla mean?
A: The queue simulation uses weekdays 09:00 to 18:00 IST and does not model holidays. Business-minute age and due time describe workflow waiting, not just hands-on examination. A completed review is distinct from an overdue uncompleted case. A dash in a current reading is not zero; use verified dashboard values for current readings, and keep targets and scenarios distinct.
Next: /queue | Open CHECKER workspace

## checker_metric_ai_issue | Report AI Issue feedback
Roles: CHECKER
Category: CHECKER metrics
Keywords: report ai issue feedback metric dashboard explain definition formula target meaning 
Q: What does report ai issue feedback mean?
A: Select Report AI Issue beside a finding, inspect its title, exact source citation and LC clause, and submit an explanation. A signed AI_ISSUE_REPORTED event retains the report for CRO Prompt Governance. Reporting does not confirm or dismiss the finding, change the active prompt or send an exporter email. A dash in a current reading is not zero; use verified dashboard values for current readings, and keep targets and scenarios distinct.
Next: /queue | Open CHECKER workspace

## checker_metric_permissions | Checker metric ownership
Roles: CHECKER
Category: CHECKER metrics
Keywords: checker metric ownership metric dashboard explain definition formula target meaning 
Q: What does checker metric ownership mean?
A: CHECKER uses Triage Queue, Case Workbench and Portal Assistant. CFO owns economics oversight, CISO security oversight and CRO model assurance. Checker feedback goes through Report AI Issue; CHECKER cannot edit prompts or open executive dashboards and agents. A dash in a current reading is not zero; use verified dashboard values for current readings, and keep targets and scenarios distinct.
Next: /queue | Open CHECKER workspace
