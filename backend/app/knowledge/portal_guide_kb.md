# Portal Navigation & Role-Based Workflows
Version: 1.0.0. Scope: current local Coastal Pulse UI. These records are the authoritative portal guidance; Next fields are application routes, not automation tools.

## welcome | Find your next step
Roles: ALL
Category: Getting started
Keywords: start welcome overview navigate where next portal
Q: Where should I start in Coastal Pulse?
A: Use the sidebar to open your workspace. Trade Operations starts in Triage Queue. CFO, CISO and CRO use their corresponding executive dashboard. Portal Assistant explains the portal and business process; it does not make legal decisions or execute banking actions.
Next: /queue | Open Triage Queue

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
A: Select Switch persona at the bottom of the desktop sidebar, or select your avatar in the header on mobile. Choose Trade Operations, Finance, Security or Risk & Assurance, then Enter local workbench. This is a local persona simulator; enterprise SSO is not connected. Each account is scoped to its permitted centre.

## permissions | Understand role permissions
Roles: ALL
Category: Getting started
Keywords: permission forbidden access denied roles who can checker cfo ciso cro
Q: Which actions can each role perform?
A: Workspaces are role-separated: CHECKER has queue, Case Workbench, Prompt Feedback and Portal Assistant; CFO has Commercial & FinOps, read-only SLA & Volume Pulse and Portal Assistant; CISO has Security & Residency, Gateway & Sandbox Trace, read-only Security Envelope and Portal Assistant; CRO has Model Risk & Audit, Orchestrator & 50-PDF Eval, Prompt Governance, QA Case Audit and Portal Assistant. Only CHECKER and CRO can inspect case PDFs; CRO is a read-only second-line auditor. Only a qualified Trade Operations checker can upload, confirm or dismiss findings and attest. Checkers and CRO can propose prompt revisions; only CRO can activate or restore them. CFO owns financial APIs, CISO owns security tests, and CRO owns audit reconstruction. Use the topbar Switch Demo Persona menu to enter another workspace. Unauthorized routes redirect to your own landing page.

## queue | Search and prioritize presentations
Roles: ALL
Category: Navigation
Keywords: queue search sort filter lane expiring worklist triage
Q: How do I find a presentation?
A: Open Triage Queue, search by exporter or LC identifier, choose a lane filter, and select Expiring first or Newest first. Open workbench on a presentation to inspect documents and citations. Queue counts come from your centre's database records. A one-day turnaround is a pilot target, not a measured result.
Next: /queue | Open Triage Queue

## upload | Upload a digital bundle
Roles: CHECKER
Category: Document review
Keywords: upload drag drop pdf bundle intake add documents
Q: How do I upload an LC PDF bundle?
A: Triage Queue already contains synthetic customer submissions with extraction, findings and triage results ready for analyst review. Open a case with Open workbench. Customers submit documents through the trade portal; Demo Portal Intake Simulator is a demo control for creating a new incoming case. In that simulator choose the source LC whose trusted terms should be used, then drop or browse the PDF files, or choose a scenario in Synthetic demo library. Select Run assistive pre-check and follow the live pipeline trace. Open the resulting presentation when processing completes. Each simulated submission creates a separate presentation. The combined bundle cap is 20 MB; the pilot lane needs the seven standard text-layer documents in one currency.
Next: /queue | Upload from Triage Queue

## evidence | Inspect a cited source
Roles: ALL
Category: Document review
Keywords: pdf compare citation quote highlight source page line documents tabs
Q: How do I verify a finding against the PDF?
A: Open the presentation workbench. Select an observation or View source to jump to its document and page. Compare the LC clause against the verbatim evidence, inspect the highlighted PDF text, and expand Indexed source text for exact page and line references. Document tabs and page controls let you inspect the rest of the bundle. A matching quote proves where the text occurs; human examination determines its significance.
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
A: At least 180 seconds of active source review is required. Keep the workbench visible and focused while examining evidence; foreground activity heartbeats receive bounded server-side time credit. An idle or hidden tab earns no credit. Review all pending flags and select the CDCS legal attestation checkbox. Sanctions, security, manual and pending lanes require separate authorized review and cannot use this completion flow.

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
Roles: ALL
Category: Troubleshooting
Keywords: sanctions locked vessel hit financial crime clear hold match
Q: What should I do with a potential sanctions match?
A: Inspect the Financial Crime hold card and screening reference in the workbench. Fast-Track remains locked. Refer the potential match to the bank's authorized Financial Crime analyst through its existing process. This portal has no sanctions clearance action; changing persona or dismissing discrepancy findings does not release a sanctions hold.
Next: /queue | Inspect held presentations

## manual | Handle a manual or security route
Roles: ALL
Category: Troubleshooting
Keywords: manual standard blocked security scanned tiff evidence gaps unknown incomplete
Q: Why was a bundle sent to manual review or security quarantine?
A: Inspect the workbench routing badge, supervised trace and Evidence gaps. Scans, unknown or duplicate document types, incomplete evidence, more than seven documents and currency conflicts require manual examination. Injection or hidden-text detections are security blocks. Follow the authorized manual or security process; do not try to bypass the hold with attestation.
Next: /queue | Inspect the presentation route

## processing | Follow an in-progress pre-check
Roles: ALL
Category: Troubleshooting
Keywords: pending processing waiting precheck running progress unfinished pipeline
Q: What should I do while a pre-check is still running?
A: PRECHECK_PENDING means the supervised pipeline has not completed. Wait for the upload's live trace to finish, or inspect Agent Orchestrator for recorded execution steps. Refresh Triage Queue to inspect the resulting route. Do not attempt attestation before processing completes. If processing remains unavailable, ask the local operator to inspect backend health and runtime logs; the assistant cannot restart or override the pipeline.
Next: /agents | Inspect Agent Orchestrator

## agents | Inspect the supervised pipeline
Roles: CISO,CRO
Category: Navigation
Keywords: agents orchestrator topology trace critique saves quality pipeline
Q: Where can I inspect agent activity and critique saves?
A: Open Agent Orchestrator. Inspect the supervised processing stages, select a presentation's execution trace, and select Inspect critique saves for intercepted noise or unsupported evidence. The synthetic scorecard is a local regression result; live-model precision, recall and shadow agreement remain unmeasured. The outage toggle affects the next copilot action, not an already completed trace.
Next: /agents | Open Agent Orchestrator

## prompts | Propose a prompt revision
Roles: CHECKER,CRO
Category: Navigation
Keywords: prompt studio tune revision feedback candidate benchmark tier diff
Q: How do I improve the response guidance?
A: Open Prompt Studio. Inspect code-locked Tier 1, edit Tier 2 guidance and enter checker feedback in Prompt Tuner. Select Propose revision & benchmark. Compare the proposed content and diff before considering activation. The tuner uses centre-scoped dismissed-finding feedback. Synthetic checks do not establish candidate live-model quality.
Next: /prompts | Open Prompt Studio

## rollback | Activate or restore a prompt version
Roles: CRO
Category: Risk & audit
Keywords: activate rollback restore version prompt history
Q: How can CRO activate or roll back a prompt version?
A: In Prompt Studio inspect the candidate diff and scorecard, then use Activate local prompt candidate. Version history offers Restore on saved versions. Only CRO can change the active version. Tier 1 remains code-locked and revisions remain available for rollback. Local activation does not establish independent live-model validation.
Next: /prompts | Review prompt versions

## finance | Explore ROI and actual AI costs
Roles: CFO
Category: Finance
Keywords: cfo finance roi payback cost spending ledger tokens base half sensitivity
Q: Where do I check financial value and AI spend?
A: Open Commercial & FinOps. Switch Base 18 min and Half-right 9 min to inspect the payback curve and exact scenario arithmetic. Inspect live unit economics and the per-action ledger for provider, model, tokens, USD, INR and latency. Retention and refusal-exposure cards are separate proxies. Unknown usage requires billing reconciliation; it is not a free call.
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
A: Open Model Risk & Audit, select a presentation in Case Reconstructor and select Reconstruct case. Inspect signature verification and the event timeline. Select Signed JSON or Audit PDF to download the packet. Centre scope and CRO authorization are enforced by the API. Keep the signing secret secure for archive verification.
Next: /exec/cro | Open Model Risk & Audit

## experience | Change theme, audio or response style
Roles: ALL
Category: Navigation
Keywords: theme light dark audio voice briefing speed chimes lens concise teacher
Q: How can I customize the experience?
A: Use the header sun/moon toggle for light or dark mode. The global Sound on/off switch controls subtle interface effects for clicks, navigation, switches, completed actions and errors; its preference is saved locally. In Portal Assistant, the Audio brief player sits before Presentation context in the chat header and offers spoken playback with pause/resume and speed control. Briefing playback is an explicit separate action. Workbench copilots offer Senior CDCS concise, Junior ISBP teacher, RM early-warning draft and Executive brief lenses. A response style never changes permissions or legal authority.

## assistant | Use Portal Assistant
Roles: ALL
Category: Getting started
Keywords: assistant chat faq knowledge source help question support
Q: What does Portal Assistant know?
A: On the welcome screen, ask a question or use the Topic dropdown and choose an FAQ card. The Suggestions switch remembers your preference locally. Starting a chat hides these welcome controls. Use the Home button beside Send to return to the welcome screen; this clears the visible conversation. Select a presentation in the chat header for workflow-specific next steps. The RAG assistant interprets your question, retrieves the two knowledge files and adapts its prompt before generating a source-cited answer. The footer shows the actual provider/model, or Local knowledge when no LLM generated the final text. Unsupported questions receive a knowledge-gap response. The assistant cannot perform uploads, reviews, clearances or legal decisions for you.
Next: /assistant | Open Portal Assistant
