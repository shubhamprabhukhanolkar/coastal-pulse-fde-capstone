# End-to-End Business Process & System Logic
Version: 1.0.0. Scope: assistive Top-5 export LC pre-check, local pilot. These Q&A records describe the implemented system and its limits.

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
A: The authenticated React UI sends a bundle to the FastAPI backend. Intake validates and indexes PDFs, deterministic rules check dates and amounts, sanctions pre-screening checks extracted entities, and cross-document extraction examines goods and consistency. The mandatory critic validates candidate citations before triage. A checker examines sources, reviews findings, completes the active floor and attests. Signed audit events preserve the trail; copied notes are entered manually in the Trade Platform.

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
A: The cross-document check compares Commercial Invoice goods against trusted LC field 45A under Art. 18(c). A material grade difference such as 41Cr4 versus 42CrMo4 is retained with an exact quote for a checker. Diagnostic mode uses strict labeled-field comparisons and does not claim open-ended semantic understanding. The checker determines whether the evidence is substantive.

## endorsements | Check endorsement and cross-document consistency
Roles: ALL
Category: Business rules
Keywords: endorsement carrier order signed signature certificate origin weight units packing inconsistency
Q: What does the fifth discrepancy category cover?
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
A: All model requests originate in the backend gateway. Gemini is primary and Groq GPT-OSS 120B is fallback when the primary key is missing, an outage is forced, requests time out or fail with retryable errors, or response schemas exhaust retries. Responses are schema-validated and inspected before use. PORTAL_ASSISTANT_LIVE enables the assistant's interpretation, generation and critic calls separately from ALLOW_EXTERNAL_AI for other workflows. Disabled or unavailable providers produce a labeled local knowledge fallback. The answer's model label identifies the actual generating provider and model; fallback text is not labeled as LLM-generated. The UI never contains provider keys, and Vertex AI is disabled.

## critic | Understand the mandatory critic
Roles: ALL
Category: System logic
Keywords: critic grounding citation false positive noise ltd limited punctuation hallucination saves
Q: What does the critic prevent?
A: Every candidate finding and document chat response is checked for exact document and page quote grounding. The critic suppresses trivial Ltd./Limited or punctuation noise and removes autonomous legal-verdict phrasing. Rejected finding candidates create manual-verification gaps. Critique saves are visible in Agent Orchestrator. Exact quote matching verifies source occurrence, not the truth of every interpretation.

## assistant_grounding | Understand assistant grounding
Roles: ALL
Category: System logic
Keywords: assistant knowledge retrieval rag grounded files sources faq unsupported hallucination
Q: How is this assistant grounded?
A: The RAG assistant first interprets the question and recent conversation, then retrieves role-eligible records from portal_guide_kb.md and business_process_kb.md. It adapts the generation prompt to the question, logged-in role and server-verified presentation state without changing saved prompt versions. The LLM composes a concise answer with exact supporting quotes. The critic checks quote occurrence and whether the evidence supports each claim; rejected or unavailable generation falls back to labeled local knowledge. Unsupported topics receive a knowledge-gap response. Navigation actions come from reviewed records, not invented model URLs. Each generated answer displays its actual provider and model.

## review_controls | Understand human review and QA
Roles: ALL
Category: System logic
Keywords: human review legal decision attestation active floor blind qa 5 percent rapid acceptance
Q: How does the system reduce automation bias?
A: Only a qualified checker can confirm or dismiss findings and attest. The server requires at least 180 active seconds, all findings reviewed and a legal attestation. Sanctions, security, manual and pending routes cannot be completed through this flow. A stable centre-stratified 5% sample and rapid-review streak escalation flag cases for blind QA. Sampling flags are not a completed independent QA program.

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
A: Tier 1 is a code-locked security envelope covering passive documents, citations, read-only behavior and human authority. Tier 2 contains versioned interpretation and response guidance. The tuner proposes candidates from user feedback and centre-scoped dismissals. Local synthetic regression runs alongside the diff. CRO activation changes the local active version; it does not prove candidate live-model quality.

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
A: At 1,444 portal LCs per month and 1,200 INR per checker hour, 18 saved minutes free 5,198.4 hours annually and yield 399,840 INR monthly net after 120,000 INR fixed run cost. Nine minutes free 2,599.2 hours and yield 139,920 INR monthly net. A 2,400,000 INR build gives exact payback of 6.0024 or 17.1527 months; brief headlines are 6.0 and 17.1 using rounded intermediate values. Redirected capacity supports complex LCs and mentoring, never headcount cuts. Exporter-days and refusal exposure are separate proxies outside ROI.

## quality | Interpret the quality scorecards
Roles: ALL
Category: Risk & audit
Keywords: quality slo accuracy precision recall benchmark golden 50 shadow unmeasured metrics
Q: Do the quality scorecards prove production accuracy?
A: The 50-bundle structured synthetic regression checks local rules, citation grounding and five injection cases. Pilot targets include at least 88% precision, 90% golden precision, 98% Top-5 recall and groundedness, below 12% dismissal and at least 92% shadow agreement. Synthetic results do not establish live-model quality or shadow agreement. No autonomous legal decisions are allowed regardless of benchmark scores.

## troubleshooting | Resolve common local issues
Roles: ALL
Category: Troubleshooting
Keywords: error failed unavailable connection empty not working troubleshoot loading clipboard render pdf
Q: What should I inspect when a feature is unavailable?
A: Check the presentation trace and evidence gaps first. For a disabled review button, inspect active time, pending flags, attestation and routing holds. For access errors, check the role and session. For a PDF render error, inspect indexed source lines; a source-hash mismatch requires integrity review. Diagnostic mode may be intentional because external AI is disabled. Ask the local operator to inspect server health and runtime logs for connection failures; never paste API keys into chat.

## workspace_boundary | Respect first-line and second-line roles
Roles: ALL
Category: Risk & audit
Keywords: roles permission governance assignment checker cro cfo ciso workspace
Q: Can second-line risk reviewers act as operational checkers?
A: No. CHECKER alone can submit bundles, assign operational work, review findings and attest. CRO inspects cases in a read-only second-line QA view, reconstructs audits and governs prompt activation. CFO monitors volume and finance without case workbench access. CISO inspects security, traces and read-only prompts without queue or workbench access. Use Switch Demo Persona in the topbar for a different workspace.
