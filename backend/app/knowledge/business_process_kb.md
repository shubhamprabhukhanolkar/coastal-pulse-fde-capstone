# End-to-End Business Process & System Logic
Version: 2.0.0. Reviewed: 29 November 2026. Scope: assistive Top-5 export LC pre-check, local pilot. These Q&A records describe the implemented system and its limits.

## purpose | Understand the business problem
Roles: ALL
Category: Business process
Keywords: business purpose bank export letter credit lc queue delay turnaround root cause
Q: Why does Coastal Pulse exist?
A: Coastal Commerce Bank handles 3,800 export LC presentations monthly across Chennai, Mumbai and Delhi. Median turnaround is four working days although checking averages 55 minutes; about 70% of delay is queue waiting. The pilot targets the 38% digital portal channel and removes its habitual 2 PM next-day hold. The goal is assistive pre-check and intraday triage with qualified human decisions.

## pipeline | Follow the end-to-end workflow
Roles: ALL
Category: Business process
Keywords: architecture backend system end to end flow stages pipeline processing
Q: How does a presentation move through the system?
A: Previously submitted digital cases are preloaded with diagnostic checks so the analyst starts in a populated queue. Only CHECKER can simulate customer intake or run customer-workbench analysis. CFO, CISO and CRO can execute isolated server-owned synthetic bundles from Case Pipeline; these runs do not enter the operational queue or attest original cases. Intake validates/indexes PDFs. Cited field extraction prepares source-linked values; exact date/amount rules and independent local sanctions screening run before routing. AI runs additionally use semantic comparison and an independent semantic evidence critic, followed by exact-source validation. A qualified checker examines sources, resolves findings and completes server-confirmed review before attesting. CRO inspects the same evidence read-only. Signed audit events retain the trail, and any official bank decision or Trade Platform entry remains manual and outside this prototype.

## documents | Know the seven pilot documents
Roles: ALL
Category: Business process
Keywords: seven 7 documents invoice bill lading packing origin insurance inspection draft currency scope
Q: Which documents are in scope?
A: The seven standard documents are Commercial Invoice, Bill of Lading, Packing List, Certificate of Origin, Insurance Certificate, Inspection Certificate and Draft or Bill of Exchange. The pilot requires extractable text-layer PDFs, at most seven documents and one currency. Physical scans and TIFFs stay outside the automated pilot lane; the portal does not run OCR or vision.

## shipment | Check the shipment date
Roles: ALL
Category: Business rules
Keywords: late shipment onboard on board latest date article 20 14c
Q: How is late shipment detected?
A: The deterministic engine compares the B/L on-board date with the trusted LC latest shipment date. A later on-board date produces a cited late-shipment observation under the scoped UCP 600 Art. 20 / 14(c) rule. Missing or unparseable dates create evidence gaps for manual examination. The engine does not issue a final legal decision.

## presentation_period | Check the presentation deadline
Roles: ALL
Category: Business rules
Keywords: presentation expiry period deadline 21 calendar days 6 14c
Q: How are presentation period and expiry checked?
A: The presentation deadline is the earlier of the LC expiry date and the on-board date plus the LC presentation period, defaulting to 21 calendar days. Presentation after that deadline creates a cited observation under UCP 600 Art. 6 / 14(c). These are calendar-day calculations, not a calculation of the bank's examination period.

## arithmetic | Check amounts and currencies
Roles: ALL
Category: Business rules
Keywords: arithmetic amount credit available total draft invoice currency exceed tolerance
Q: How are credit amount and arithmetic conflicts checked?
A: Invoice and draft totals are compared against the LC available amount, and their currencies and totals are compared with each other. Exceedance or disagreement produces a cited observation under the scoped Art. 18 / 30 rules. Multiple currencies route to standard manual review. The local slice does not infer unstated tolerances; uncertain or missing values require human examination.

## goods | Compare goods with field 45A
Roles: ALL
Category: Business rules
Keywords: goods description mismatch field 45a grade 41cr4 42crmo4 invoice steel
Q: Why is a goods-description difference important?
A: Invoice goods are compared with trusted LC field 45A under the scoped Art. 18(c) check. A material grade difference such as 41Cr4 versus 42CrMo4 needs an exact quote. Diagnostic mode uses local labeled fields and constrained wording/format equivalence; it does not claim general semantic understanding. An explicit synthetic AI run can assess meaning with the model, subject to independent semantic critique and exact-source validation. Missing or unsupported evidence becomes a gap. A qualified checker determines significance.

## endorsements | Check endorsement and cross-document consistency
Roles: ALL
Category: Business rules
Keywords: endorsement carrier order signed signature certificate origin weight units packing inconsistency
Q: What do endorsement and cross-document checks cover?
A: The scoped Art. 14(d) / 20 checks examine required B/L carrier/order endorsement, COO signature and packing-list versus invoice weight or units. Explicit missing fields or inconsistent labeled values create observations; absent or unrecognized evidence creates manual-review gaps. Every retained observation needs an exact source quote. The check does not replace full human examination.

## lanes | Understand triage lanes
Roles: ALL
Category: Business process
Keywords: lane fast track ready zero flags cited precheck manual sanctions locked security pending
Q: What does each routing badge mean?
A: FAST_TRACK_READY means zero retained Top-5 flags with the scoped checks and routing gates satisfied; human examination is still required. CITED_PRECHECK means cited observations await checker review. SANCTIONS_LOCKED reserves potential hits for Financial Crime. STANDARD_MANUAL_QUEUE covers complexity, uncertain evidence or budget holds. SECURITY_BLOCKED quarantines rejected instructions or hidden text. PRECHECK_PENDING means processing has not completed.

## sanctions_logic | Understand Day-0 sanctions screening
Roles: ALL
Category: Security
Keywords: sanctions screening parties vessel imo ports financial crime simulator auto cleared
Q: How is sanctions screening implemented?
A: Extracted exporter, applicant, consignee, carrier, vessel, IMO and port fields are passed to the local Financial Crime simulator. Its explicit synthetic watch-list generates potential matches and reference IDs. A potential match locks Fast-Track. There is no clearance endpoint, and the database enforces auto_cleared = FALSE. The simulator is not a live sanctions service.

## sandbox | Understand PDF security and trust boundaries
Roles: ALL
Category: Security
Keywords: sandbox injection hidden white text untrusted pdf sha hash malicious payload 20 mb
Q: How are untrusted documents isolated?
A: Intake checks the 20 MB combined limit, PDF signature, encryption, page/text limits, extractable text and active content. It blocks detected instruction overrides and hidden white text before model access. Indexed text is wrapped as passive UNTRUSTED_TRADE_DOC data. SHA-256 hashes record intake evidence, and PDF downloads recheck hashes. Failed checks block or route to manual review; exporter text cannot change trusted LC terms.

## abac | Understand centre isolation
Roles: ALL
Category: Security
Keywords: abac manifest centre center access 403 404 unauthorized expired session entitlement
Q: How is access restricted to my centre?
A: A signed session identifies the logged-in database user. Signed daily India-date entitlement manifests restrict access to the user's centre. Missing or invalid manifests fail closed. Presentation, PDF, upload, ledger and audit endpoints enforce centre scope, and executive APIs also enforce role. A missing or invalid session requires signing in again; an isolated presentation may appear not found.

## providers | Understand Gemini and Groq fallback
Roles: ALL
Category: System logic
Keywords: gemini groq fallback outage provider model api retry timeout 429 500 keys diagnostic
Q: How does provider failover work?
A: All model requests originate in the backend. Gemini is primary and Groq is fallback for a missing primary key, forced fallback, retryable failure or exhausted schema attempts, within budgets. PORTAL_ASSISTANT_LIVE scopes query interpretation, guidance generation and its independent critic; SYNTHETIC_PRECHECK_LIVE separately scopes explicit synthetic field/comparison/evidence-critic actions. Ordinary uploads are not enabled by that synthetic flag. ALLOW_EXTERNAL_AI is the broader workflow switch. Disabled/unavailable providers produce honest diagnostic or local knowledge responses; model badges show the provider that actually generated text. Provider keys stay server-side. Public Gemini/Groq APIs do not prove India-only processing; Vertex AI is disabled.

## critic | Understand the mandatory critic
Roles: ALL
Category: System logic
Keywords: critic grounding citation false positive noise ltd limited punctuation hallucination saves
Q: What does the critic prevent?
A: Every retained candidate needs an exact indexed document/page quote and relevant comparison basis. The mandatory critic suppresses irrelevant citations, trivial company-name/punctuation noise and autonomous legal-verdict phrasing. AI semantic candidates also undergo independent semantic evidence review. Rejected or incomplete analysis prevents unsupported clean fast-tracking. CISO and CRO can inspect critique saves in their respective agents workspace; CHECKER sees its permitted saved workbench trace. Exact text occurrence alone does not prove an interpretation correct.

## assistant_grounding | Understand assistant grounding
Roles: ALL
Category: System logic
Keywords: assistant knowledge retrieval rag grounded files sources faq unsupported hallucination
Q: How is this assistant grounded?
A: Portal Assistant resolves the authenticated role and permitted workspace first, then combines role-eligible reviewed guidance with server-verified selected-case workflow state. It interprets the current question and bounded recent history, retrieves from portal_guide_kb.md and business_process_kb.md, and composes an answer with exact supporting quotes. A separate grounding critic checks the claims against both sources and the verified role/state. Unpermitted navigation is rejected, and clickable actions are selected by backend rules rather than the model. Unsupported topics receive a knowledge gap; failed or rejected generation falls back to cited local guidance. Knowledge versions and a content revision identify which reviewed files supported the response. It never edits saved prompts or performs operational actions.

## review_controls | Understand human review and QA
Roles: ALL
Category: System logic
Keywords: human review legal decision attestation active floor blind qa 5 percent rapid acceptance
Q: How does the system reduce automation bias?
A: Only a qualified first-line CHECKER can review findings or attest. The clock displays one-second increments, but at least 180 seconds of server-confirmed active credit, all findings resolved and the CDCS checkbox are required. CRO’s second-line QA view has no timer, review or attestation controls. Separate sanctions/security/manual/pending routes remain blocked. Actual attestation selects stable centre-stratified QA samples with rapid-review escalation. Seeded historical QA markers are explicitly fictional examples, not evidence that an independent QA program has completed.

## worm | Understand the eight-year audit archive
Roles: ALL
Category: Risk & audit
Keywords: worm audit immutable retention eight 8 year signed json archive postgres mirror
Q: What evidence is retained in the audit archive?
A: Audit events retain PDF hashes, trusted LC snapshots, rule/model/prompt versions, raw and critiqued observations, provider costs, sanctions references, review duration and attestation. PostgreSQL triggers reject updates, deletes and truncation. Signed JSON mirrors reconcile from committed records; CRO can download reconstructed JSON/PDF packets. This is a local WORM simulation: the database owner can alter schema, and disk mirrors are signed rather than hardware-locked.

## prompts_logic | Understand the two prompt tiers
Roles: ALL
Category: System logic
Keywords: prompt tier one two immutable tuner benchmark version security envelope rollback
Q: Why are there two prompt tiers?
A: Tier 1 is a code-locked security envelope covering passive documents, citations, read-only behavior and human authority. Tier 2 contains versioned interpretation and response guidance. CHECKER submits source-linked Report AI Issue feedback beside workbench findings, retained in signed audit records for CRO review. Only CRO uses the tuner to propose candidates from reviewed feedback and centre-scoped dismissals. Local synthetic regression runs alongside the diff. CRO activation changes the local active version; it does not prove candidate live-model quality.

## cost | Understand token costs and the budget cap
Roles: ALL
Category: Finance
Keywords: cost token thinking reasoning cached budget cap 85 12 ledger usd inr groq
Q: How are AI costs measured and controlled?
A: Provider usage records input, visible output, thinking and cached tokens, model/provider, fallback, latency and USD/INR cost at an FX scenario of 92.99. Groq reasoning is separated from its completion total to avoid double billing. The pre-call budget uses conservative retry allowances and the 12 INR side-cost allocation against an 85 INR per-LC cap. Unknown usage is marked unmetered and reserves budget pending reconciliation. Diagnostic answers incur no provider charge.

## roi | Understand base and half-right economics
Roles: ALL
Category: Finance
Keywords: roi base half right payback savings fte hours 18 9 minutes investment refusal exporter
Q: What are the ROI assumptions and their limits?
A: ROI models three-centre bank-wide portal scale: 1,444 presentations/month across all three centres, not Centre 1 alone. At 1,200 INR/hour, an assumed 18 minutes saved yields 5,198.4 annual hours and 399,840 INR monthly net after 120,000 INR fixed run cost. Nine minutes yields 2,599.2 hours and 139,920 INR monthly net. A 2,400,000 INR build gives exact payback 6.0024 or 17.1527 months; the brief headlines use 6.0 and 17.1 with rounded intermediates, while rounding the exact half-right value to one decimal gives 17.2. These are projections, not measured savings. Centre 1 provider spend is a separate ledger. Capacity supports complex cases and mentoring; retention and refusal exposure remain proxies outside net ROI.

## quality | Interpret the quality scorecards
Roles: ALL
Category: Risk & audit
Keywords: quality slo accuracy precision recall benchmark golden 50 shadow unmeasured metrics
Q: Do the quality scorecards prove production accuracy?
A: There are two distinct local test assets: the 50-case in-memory structured benchmark and the rendered 50-bundle / 350-PDF golden evaluation, whose composition is 16 clean, 29 discrepant and five adversarial bundles. Neither proves live-model accuracy. CISO and CRO can choose Evaluate 50 PDF bundles in their agents workspace; this checks actual fixture PDFs and manifest hashes without model calls. Targets include 88% precision, 90% golden precision, 98% recall/groundedness, below 12% dismissal and 92% shadow agreement. Synthetic results do not establish those production or shadow outcomes.

## troubleshooting | Resolve common local issues
Roles: ALL
Category: Troubleshooting
Keywords: error failed unavailable connection empty not working troubleshoot loading clipboard render pdf
Q: What should I inspect when a feature is unavailable?
A: Check your signed-in role and permitted sidebar first: an unauthorized URL redirects to your landing page and cannot be unlocked by chat. CHECKER/CRO can inspect case sources and saved traces; CISO inspects its gateway trace/security dashboard; CFO uses read-only SLA telemetry and finance. For PDF differences compare the exact case and file: the renderer preserves source styling. A hash conflict requires integrity review. For a disabled attestation, CHECKER checks verified time, pending findings, the checkbox and lane holds. Refresh after a new live revision if assets are stale. Local diagnostic mode may be intentional. Ask the operator to inspect health/logs for connection or deployment failures; never paste keys into chat.

## workspace_boundary | Respect first-line and second-line roles
Roles: ALL
Category: Risk & audit
Keywords: roles permission governance assignment checker cro cfo ciso workspace
Q: Can second-line risk reviewers act as operational checkers?
A: No. CHECKER alone can submit bundles, assign operational work, review findings and attest. CRO inspects cases in a read-only second-line QA view, reconstructs audits and governs prompt activation. CFO monitors volume and finance without case workbench access. CISO inspects security, traces and read-only prompts without queue or workbench access. Use Switch Demo Persona in the topbar for a different workspace.

## sla_simulation | Interpret queue SLA telemetry
Roles: ALL
Category: Business process
Keywords: sla age target deadline business hours working day timezone weekend holiday volume
Q: How is the one-working-day SLA shown?
A: Queue telemetry uses a simulated nine-business-hour target with weekdays 09:00–18:00 India time; holidays are not modeled. Received age/deadline, fixed document presentation dates and active human review time are different clocks. Completed cases show review complete. The digital 2 PM hold is waived and the 2023 legacy auto-check suppressed. Neither simulated deadlines nor the dashboard establish a measured four-day-to-one-day improvement.

## historical_reviews | Interpret the seeded dismissal rate
Roles: ALL
Category: Risk & audit
Keywords: historical seeded reviews dismissal 7.7 12 13 confirmed attested blind qa dashboard
Q: Why does CRO initially show a 7.7% dismissal rate?
A: Two separate LC-HIST-20261125 demo cases contain 12 confirmed findings and one dismissed company-name tolerance observation, two completed qualified attestations and one explicit seeded QA example. One dismissal among 13 reviewed findings is 7.7%; subsequent human reviews change the rate. These are labeled historical simulation fixtures with signed audit records, not observed live analyst behavior. Flagship walkthrough cases are not pre-reviewed or sealed by this historical seed.

## agent_accountability | Understand accountable agent ownership
Roles: ALL
Category: Risk & audit
Keywords: agent owner owns ownership accountable trade finance cfo ciso cro engineering responsibility
Q: Who owns the agents in principle?
A: Trade Finance / Trade Operations owns the business pre-check and triage workflow; qualified CDCS checkers own individual document examination. CRO owns model/prompt governance and independent evidence standards; CISO owns security control requirements; Financial Crime owns every sanctions-hit disposition; CFO owns cost/economic oversight. Engineering maintains implementations and provider configuration. These are accountability distinctions, not an agent-owner account or a grant of all portal permissions.

## source_integrity | Preserve original document evidence
Roles: ALL
Category: Security
Keywords: pdf hash sha256 source original archived migration upgrade immutable realistic
Q: How are realistic PDFs upgraded without breaking audit integrity?
A: Seeded realistic files are loaded from the server-owned bundle library and indexed by actual bytes. Untouched primary examples can be upgraded to matching realistic bundles using versioned content-addressed paths, with refreshed document hashes/pages and recomputed untouched machine findings. Reviewed or attested cases are preserved. Old files and signed immutable audit events remain intact; source downloads verify stored hashes. Startup is idempotent and the golden set checks its own manifest. No viewer operation silently rewrites PDF evidence.
