# CRO metric knowledge
Version: 1.2.0. Reviewed: 2 December 2026. Scope: current Coastal Pulse prototype.

Definitions, formulas, targets and scenario assumptions are not live readings. An em dash in a dashboard reading is not zero. Never invent a current value from a target.

## cro_metric_verdicts | Autonomous legal verdicts
Roles: CRO
Category: CRO metrics
Keywords: autonomous legal verdicts metric dashboard explain definition formula target meaning 
Q: What does autonomous legal verdicts mean?
A: The permitted count of autonomous final Comply or Discrepant decisions is zero. The portal raises assistive observations, while a qualified CDCS checker retains examination and disposition authority. A design boundary is distinct from a measured production output-monitoring rate. A dash in a current reading is not zero; use verified dashboard values for current readings, and keep targets and scenarios distinct.
Next: /exec/cro | Open CRO workspace

## cro_metric_misses | Missed discrepancies issuing bank refusals
Roles: CRO
Category: CRO metrics
Keywords: missed discrepancies issuing bank refusals metric dashboard explain definition formula target meaning 
Q: What does missed discrepancies issuing bank refusals mean?
A: Zero missed discrepancies or issuing-bank refusals is a safety objective. Establishing actual performance requires independently adjudicated discrepancy truth and downstream outcomes. No recorded outcome data must never be described as zero misses. A dash in a current reading is not zero; use verified dashboard values for current readings, and keep targets and scenarios distinct.
Next: /exec/cro | Open CRO workspace

## cro_metric_cdcs | CDCS certified human sign off
Roles: CRO
Category: CRO metrics
Keywords: cdcs certified human sign off metric dashboard explain definition formula target meaning 
Q: What does cdcs certified human sign off mean?
A: Every completed case must have qualified CDCS human attestation. The API checks certification, resolved findings and server-confirmed review time before eligible attestation. Attested-case count differs from an independent audit of certification validity. A dash in a current reading is not zero; use verified dashboard values for current readings, and keep targets and scenarios distinct.
Next: /exec/cro | Open CRO workspace

## cro_metric_sanctions | Automated sanctions clearances
Roles: CRO
Category: CRO metrics
Keywords: automated sanctions clearances metric dashboard explain definition formula target meaning 
Q: What does automated sanctions clearances mean?
A: Zero automated sanctions clearance is mandatory. Potential hits stay locked for authorized Financial Crime disposition; neither AI nor ordinary finding dismissal clears sanctions. The brief's 2.1 percent hit baseline is not the observed synthetic case rate. A dash in a current reading is not zero; use verified dashboard values for current readings, and keep targets and scenarios distinct.
Next: /exec/cro | Open CRO workspace

## cro_metric_dismissal | False positive dismissal rate and MRM trigger
Roles: CRO
Category: CRO metrics
Keywords: false positive dismissal rate and mrm trigger metric dashboard explain definition formula target meaning false positive positives dismissed dismissal rate slo mrm 12 15
Q: What does false positive dismissal rate and mrm trigger mean?
A: Dismissal rate equals dismissed findings divided by all reviewed findings, excluding pending ones. The SLO is below 12 percent; above 15 percent triggers MRM review. Seeded historical reviews contribute to the pilot value. A low dismissal rate alone does not prove quality because over-acceptance can hide automation bias. A dash in a current reading is not zero; use verified dashboard values for current readings, and keep targets and scenarios distinct.
Next: /exec/cro | Open CRO workspace

## cro_metric_groundedness | Exact source groundedness
Roles: CRO
Category: CRO metrics
Keywords: exact source groundedness metric dashboard explain definition formula target meaning 
Q: What does exact source groundedness mean?
A: Groundedness asks whether each finding cites the correct exact document, page and line. The target is at least 98 percent. Exact quotation establishes traceability, not necessarily correct interpretation; independent semantic review remains important. A dash in a current reading is not zero; use verified dashboard values for current readings, and keep targets and scenarios distinct.
Next: /exec/cro | Open CRO workspace

## cro_metric_golden | Golden Top 5 recall and precision
Roles: CRO
Category: CRO metrics
Keywords: golden top 5 recall and precision metric dashboard explain definition formula target meaning golden 50 pdf recall precision 98 88 90 diagnostic
Q: What does golden top 5 recall and precision mean?
A: Recall is true detected discrepancies divided by all actual discrepancies; target at least 98 percent. Precision is valid findings divided by all raised findings; target at least 88 to 90 percent. Increasing weak alerts can improve apparent coverage while hurting precision. The existing 50-PDF diagnostic evaluation is not live-model accuracy or senior-checker shadow agreement. A dash in a current reading is not zero; use verified dashboard values for current readings, and keep targets and scenarios distinct.
Next: /exec/cro | Open CRO workspace

## cro_metric_shadow | Senior CDCS shadow agreement
Roles: CRO
Category: CRO metrics
Keywords: senior cdcs shadow agreement metric dashboard explain definition formula target meaning 
Q: What does senior cdcs shadow agreement mean?
A: Shadow agreement compares system results with independently produced senior-checker judgments on paired cases. The target is at least 92 percent. Independent labels and a defined matching denominator are necessary; synthetic diagnostic recall is a different measure. A dash in a current reading is not zero; use verified dashboard values for current readings, and keep targets and scenarios distinct.
Next: /exec/cro | Open CRO workspace

## cro_metric_critique | Critique Saves
Roles: CRO
Category: CRO metrics
Keywords: critique saves metric dashboard explain definition formula target meaning 
Q: What does critique saves mean?
A: Critique Saves count candidate findings withheld by mandatory review, including unsupported hallucinations and harmless Ltd. versus Limited company-name noise. Inspect saved interceptions in the Case Pipeline under Quality, security & saved evidence. A high save count requires context: it can demonstrate useful filtering while also exposing noisy upstream candidates. A dash in a current reading is not zero; use verified dashboard values for current readings, and keep targets and scenarios distinct.
Next: /exec/cro | Open CRO workspace

## cro_metric_review_seconds | Active review seconds distribution
Roles: CRO
Category: CRO metrics
Keywords: active review seconds distribution metric dashboard explain definition formula target meaning 180 3 minutes seconds floor human timer active credited
Q: What does active review seconds distribution mean?
A: Server-credited examination time is grouped below 180 seconds, 180 to 299 seconds and at least 300 seconds. Attestation requires at least 180 credited seconds, resolved findings and the human certification checkbox. Unfinished cases below 180 seconds are not violations; foreground activity credit differs from wall-clock time. A dash in a current reading is not zero; use verified dashboard values for current readings, and keep targets and scenarios distinct.
Next: /exec/cro | Open CRO workspace

## cro_metric_rapid_accept | Rapid accept month end streak flags
Roles: CRO
Category: CRO metrics
Keywords: rapid accept month end streak flags metric dashboard explain definition formula target meaning 
Q: What does rapid accept month end streak flags mean?
A: Repeatedly accepting all findings close to the minimum review floor can indicate automation bias, especially during month-end surges. Streak escalation is an oversight signal, not proof of misconduct. Assess the sequence, source complexity and independent QA outcomes. A dash in a current reading is not zero; use verified dashboard values for current readings, and keep targets and scenarios distinct.
Next: /exec/cro | Open CRO workspace

## cro_metric_qa_selection | Blind QA selection
Roles: CRO
Category: CRO metrics
Keywords: blind qa selection metric dashboard explain definition formula target meaning 
Q: What does blind qa selection mean?
A: The policy selects 5 percent centre-stratified blind QA cases, with rapid-review escalation. The selected-case count includes explicitly seeded historical examples. Selection is not completion, and small samples need not produce exactly 5 percent observed selection. A dash in a current reading is not zero; use verified dashboard values for current readings, and keep targets and scenarios distinct.
Next: /exec/cro | Open CRO workspace

## cro_metric_qa_completion | Blind QA completion discrepancy catch rate
Roles: CRO
Category: CRO metrics
Keywords: blind qa completion discrepancy catch rate metric dashboard explain definition formula target meaning 
Q: What does blind qa completion discrepancy catch rate mean?
A: Completion measures independently reviewed cases relative to the selected QA sample. Catch rate measures discrepancies found by QA after first-line review, using a defined denominator. Sample selection alone establishes neither completion nor catch rate. A dash in a current reading is not zero; use verified dashboard values for current readings, and keep targets and scenarios distinct.
Next: /exec/cro | Open CRO workspace

## cro_metric_inventory | Model governance inventory ownership
Roles: CRO
Category: CRO metrics
Keywords: model governance inventory ownership metric dashboard explain definition formula target meaning 
Q: What does model governance inventory ownership mean?
A: Trade Operations owns the business workflow, Engineering develops and maintains the implementation, and CRO owns model and prompt governance. Formal model risk tier and an independent validator are distinct recorded assignments, not an agent-owner login. Do not invent a named validator or approval status. A dash in a current reading is not zero; use verified dashboard values for current readings, and keep targets and scenarios distinct.
Next: /exec/cro | Open CRO workspace

## cro_metric_archive_count | Immutable archive event count
Roles: CRO
Category: CRO metrics
Keywords: immutable archive event count metric dashboard explain definition formula target meaning 
Q: What does immutable archive event count mean?
A: Archive events include pre-checks, finding reviews, AI issue reports and CDCS attestations. PostgreSQL immutability triggers and signed mirrors retain the trail. Event count measures volume, not completeness or certified production WORM compliance. A dash in a current reading is not zero; use verified dashboard values for current readings, and keep targets and scenarios distinct.
Next: /exec/cro | Open CRO workspace

## cro_metric_verification | HMAC signature versus hash chain verification
Roles: CRO
Category: CRO metrics
Keywords: hmac signature versus hash chain verification metric dashboard explain definition formula target meaning hmac sha256 signatures hash chain verification verified
Q: What does hmac signature versus hash chain verification mean?
A: The case reconstructor verifies individual HMAC-SHA256 signatures on demand and offers signed JSON or PDF downloads. A linked hash chain is a different mechanism and is not established by individual HMAC verification. Global pass rate requires a defined verified-event denominator. A dash in a current reading is not zero; use verified dashboard values for current readings, and keep targets and scenarios distinct.
Next: /exec/cro | Open CRO workspace

## cro_metric_case_retention | Eight year case reconstruction retention
Roles: CRO
Category: CRO metrics
Keywords: eight year case reconstruction retention metric dashboard explain definition formula target meaning 
Q: What does eight year case reconstruction retention mean?
A: Each archive event carries an eight-year retain-until policy date. Retained hashes, trusted LC terms, findings, model/prompt versions, costs and human decisions support reconstruction. A policy date does not prove eight years of independently certified storage compliance. A dash in a current reading is not zero; use verified dashboard values for current readings, and keep targets and scenarios distinct.
Next: /exec/cro | Open CRO workspace

## cro_metric_model_retention | Ten year decommissioned model documentation
Roles: CRO
Category: CRO metrics
Keywords: ten year decommissioned model documentation metric dashboard explain definition formula target meaning 
Q: What does ten year decommissioned model documentation mean?
A: The target is at least ten years of retained documentation for decommissioned models, covering approvals, validation, versions and retirement rationale. This concerns model lifecycle records, not the eight-year retention policy for individual LC cases. A dash in a current reading is not zero; use verified dashboard values for current readings, and keep targets and scenarios distinct.
Next: /exec/cro | Open CRO workspace

## cro_metric_synthetic_incidents | Synthetic threat and incident report
Roles: CRO
Category: CRO metrics
Keywords: swift fraud payment instructions client document script xss prompt injection hidden active pdf threat incident report existing synthetic scan
Q: Where can Risk inspect synthetic threat incidents and checker AI reports?
A: The CRO Threat and incident report scans the existing centre-eligible synthetic LC bundles and shares the latest saved scan with the CISO dashboard. It reports suspicious SWIFT/payment instruction patterns, prompt injection, client-document script payloads, hidden/active PDF content, delimiter escapes and other PDF security rejections. This is passive document inspection with zero model calls and no SWIFT-network or live-customer integration. Findings are suspected instructions or security detections, not confirmed fraud. Multiple vectors in one PDF are separate findings; repeated scans replace the displayed snapshot rather than inflate counts. Incident details show the case, document, category, outcome, reason and SHA-256 evidence fingerprint; JSON export is available. Gate-blocked content and review-only flags are distinct. CRO can also inspect checker-reported AI issue titles and explanations, separately from detected threats. Scanning appends signed audit evidence without changing customer review decisions. Formal investigation and resolution are human activities; there is no automatic sanctions clearance or fraud verdict.
Next: /exec/cro | Open CRO metrics
