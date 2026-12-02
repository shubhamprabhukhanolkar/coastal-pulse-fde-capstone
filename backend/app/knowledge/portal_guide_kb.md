# Portal Navigation & Role-Based Workflows
Version: 2.2.0. Reviewed: 2 December 2026. Scope: current local Coastal Pulse UI. These records are the authoritative portal guidance; Next fields are application routes, not automation tools.

## welcome | Find your next step
Roles: ALL
Category: Getting started
Keywords: start welcome overview navigate where next portal
Q: Where should I start in Coastal Pulse?
A: Start in your signed-in workspace. Trade Operations lands in Triage Queue; Finance in Commercial & FinOps; Security in Security & Residency; Risk & Assurance in Model Risk & Audit. Each sidebar contains only that role’s permitted screens. Portal Assistant explains navigation and workflows but cannot execute business actions.

## assistant_voice | Read answers aloud and dictate questions
Roles: ALL
Category: Getting started
Keywords: voice speech microphone audio dictation transcribe read aloud listen accessibility
Q: Can I listen to an answer or dictate a question?
A: In Portal Assistant, select Read aloud beside a completed answer; select Stop to end playback. The microphone beside Send starts browser voice dictation and requests microphone permission. Stop dictation to edit the draft, then select Send yourself; dictation never sends automatically. Existing draft text is preserved before the transcript. Browser recognition support varies and may require internet or send audio to the browser vendor. If unavailable or denied, type normally. Read aloud uses browser speech synthesis, preferring a local voice when available. Neither feature adds a paid AI speech API. Starting dictation stops playback; returning Home, leaving the assistant or hiding the tab stops voice activity. Audio brief remains a separate overview in the chat header; the global sound toggle controls interface effects.

## identity | Switch accounts and roles
Roles: ALL
Category: Getting started
Keywords: login account persona sso sign in switch role permissions
Q: How do I switch my role or account?
A: Open your profile chip in the top-right header and choose Switch Demo Persona. Select Trade Operations • Senior CDCS, Finance • CFO, Security • CISO, or Risk & Assurance • CRO to sign in directly to that workspace. Theme and interface-sound preferences are preserved. Return to Entry Screen (Sign Out) ends the session. The desktop sidebar Switch persona also returns to entry. This is a demo persona simulator, not enterprise SSO; switching is explicit and does not grant your current session another role’s permissions.

## permissions | Understand role permissions
Roles: ALL
Category: Getting started
Keywords: permission forbidden access denied roles who can checker cfo ciso cro
Q: Which actions can each role perform?
A: The sidebar is role-separated, with no locked cross-role dashboard links. CHECKER has Triage Queue, dynamic Case Workbench and Portal Assistant. CFO has Commercial & FinOps, read-only SLA & Volume Pulse, Case Pipeline and Portal Assistant. CISO has Security & Residency, read-only Security Envelope, Case Pipeline and Portal Assistant. CRO has Model Risk & Audit, Prompt Governance, QA Case Audit, Case Pipeline and Portal Assistant. Only CHECKER submits customer bundles, assigns checkers and performs qualified customer-case review or attestation. CFO, CISO and CRO may run isolated server-owned synthetic analyses from Case Pipeline, without modifying original customer cases. CRO audits cases read-only and governs prompt activation. CFO cannot open workbenches, agents or prompts; CISO cannot open the queue or workbenches; CHECKER cannot open agents or executive dashboards. Unauthorized URLs redirect to the role’s landing page with a brief notice. API guards enforce sensitive actions separately.

## queue | Search and prioritize presentations
Roles: CHECKER
Category: Navigation
Keywords: queue search sort filter lane expiring worklist triage
Q: How do I find a presentation?
A: Open Triage Queue. Search by exporter or LC identifier, choose a lane filter, and select Expiring first or Newest first. Three summary cards filter Fast-Track Ready, Cited Pre-Check and Sanctions Hold. All bundles counts every presentation in your centre, while search narrows the displayed results. Eight cases appear per page, with numbered pages and Previous/Next controls. Open workbench on a case to inspect PDFs and citations. The two status badges show the digital 2 PM hold waived and the noisy 2023 auto-check suppressed. One working day is a target, not measured turnaround.
Next: /queue | Open Triage Queue

## upload | Upload a digital bundle
Roles: CHECKER
Category: Document review
Keywords: upload drag drop pdf bundle intake add documents
Q: How do I upload an LC PDF bundle?
A: Triage Queue already contains synthetic customer submissions with extraction, findings and triage results ready for analyst review. Open a case with Open workbench. Customers submit documents through the trade portal; Demo Portal Intake Simulator is a demo control for creating a new incoming case. In that simulator choose the source LC whose trusted terms should be used, then drop or browse the PDF files, or choose a scenario in Synthetic demo library. Select Run assistive pre-check and follow the live pipeline trace. Open the resulting presentation when processing completes. Each simulated submission creates a separate presentation. The combined bundle cap is 20 MB; the pilot lane needs the seven standard text-layer documents in one currency.
Next: /queue | Upload from Triage Queue

## evidence | Inspect a cited source
Roles: CHECKER,CRO
Category: Document review
Keywords: pdf compare citation quote highlight source page line documents tabs
Q: How do I verify a finding against the PDF?
A: Trade Operations opens Case Workbench from the queue; CRO opens a case from QA Case Audit in a second-line read-only view. Inspect the Extracted evidence comparison table against trusted LC terms. Select a source or Compare counterpart to choose the relevant PDF, page and highlighted quote. Document tabs are ordered with Commercial Invoice first, followed by Bill of Lading, Packing List, Certificate of Origin, Insurance Certificate, Inspection Certificate and Draft. Use page controls and Indexed source text to examine the complete bundle. Exact source occurrence is not an automatic legal verdict.
Next: /queue | Select a presentation

## review | Confirm or dismiss an observation
Roles: CHECKER
Category: Document review
Keywords: confirm dismiss reason flag pending discrepancy review observations
Q: How do I review a cited observation?
A: In the workbench inspect the original PDF and LC clause before selecting Confirm observation. Use Dismiss with reason when the flag is unsupported; enter a substantive reason of at least ten characters and select Record dismissal. Review every pending finding. Confirmation records an observation, not a final legal decision. An attested review is sealed and cannot be edited.

## review_floor | Complete active examination
Roles: CHECKER
Category: Document review
Keywords: timer floor time heartbeat 180 seconds three minutes idle disabled attest
Q: Why is the attestation button disabled or the clock paused?
A: The visible clock advances every second during active, visible and focused source review. It pauses when the tab is hidden, unfocused or idle. The backend still verifies review credit through five-second heartbeats; the display can preview only the current verification window and never unlocks attestation by itself. At 03:00 it may briefly say Confirming review time with the server. At least 180 server-confirmed seconds, all findings reviewed, the CDCS checkbox and an eligible lane are required. Sanctions, security, manual and pending routes cannot use ordinary completion. A failed heartbeat stops the preview until synchronization resumes.

## attest | Attest and copy cited notes
Roles: CHECKER
Category: Document review
Keywords: attest attestation copy notes clipboard trade platform complete finish sign
Q: How do I finish a checker review?
A: After examining every source document, reviewing all findings and completing at least 180 active seconds, select the CDCS legal attestation checkbox. Select Attest & copy notes for Trade UI. The server seals and archives the review before returning cited notes. Enter notes manually into the Trade Platform UI and make the separate authorized legal decision there. If clipboard access fails, copy from the notes text area.

## sealed | Reopen a completed review
Roles: CHECKER
Category: Document review
Keywords: sealed finished completed attested notes reopen copy again
Q: What can I do after attesting a presentation?
A: An attested review is sealed. Reopen the workbench to inspect the recorded evidence and use Copy cited notes again to retrieve the archived notes. Finding statuses cannot be changed after attestation. Select another presentation from Triage Queue when your manual Trade Platform work is complete.
Next: /queue | Return to Triage Queue

## sanctions | Handle a sanctions hold
Roles: CHECKER,CRO
Category: Troubleshooting
Keywords: sanctions locked vessel hit financial crime clear hold match
Q: What should I do with a potential sanctions match?
A: Inspect the workbench’s Financial Crime hold and screening reference. CHECKER performs permitted source examination; CRO inspects the same evidence in read-only QA audit mode. Fast-Track remains locked. Refer a potential match to the authorized Financial Crime analyst through the bank’s existing process. This portal has no sanctions clearance action; switching persona or dismissing discrepancy findings does not release a sanctions hold.
Next: /queue | Inspect held presentations

## manual | Handle a manual or security route
Roles: CHECKER,CRO
Category: Troubleshooting
Keywords: manual standard blocked security scanned tiff evidence gaps unknown incomplete
Q: Why was a bundle sent to manual review or security quarantine?
A: Inspect the case’s routing badge, saved trace and evidence gaps. Scans, unknown or duplicate document types, incomplete evidence, more than seven documents and currency conflicts require manual examination. Injection or hidden-text detections are security blocks. CHECKER follows the separate manual process; CRO records second-line assurance observations without reviewing or attesting on the checker’s behalf. The assistant cannot bypass a hold.
Next: /queue | Inspect the presentation route

## processing | Follow an in-progress pre-check
Roles: CHECKER,CRO
Category: Troubleshooting
Keywords: pending processing waiting precheck running progress unfinished pipeline
Q: What should I do while a pre-check is still running?
A: PRECHECK_PENDING means the supervised pipeline has not completed. CHECKER follows the submission trace or saved workbench trace and refreshes Triage Queue. CRO can inspect case traces through Case Pipeline or the read-only QA workbench. Do not attempt attestation before processing completes. If processing remains unavailable, ask the project operator to inspect backend health and runtime logs; the assistant cannot restart or override it.
Next: /queue | Inspect case status

## agents | Inspect the supervised pipeline
Roles: CISO,CRO
Category: Navigation
Keywords: agents orchestrator topology trace critique saves quality pipeline
Q: Where can I inspect agent activity and critique saves?
A: CISO and CRO open Case Pipeline. Its animated diagram shows the selected isolated run. Expand Quality, security & saved evidence below it for the 50 rendered-PDF golden evaluation, structured-check quality scores, critique interceptions and historical customer-case execution traces. The separate Gateway & Sandbox Trace and Orchestrator screens are retired; old trace-page bookmarks redirect to Case Pipeline. Evaluate 50 PDF bundles makes no model calls, and diagnostic scores are not live-model accuracy or shadow agreement. Use fallback model on next run applies to the next Run on this page, not global provider settings or completed results. These controls never disable critics or human decision gates.
Next: /pipeline | Open Case Pipeline

## prompts | Report an AI issue
Roles: CHECKER
Category: Navigation
Keywords: prompt studio tune revision feedback candidate benchmark tier diff
Q: How do I report an incorrect AI finding?
A: Open a case from Triage Queue. Beside the relevant finding in Case Workbench, select Report AI Issue. Inspect the finding title, exact document citation and LC clause, then explain the error and submit. The report is saved with signed audit evidence for CRO review. It does not confirm or dismiss a finding or change an active prompt. CHECKER has no prompt studio or prompt editing access. CRO reviews these reports in Prompt Governance and owns candidate revisions, comparisons, activation and restore.
Next: /queue | Find a case to report an AI issue

## rollback | Activate or restore a prompt version
Roles: CRO
Category: Risk & audit
Keywords: activate rollback restore version prompt history
Q: How can CRO activate or roll back a prompt version?
A: In Prompt Governance inspect a candidate’s content, diff, provenance and local scorecard. Use Activate local prompt candidate to select it; Version history offers Restore for a saved inactive version. Only CRO can activate or restore. Tier 1 remains code-locked. The structured scorecard does not measure candidate behavior on a live model, and activation is not production bank rollout approval.
Next: /prompts | Open Prompt Governance

## finance | Explore ROI and actual AI costs
Roles: CFO
Category: Finance
Keywords: cfo finance roi payback cost spending ledger tokens base half sensitivity
Q: Where do I check financial value and AI spend?
A: Open Commercial & FinOps. Base 18 min and Half-right 9 min are three-centre portal-scale scenarios using 1,444 LCs/month; all four scenario KPIs are labeled 3-CENTRE PORTAL SCALE. Unit economics and the per-action token ledger are actual Centre 1 prototype records labeled PILOT CENTRE 1 • LIVE, not bank-wide measured savings. Inspect provider/model, token categories, USD/INR and latency. Unknown failed usage remains unmetered pending reconciliation. CFO also has SLA & Volume Pulse for read-only queue telemetry, but no case workbench, agents, prompts, submission, assignment or review controls.
Next: /exec/cfo | Open Commercial & FinOps

## security | Run an adversarial PDF exercise
Roles: CISO
Category: Security
Keywords: ciso security residency red team adversarial injection test abac payload
Q: How does CISO test the PDF guardrails?
A: Open Security & Residency and select Run adversarial PDF red-team test. The backend creates five malicious PDFs and runs the actual intake scanner without model requests. Inspect the results, accepted payload distribution, centre-scoped ABAC card and audit events. Local residency simulation does not establish India-only processing through public provider APIs.
Next: /exec/ciso | Open Security & Residency

## audit | Reconstruct an audit case
Roles: CRO
Category: Risk & audit
Keywords: cro risk audit worm reconstruct download signed json packet pdf retention
Q: How do I download an audit case?
A: Open Model Risk & Audit. Inspect dismissal rate, the 180-second review control, attested-review and QA markers, and the signed archive. Select a Centre 1 case in Case Reconstructor, choose Reconstruct case, inspect signature verification and the event timeline, then download Signed JSON or Audit PDF. Only CRO can reconstruct these packets. For source inspection use QA Case Audit: its workbench is read-only and has no assignment, confirm/dismiss, review clock, attestation or synthetic AI-run controls.
Next: /exec/cro | Open Model Risk & Audit

## experience | Change theme, audio or response style
Roles: ALL
Category: Navigation
Keywords: theme light dark audio voice briefing speed chimes lens concise teacher
Q: How can I customize the experience?
A: The header sun/moon control changes theme and the Sound on/off switch controls optional interface effects; both preferences survive persona switching. In Portal Assistant, Audio brief has pause/resume and speed control. Evidence Copilot in the workbench offers Senior CDCS concise, Junior ISBP teacher, RM early-warning and Executive brief response lenses. These are output styles, not extra login roles or permissions.

## assistant | Use Portal Assistant
Roles: ALL
Category: Getting started
Keywords: assistant chat faq knowledge source help question support
Q: What does Portal Assistant know?
A: Every role has Portal Assistant. Ask a question or choose a role-eligible suggested question; the Suggestions preference is saved per user. Starting chat hides welcome suggestions, and Home clears the visible conversation. Presentation context adds verified lane, pending-findings, server-confirmed review seconds and attestation state, not unrestricted PDF search. The support pipeline retrieves these two reviewed knowledge files under the current role, generates cited guidance and checks it independently. Actions use allowed routes only. General help panels share this pipeline. Evidence Copilot is the separate document-grounded workbench chat. Neither can perform uploads, reviews, assignment, prompt activation, sanctions clearance or email for you.
Next: /assistant | Open Portal Assistant

## checker_workspace | Trade Operations workspace
Roles: CHECKER
Category: Getting started
Keywords: my screens sidebar workspace navigation available access checker cdcs trade operations
Q: Which screens can I use in Trade Operations?
A: Your three sidebar entries are Triage Queue, Case Workbench and Portal Assistant. Case Workbench remembers your active or last-viewed case per user and shows its short LC suffix. A fresh session prefers realistic Pune case LC-DEMO-20261128-04 when present. You can simulate customer intake, assign an unsealed case, run an enabled synthetic AI pre-check, review findings and attest as a qualified checker. You cannot open agents or executive dashboards, or activate/restore prompts.
Next: /queue | Open Triage Queue

## cfo_pulse | Read-only SLA and volume monitoring
Roles: CFO
Category: Navigation
Keywords: my screens sidebar workspace cfo finance queue sla volume pulse assignment read only
Q: Which screens can Finance use, and can I open a case?
A: Your four entries are Commercial & FinOps, SLA & Volume Pulse, Case Pipeline and Portal Assistant. SLA & Volume Pulse shows centre-scoped lane counts, search, ordering, eight-case pagination, simulated business-hour age/deadline and current assignee. It has no Open workbench link, intake simulator or editable assignment selector. CFO cannot open source PDFs, review or attest, use agents/prompts or access another executive dashboard.
Next: /queue | Open SLA & Volume Pulse

## ciso_workspace | Security workspace
Roles: CISO
Category: Getting started
Keywords: my screens sidebar workspace ciso security gateway sandbox trace access available
Q: Which screens can Security use?
A: Your four entries are Security & Residency, Security Envelope, Case Pipeline and Portal Assistant. You can run the security dashboard’s five-PDF adversarial exercise, inspect permitted saved pipeline traces/critique saves and run the 50-PDF-bundle diagnostic evaluation. Security Envelope is read-only. Queue, case workbench, CFO/CRO dashboards and operational review actions are unavailable.
Next: /exec/ciso | Open Security & Residency

## qa_audit | Second-line QA case inspection
Roles: CRO
Category: Document review
Keywords: my screens sidebar workspace cro qa case audit read only risk source findings attest timer assignment
Q: What can CRO do in QA Case Audit?
A: Your five entries are Model Risk & Audit, Prompt Governance, QA Case Audit, Case Pipeline and Portal Assistant. QA Case Audit opens case workbenches under the 2nd-Line Risk & QA Audit View banner. Inspect original PDFs, citations, comparison values, sanctions/routing state, saved extraction provenance and traces; existing sealed notes are readable. There are no editable assignments, Confirm/Dismiss, synthetic AI-run, active-review timer or CDCS Attest controls. CRO is second-line assurance and cannot act as the operational checker.
Next: /queue | Open QA Case Audit

## security_envelope | Read-only prompt security inspection
Roles: CISO
Category: Security
Keywords: security envelope prompts tier 1 2 code locked read only textarea versions lenses
Q: Can CISO change prompts in Security Envelope?
A: No. Security Envelope shows locked Tier 1, active Tier 2, response lenses and version history as read-only cards. There are no editable text areas, tuner feedback, proposal, activation or restore actions. CHECKER reports source-linked AI issues inside Case Workbench; CRO controls prompt revisions and activation. Security oversight does not grant first-line or model-approval powers.
Next: /prompts | Open Security Envelope

## prompt_governance | Govern a prompt revision
Roles: CRO
Category: Risk & audit
Keywords: prompt governance tuner propose feedback candidate diff activate restore mrm versions
Q: How does CRO govern a prompt revision?
A: Open Prompt Governance to inspect Tier 1, edit proposed Tier 2 guidance, enter feedback and save a candidate with a diff and local benchmark. Review provenance and limits before choosing Activate local prompt candidate. Restore selects a saved version. Only CRO activates/restores; CHECKER reports AI issues from findings in Case Workbench, and CISO only inspects. No portal role edits Tier 1.
Next: /prompts | Open Prompt Governance

## assignment | Assign first-line work
Roles: CHECKER
Category: Document review
Keywords: assign assignment checker roster unassigned workload meera arjun leela
Q: How do I assign a case to a checker?
A: In Triage Queue use Simulated assignment for an unsealed case to choose a fictional Centre 1 checker or Unassigned. Only CHECKER can change assignment. It records a simulated allocation with an audit event; it does not change your authenticated identity or transfer the review owner recorded by heartbeats. Attested cases cannot be reassigned.
Next: /queue | Open Triage Queue

## synthetic_ai | Run the synthetic agent pre-check
Roles: CHECKER
Category: Document review
Keywords: synthetic ai run precheck analyze agent live extraction retry independent critic new presentation
Q: How do I run the agentic AI pre-check?
A: On an eligible synthetic case choose Run AI pre-check (synthetic) in Synthetic agent workflow. It loads only the original server-owned bundle and trusted LC fixture, creates a new presentation, and preserves the original case/review. Cited field extraction allows at most one correction; exact rules, independent sanctions screening, semantic comparison, an independent semantic critic and exact-source verification precede routing. Saved model badges and traces distinguish a completed live run from diagnostic or incomplete analysis. The scoped feature flag must be enabled; unsupported or incomplete analysis requires manual verification. CRO cannot run this action.
Next: /queue | Select a synthetic case

## rm_alert | Draft an early RM discrepancy alert
Roles: CHECKER
Category: Document review
Keywords: rm relationship manager early warning alert day 1 cure notice draft confirmed discrepancy email copy
Q: How can I draft an early RM discrepancy alert?
A: After at least one finding is CONFIRMED, choose Draft Early RM Discrepancy Alert in Case Workbench. The modal prepares a Day-1 cure notice to the Relationship Manager containing only confirmed finding titles, LC clauses, exact document/page/line quotes and LC expiry. Inspect it and use Copy RM Alert Draft. Checker-Approved Copy Only • Zero Automated Exporter Email means no email or exporter message is sent. It is not a final refusal or payment decision.
Next: /queue | Select the reviewed case

## realistic_pdfs | Find the realistic source documents
Roles: CHECKER,CRO
Category: Document review
Keywords: realistic attractive colored headings bland plain invoice pdf bundles preloaded old original git local live
Q: Where are the realistic PDFs in the preloaded cases?
A: The 25 LC-DEMO-20261128-01 through -25 scenario cases use the PDFs from synthetic_lc_bundles. Untouched older primary examples such as LC-2026-8842 are also connected to the matching realistic bundle; already reviewed or attested cases keep their archived evidence. Open the workbench and select Commercial Invoice, which opens first by default. The viewer renders the stored PDF unchanged, including colored headings. Different styling usually means a different source document or older deployment, not a restyling option. Follow document names and citations and check the same case/file when comparing local and live.
Next: /queue | Find a realistic bundle

## support_limits | Distinguish portal help from evidence chat
Roles: ALL
Category: Getting started
Keywords: portal assistant evidence copilot difference support bot rag pdf corpus historical precedent
Q: Does Portal Assistant read all case PDFs?
A: Portal Assistant provides role-aware guidance from two curated knowledge files plus selected-case workflow state. It is not semantic search over every PDF or a historical UCP precedent RAG service. Evidence Copilot inside a permitted workbench uses that presentation’s indexed PDFs and trusted LC terms. A selected presentation or response lens does not widen your role permissions.
Next: /assistant | Open Portal Assistant


## executive_pipeline | Run a synthetic case pipeline
Roles: CFO,CISO,CRO
Category: Navigation
Keywords: case pipeline run synthetic dropdown selector orchestrator agents critic live execution costs compliance security
Q: How do I run the synthetic case pipeline?
A: Open Case Pipeline in your sidebar. Select one server-owned synthetic bundle from the compact case dropdown, then press Run. This starts actual PDF intake, cited AI extraction, independent local sanctions and exact rules, semantic comparison, independent AI review when eligible candidates exist, mandatory source critique, triage and signed archiving. Animations follow backend events, not a prerecorded timeline. Blue arrows show processing, teal completed handoffs, amber retries, rose blocked paths, and dashed arrows waiting or skipped work. Violet panels mark the independent and exact-source critique gates. Optional stage chimes follow the topbar Interface sounds setting; loading a saved run is silent. A blocked stage is not successful, and a critic with no eligible candidates is skipped explicitly. The gateway must be enabled; no fake model execution substitutes for disabled access. Each execution is isolated from original customer cases, stays out of the analyst queue and never performs human attestation. CFO sees running AI spend and per-agent costs below the right-side stage description as each provider call finishes. Retry costs accumulate, unknown usage is explicit, and the fixed allocation is separate. Live usage is pending archive until the final committed ledger arrives. CFO also sees a final case cost summary with recorded AI spend, the fixed INR 12 gateway/archive allocation and the INR 85 cap. Unknown usage produces a known subtotal rather than a final claim. Stages without provider calls say No model call. CFO also sees recorded provider costs and token categories; CISO and CRO see stage controls, while source-finding quotes are returned only to CRO. Returning to the tab restores the latest execution for that persona. A run may incur real provider charges.
Next: /pipeline | Open Case Pipeline
