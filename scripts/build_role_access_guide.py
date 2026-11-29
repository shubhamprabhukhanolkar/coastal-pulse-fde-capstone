"""Build a code-verified screen/access guide with explicitly conceptual agent ownership."""
from pathlib import Path
from html import escape
import json
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import BaseDocTemplate, PageTemplate, Frame, Paragraph, Spacer, Table, TableStyle, PageBreak, Flowable
from reportlab.platypus.tableofcontents import TableOfContents
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'docs/Coastal_Pulse_Screen_Access_and_Agent_Ownership.pdf'
ASSETS = ROOT / '.runtime/role-access-guide'
PW, PH = A4
W = PW - 96
NAVY, TEAL, INK, MUTED, PALE, LINE = [colors.HexColor(c) for c in ['#12223D', '#007F86', '#25354C', '#617287', '#EDF5F8', '#D9E3EB']]
for key, filename in [('Guide','arial.ttf'), ('Guide-Bold','arialbd.ttf'), ('Guide-Italic','ariali.ttf')]:
    pdfmetrics.registerFont(TTFont(key, 'C:/Windows/Fonts/' + filename))
pdfmetrics.registerFontFamily('Guide',normal='Guide',bold='Guide-Bold',italic='Guide-Italic',boldItalic='Guide-Bold')
S = {
    'body': ParagraphStyle('Body',fontName='Guide',fontSize=9.3,leading=13.6,textColor=INK,spaceAfter=8),
    'small': ParagraphStyle('Small',fontName='Guide',fontSize=8,leading=11.3,textColor=MUTED,spaceAfter=8),
    'h1': ParagraphStyle('Section',fontName='Guide-Bold',fontSize=23,leading=28,textColor=NAVY,spaceAfter=13),
    'h2': ParagraphStyle('Sub',fontName='Guide-Bold',fontSize=12,leading=16,textColor=TEAL,spaceBefore=10,spaceAfter=7),
    'cover': ParagraphStyle('Cover',fontName='Guide-Bold',fontSize=34,leading=40,textColor=NAVY,spaceAfter=19),
    'lead': ParagraphStyle('Lead',fontName='Guide',fontSize=13,leading=19,textColor=INK,spaceAfter=16),
    'cell': ParagraphStyle('Cell',fontName='Guide',fontSize=8.2,leading=11.5,textColor=INK),
    'head': ParagraphStyle('Head',fontName='Guide-Bold',fontSize=8.2,leading=11.5,textColor=colors.white),
}
def p(t, style='body'): return Paragraph(t, S[style])
def h(t): return p(t,'h2')
def b(t): return p('• ' + t)
def table(headers, rows, widths, padding=8):
    data = [[p(escape(str(t)), 'head') for t in headers]] + [[p(escape(str(t)), 'cell') for t in row] for row in rows]
    t = Table(data,colWidths=[W*v for v in widths],repeatRows=1,hAlign='LEFT')
    t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),NAVY),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,PALE]),
        ('VALIGN',(0,0),(-1,-1),'TOP'),('LEFTPADDING',(0,0),(-1,-1),8),('RIGHTPADDING',(0,0),(-1,-1),8),
        ('TOPPADDING',(0,0),(-1,-1),padding),('BOTTOMPADDING',(0,0),(-1,-1),padding),('LINEBELOW',(0,0),(-1,-1),.4,LINE)]))
    return t
def note(title, text):
    t = Table([[p('<b>'+title+'</b><br/>'+text)]],colWidths=[W])
    t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,-1),PALE),('BOX',(0,0),(-1,-1),.5,LINE),
        ('LEFTPADDING',(0,0),(-1,-1),12),('RIGHTPADDING',(0,0),(-1,-1),12),('TOPPADDING',(0,0),(-1,-1),10),('BOTTOMPADDING',(0,0),(-1,-1),3)]))
    return t
class Screenshot(Flowable):
    def __init__(self,name,height):
        super().__init__(); self.name=str(ASSETS/name); self.width=W; self.height=height
    def draw(self):
        with Image.open(self.name) as im: iw,ih=im.size
        scaled=ih*W/iw
        self.canv.saveState(); path=self.canv.beginPath(); path.rect(0,0,W,self.height); self.canv.clipPath(path,stroke=0)
        self.canv.drawImage(self.name,0,self.height-scaled,W,scaled); self.canv.restoreState()
        self.canv.setStrokeColor(LINE); self.canv.rect(0,0,W,self.height)
class Guide(BaseDocTemplate):
    def afterFlowable(self,f):
        if isinstance(f,Paragraph) and f.style.name=='Section':
            title=f.getPlainText(); key='section-'+title.split('.')[0]
            self.canv.bookmarkPage(key); self.canv.addOutlineEntry(title,key,level=0); self.notify('TOCEntry',(0,title,self.page,key))
def furniture(c,d):
    c.saveState();c.setFillColor(TEAL);c.rect(0,PH-7,PW,7,fill=1,stroke=0)
    if d.page>1:
        c.setFillColor(NAVY);c.setFont('Guide-Bold',8);c.drawString(48,PH-33,'COASTAL PULSE  /  ROLES, SCREENS & AGENT OWNERSHIP')
        c.setFillColor(MUTED);c.setFont('Guide',7);c.drawRightString(PW-48,PH-45,'Code-verified local prototype · 29 November 2026')
    c.setStrokeColor(LINE);c.line(48,42,PW-48,42);c.setFillColor(MUTED);c.setFont('Guide',7)
    c.drawString(48,29,'Visibility ≠ permission · Ownership = accountability · Human final authority')
    c.drawRightString(PW-48,29,str(d.page));c.restoreState()
story=[]
def page(title,subtitle,items): story.extend([PageBreak(),p(title,'h1'),p(subtitle,'small'),*items])

story += [Spacer(1,60),p('COASTAL COMMERCE BANK / LEAD FDE CAPSTONE','small'),
    p('Who sees what.<br/>Who can do what.<br/>Who owns the agents.','cover'),
    p('A screen-by-screen guide to the four logins, CXO dashboards, operational permissions and accountable agent ownership.','lead'),
    Spacer(1,12),note('The key answer','CDCS and all CXO logins share the sidebar, including Agent Orchestrator and all three CXO dashboard links. Each CXO dashboard’s actual contents are available only to its corresponding executive role. A visible link does not grant access.'),
    Spacer(1,20),h('Prepared for project teammates'),
    p('This document describes the existing local implementation. It also explains who should own each agent in principle: business accountability, model governance, security oversight, cost oversight and technical maintenance are different responsibilities.'),
    p('<b>First slice:</b> Assistive Top-5 Discrepancy Pre-Check &amp; Clean-Presentation Fast-Track Triage Workbench. One pilot centre, synthetic digital PDFs and qualified human examination.'),
    p('<b>Prepared:</b> 29 November 2026<br/><b>Portal:</b> <link href="http://localhost:5173" color="#007F86">http://localhost:5173</link><br/><b>Companion:</b> Coastal_Pulse_Portal_Teammate_Guide.pdf','body'),
    p('Evidence: current frontend/backend source, read-only local API checks and browser verification for all four personas. No agent analysis, prompt change, model call or cloud deployment was performed to prepare this document.','small')]

story += [PageBreak(),h('Contents'),p('Clickable sections and PDF bookmarks. Read the screen and action matrices together: they answer different access questions.')]
toc=TableOfContents();toc.levelStyles=[ParagraphStyle('TOC',fontName='Guide',fontSize=9.8,leading=16,textColor=NAVY,spaceBefore=6)]
story.append(toc)
story += [Spacer(1,17),note('How to use this guide','For an access overview, use sections 2–4. For a specific login, use sections 5 and 9–11. For who owns an agent in principle, use sections 12–13. Section 14 explains controls that remain visible even when the server rejects the action.')]

page('1. Logins and the meaning of ownership','FOUR DEMO PERSONAS / ALL IN CENTRE 1',[
    table(['Login choice','Seeded identity and role','Landing screen / principal responsibility'],[
        ['Trade Operations','Meera Krishnan · CHECKER · CDCS certified','/queue — document examination and qualified attestation.'],
        ['Finance','Arjun Shah · CFO','/exec/cfo — financial scenarios and provider-cost oversight.'],
        ['Security','Ananya Rao · CISO','/exec/ciso — intake controls, security demonstration and access boundaries.'],
        ['Risk & Assurance','Vikram Desai · CRO','/exec/cro — model/prompt governance, review assurance and audit reconstruction.'],
    ],[.21,.35,.44]),
    p('These are seeded demonstration identities, not enterprise accounts. Login uses a local persona selector with a signed session token; no enterprise SSO is connected. “CDCSS” in discussion refers here to the Senior CDCS Checker / Trade Operations login.','small'),
    h('Ownership means responsibility, not an extra login'),
    table(['Responsibility','Who should hold it in principle'],[
        ['Business / process owner','Head of Trade Finance / Trade Operations. The supplied brief identifies Rohan Mehta as the business sponsor. Owns the pre-check outcome, scope and operating procedure.'],
        ['Model and prompt governance owner','CRO / Model Risk. Owns governance of model use, evidence standards, prompt approval and independent validation expectations.'],
        ['Security control owner','CISO / Information Security. Owns security policy, untrusted-document controls, access and residency requirements.'],
        ['Cost oversight owner','CFO / Finance. Owns economic assumptions and oversight of model spend; does not own the trade examination decision.'],
        ['Technical maintainer','Project / platform engineering team. Maintains code, provider configuration, deployment and reliability. This is a responsibility, not a portal administrator persona.'],
    ],[.31,.69]),
    p('The ownership model in sections 12–13 is a principled responsibility mapping for the capstone. The implementation enforces role permissions; it does not store an individual accountable owner for every agent.','small'),
])

page('2. Screen visibility and access matrix','ALL SIDEBAR LINKS ARE SHARED / DASHBOARD CONTENT IS ROLE-RESTRICTED',[
    p('<b>VIEW:</b> screen content is accessible. <b>LIMITED:</b> content is accessible, but privileged actions are restricted. <b>RESTRICTED:</b> link is visible; opening it shows an authorization message, not the dashboard data.'),
    table(['Screen / route','CDCS / Checker','CFO','CISO','CRO'],[
        ['Triage Queue /queue','VIEW + review entry','VIEW','VIEW','VIEW + assign'],
        ['LC Copilot / Workbench /workbench/:lcId','VIEW + review actions','VIEW only¹','VIEW only¹','VIEW only¹'],
        ['Agent Orchestrator /agents','VIEW + diagnostic evaluation','VIEW + diagnostic evaluation','VIEW + diagnostic evaluation','VIEW + diagnostic evaluation'],
        ['Prompt Studio /prompts','LIMITED: propose','VIEW','VIEW','VIEW + propose + activate'],
        ['AI Portal Assistant /assistant','VIEW + ask','VIEW + ask','VIEW + ask','VIEW + ask'],
        ['Commercial & FinOps /exec/cfo','RESTRICTED','VIEW','RESTRICTED','RESTRICTED'],
        ['Security & Residency /exec/ciso','RESTRICTED','RESTRICTED','VIEW','RESTRICTED'],
        ['Model Risk & Audit /exec/cro','RESTRICTED','RESTRICTED','RESTRICTED','VIEW'],
    ],[.36,.16,.16,.16,.16],padding=9),
    p('¹ “View only” means no finding review, review-time credit or attestation. These users can still inspect evidence, open source PDFs and use available assistant interactions. Some privileged controls remain visually present; see section 14.','small'),
    h('What “visible from CDCS” actually means'),
    p('The CDCS sidebar shows all three CXO entries under Executive Oversight. It also shows Agent Orchestrator under Workspace. The executive links remain clickable and display a lock icon for a different role. CDCS can use Agent Orchestrator directly, but must switch persona to view CFO, CISO or CRO dashboard contents.'),
    note('CXOs do not inherit one another’s dashboards','CRO is not a superuser. CFO cannot open the CRO or CISO dashboard, and CISO cannot open CFO or CRO. Each executive can still inspect the shared operational workspace for the current centre.'),
])

page('3. Operational action permissions','WHAT EACH LOGIN CAN ACTUALLY DO / BACKEND AUTHORIZATION',[
    table(['Action','CDCS','CFO','CISO','CRO'],[
        ['Read queue, case details and original source PDFs in own centre','YES','YES','YES','YES'],
        ['Search, sort, filter lanes and move between queue pages','YES','YES','YES','YES'],
        ['View simulated checker roster; assign / unassign a case','YES','NO','NO','YES'],
        ['Open synthetic bundle catalogue; import or simulate a submission','YES','NO','NO','NO'],
        ['Upload a customer-document simulation','YES','NO','NO','NO'],
        ['Run AI pre-check (synthetic)','YES²','NO','NO','NO'],
        ['Confirm or dismiss a finding','YES³','NO','NO','NO'],
        ['Earn active-review time through heartbeat','YES','NO','NO','NO'],
        ['Attest review and generate sealed review notes','YES³','NO','NO','NO'],
        ['View saved traces, critics and source-linked extracted fields','YES','YES','YES','YES'],
        ['Ask available case / workflow assistants','YES','YES','YES','YES'],
        ['Make a bank payment, write to SWIFT or clear sanctions','NO','NO','NO','NO'],
    ],[.44,.14,.14,.14,.14],padding=8),
    p('² Requires SYNTHETIC_PRECHECK_LIVE and a server-owned synthetic scenario. A run creates a new presentation; it does not overwrite the existing review.\n³ Finding review requires CDCS certification. Attestation also requires the matching review owner, at least 180 active seconds, no unresolved findings and an eligible lane.','small'),
    h('Case assignment is a simulation, not identity transfer'),
    p('CHECKER and CRO can allocate an unsealed case to a fictional Centre 1 checker. This changes the displayed workload assignment. It does not let a CFO/CISO/CRO attest, does not change the signed-in user, and does not replace the actual review owner recorded by heartbeat.'),
    p('Attested reviews are sealed. A dismissed finding needs a substantive reason of at least ten characters. Sanctions, security, manual and pending lanes cannot receive ordinary fast-track attestation.','small'),
])

page('4. Agent and governance action permissions','SHARED INSPECTION / CONTROLLED CHANGES',[
    table(['Action','CDCS','CFO','CISO','CRO'],[
        ['Inspect Agent Orchestrator topology and saved traces','YES','YES','YES','YES'],
        ['Inspect critic interceptions and local scorecard','YES','YES','YES','YES'],
        ['Run rendered 50-PDF-bundle diagnostic evaluation','YES','YES','YES','YES'],
        ['Read Tier-1 envelope, Tier-2 guidance, lenses and version history','YES','YES','YES','YES'],
        ['Save a proposed Tier-2 revision through Prompt Tuner','YES','NO','NO','YES'],
        ['Activate a candidate / restore a saved prompt version','NO','NO','NO','YES'],
        ['Edit the code-locked Tier-1 policy from the portal','NO','NO','NO','NO'],
        ['View financial ledger and ROI dashboard','NO','YES','NO','NO'],
        ['View security dashboard and run adversarial PDF exercise','NO','NO','YES','NO'],
        ['View risk dashboard; reconstruct/download signed audit JSON or PDF','NO','NO','NO','YES'],
        ['Change provider keys, model settings or environment flags through UI','NO','NO','NO','NO'],
        ['Disable mandatory critic / sanctions locks or deploy the system','NO','NO','NO','NO'],
    ],[.44,.14,.14,.14,.14],padding=8),
    note('Orchestrator visibility is not agent administration','Every role can observe orchestration and invoke the local diagnostic PDF evaluation. The screen has no permission to rewrite agent code, bypass a critic, change policy or grant users additional access. Engineering maintains these controls outside the portal.'),
    p('Provider-outage toggles select fallback behavior for the associated test/chat request. They do not change global provider configuration or grant an otherwise unauthorized action. The diagnostic scorecard is not proof of candidate-prompt quality on a live model.','small'),
])

page('5. The CDCS / Trade Operations login','PRIMARY OPERATIONAL USER / QUALIFIED HUMAN EXAMINATION',[
    table(['Screen / area','What this login sees','What it can do'],[
        ['Triage Queue','Previously submitted cases; lane counts; exporter/LC search; document/finding counts; simulated deadlines and assignment.','Filter, sort, paginate, assign fictional checkers and open a case. Use the small customer-submission simulator.'],
        ['LC Copilot / Workbench','Trusted LC terms, evidence comparison, all extracted fields, source PDFs, findings, sanctions status, trace and review progress.','Follow citations and counterparts; confirm/dismiss findings; complete active review; attest and copy sealed notes if eligible.'],
        ['Synthetic agent workflow','A new-run control on eligible synthetic cases, with model trace, outcome and link to the new case.','Launch the explicit AI pre-check when enabled. Original evidence and review are preserved.'],
        ['Agent Orchestrator','Topology, saved traces, withheld outputs and local evaluation controls.','Inspect stages and critic decisions; run the diagnostic PDF evaluation.'],
        ['Prompt Studio','Security envelope, Tier-2 guidance, lenses, versions and local scorecard.','Suggest a revision / save a candidate. Cannot activate or restore a version.'],
        ['AI Portal Assistant / Q Copilot','Workflow guidance, role-aware questions, citations and verified selected-case workflow state.','Ask for guidance. Advice cannot complete the human review or override a lane.'],
        ['Executive Oversight links','Commercial & FinOps, Security & Residency, Model Risk & Audit, with different-role locks.','Open the restriction screen. Switch to the relevant CXO persona to see the dashboard.'],
    ],[.23,.40,.37]),
    h('Where human authority sits'),
    p('The checker owns the document examination and attestation in the prototype. The assistant proposes observations; the checker checks the original sources. Any official Comply/Discrepant outcome and bank-platform action remain outside this portal.'),
    p('The sidebar’s LC Copilot shortcut opens seeded case LC-2026-8842. To examine a different case, use Open workbench from the queue. This is a case workbench, not a separate agent-management login.','small'),
])

page('6. Shared screens: queue and workbench','ACCESSIBLE TO ALL FOUR ROLES / OPERATIONAL WRITES REMAIN RESTRICTED',[
    h('Triage Queue — /queue'),
    table(['Visible element','Purpose / behavior'],[
        ['Three summary cards','Fast-Track Ready, Cited Pre-Check and Sanctions Hold. Clicking filters the worklist; it does not approve or clear a case.'],
        ['Worklist and lane tabs','Submitted synthetic cases, amount, exporter, lane, document/finding counts and review state. Search/sort and eight-case pagination are shared.'],
        ['Assignment and SLA','Business-hour age and deadline are simulated. Assignment selector is populated only for CHECKER and CRO, because the roster API rejects CFO/CISO.'],
        ['Submission simulator and Q Copilot','The small simulator is a customer-side submission stand-in. Q Copilot provides workflow guidance; only CHECKER can submit bundles.'],
    ],[.29,.71]),
    h('Workbench — /workbench/:lcId'),
    table(['Visible element','What every permitted viewer can inspect'],[
        ['Evidence comparison','11 displayed checks against trusted LC values, match/difference/missing/uncertain state, exact quotes and field provenance.'],
        ['Source comparator','Original PDF, selected document/page, quoted-line highlight and related counterpart evidence. Available to all four roles in the same centre.'],
        ['Findings and sanctions','Cited potential discrepancies and their human response status; potential sanctions matches remain locked. Only CHECKER can review findings.'],
        ['Trace and AI provenance','Saved stages, extraction attempts, gateway/model mode, accepted/withheld observations and routing result. AI controls may be visible to other roles but cannot execute successfully.'],
        ['Review controls and notes','Only a qualified CHECKER earns active-review credit and attests. Existing sealed notes may be displayed to viewers; that is different from creating an attestation.'],
    ],[.29,.71]),
    note('One centre, not unrestricted bank-wide browsing','All four visible login personas belong to Centre 1. The API checks the signed daily entitlement manifest and presentation centre. A known case ID or direct PDF URL does not bypass centre scope.'),
])

page('7. Shared screen: Agent Orchestrator','/agents / AVAILABLE FROM CDCS AND ALL CXO LOGINS',[
    p('Use Workspace → Agent Orchestrator from any login. The page is shared for transparency. It is an observation and local evaluation workspace, not a privileged agent-owner console.'),
    table(['Panel','What it shows','Available interactions'],[
        ['Supervised topology','Orchestrator Supervisor and intake, cited-field, deterministic rules, sanctions, semantic extraction, semantic critic, mandatory critic and router stages.','Inspect the architecture. Diagram labels are not proof that a particular case used a live model.'],
        ['Quality control room','Local precision/recall/grounding indicators and declared quality targets.','Read the scorecard. Keep synthetic test results separate from measured live-model quality.'],
        ['Rendered PDF golden set','Explicit evaluation of the separate 50-bundle / 350-PDF golden fixtures.','All four roles can run the diagnostic evaluation. It uses actual PDFs and local checks; no live model request.'],
        ['Critique saves / interceptions','Unsupported or blocked candidate observations retained for inspection.','Expand the saves list to understand why evidence was withheld.'],
        ['Presentation execution trace','A presentation selector and its stored sequence, stage results, attempts and routing information.','Select a case and inspect its actual trace. Scope is the signed-in centre.'],
        ['Gateway resilience and Copilot','Fallback toggle and selected-case embedded assistant.','Choose fallback for the associated assistant request and ask a question. This cannot override processing or governance permissions.'],
    ],[.23,.40,.37]),
    h('What this screen does not grant'),
    p('There is no UI to delete/reconfigure an agent, edit its system code, disable mandatory critics, bypass the budget, clear sanctions, choose new secrets or deploy. Those are engineering/configuration responsibilities outside this page.'),
    note('Business accountability for orchestration','Trade Operations / Head of Trade Finance should own the workflow outcome and exception-handling process. Engineering maintains the supervisor implementation. CRO governs model risk; CISO governs the security envelope; CFO oversees spend. Shared screen access does not transfer those responsibilities.'),
])

page('8. Shared screens: prompts and assistants','/prompts AND /assistant / GOVERNANCE AND HELP ARE SEPARATE',[
    h('Prompt Studio — /prompts'),
    table(['Area','Visibility','Who can change persisted state'],[
        ['Tier-1 security envelope','All roles can inspect the code-locked instructions and prohibited actions.','No portal role can edit Tier-1. Engineering changes require project governance outside this UI.'],
        ['Tier-2 response guidance and lenses','All roles can read active guidance and Senior CDCS / Junior / RM / Executive response lenses.','CHECKER and CRO can save a proposed revision through the tuner. Merely typing in the editor does not save a version.'],
        ['Candidate diff and version history','All roles can inspect saved versions and their active/candidate status.','CRO alone can activate a candidate or restore a saved version. It changes local prompt selection, not a bank rollout.'],
        ['Local scorecard','All roles see fixed structured-check results.','Local checks do not evaluate a candidate prompt’s live-model accuracy. No autonomous promotion follows from a score.'],
    ],[.28,.37,.35]),
    h('AI Portal Assistant — /assistant'),
    p('All four roles can use the full assistant screen. It provides role-aware suggested questions, conversation, cited guidance, next-step navigation, selected-case workflow context and optional browser-supported voice features. CHECKER guidance focuses on examination; CFO on finance; CISO on controls; CRO on assurance.'),
    p('The shared assistant retrieves from two curated knowledge files, with role-eligible records and verified case state. When enabled it can use the configured live model and grounding critic; otherwise it supplies local guidance. It is not a search engine across all customer PDFs or a historical UCP precedent service.'),
    h('Q Copilot and embedded LC Copilot'),
    p('Q Copilot is the queue’s floating help panel; it can be opened, dragged, resized and docked. The dedicated assistant and Q Copilot share workflow-guidance retrieval. Workbench/Orchestrator embedded Copilot can use selected-case evidence. None of these conversations can approve a case, activate prompts or access a forbidden executive dashboard.'),
    p('/help redirects to /assistant. Logging out or switching persona changes the authenticated role; selecting an answer style or presentation does not. Browser voice availability depends on the browser and is not an authorization mechanism.','small'),
])

page('9. CFO login: Commercial & FinOps','FINANCE / ARJUN SHAH / /exec/cfo',[
    Screenshot('cfo-home.png',205),Spacer(1,7),p('Actual CFO localhost screen, top excerpt. Lower panels are described below.','small'),
    table(['Panel','Details available to CFO'],[
        ['Base / half-right scenarios','Toggle 18 versus 9 minutes assumed saving. Uses 1,444 portal LCs/month, ₹1,200/hour, ₹24 lakh build and ₹1.20 lakh/month run scenario.'],
        ['Value KPIs and cumulative curve','Monthly net value, build payback, Year-1 net ROI, hours redirected/year and cumulative net value after the build investment. Scenario projections, not measured bank outcomes.'],
        ['Unit economics','Known provider spend, blended AI cost per case, ₹12 side-cost allocation, AI + side cost and target cap ≤₹85. Fixed ROI run cost and measured variable spend are separate views.'],
        ['Retention and risk proxies','Exporter-days and ₹6.4 crore refusal exposure are shown separately and excluded from net ROI. They are not booked savings or revenue.'],
        ['Per-action AI ledger','Action / case, provider / model, fallback status, input/output/thinking/cached tokens, USD, INR and latency. Unknown failed usage is marked unmetered; known totals may be incomplete.'],
    ],[.29,.71]),
    p('<b>Other accessible screens:</b> Queue, Workbench, Agent Orchestrator, Prompt Studio (inspection) and AI Portal Assistant. CFO can run local diagnostic evaluation and ask assistants, but cannot submit/analyze cases, review/attest, tune/activate prompts, run security tests or reconstruct audit packets.','small'),
    p('<b>Accountability in principle:</b> CFO owns the financial assumptions, spend oversight and economic interpretation. Trade Operations retains business process ownership; CRO and CISO retain their control responsibilities.','small'),
])

page('10. CISO login: Security & Residency','SECURITY / ANANYA RAO / /exec/ciso',[
    Screenshot('ciso-home.png',205),Spacer(1,7),p('Actual CISO localhost screen, top excerpt. The controls below describe the local prototype.','small'),
    table(['Panel','Details available to CISO'],[
        ['Control KPIs','Local residency simulation, 20 MB gateway payload cap, zero exposed write tools and zero sanctions auto-clears. Direct public provider use is not proof of India-only processing.'],
        ['Gateway control chain','PDF text-layer intake, SHA-256, injection checks, passive untrusted-data sandbox, backend-only provider access and mandatory evidence critic. These are bounded controls, not perfect attack immunity.'],
        ['Accepted payload distribution','Local accepted-document counts grouped by size: <50 KB, 50 KB–1 MB and 1–20 MB. Rejected payloads are represented as intake events.'],
        ['Adversarial PDF exercise','CISO can generate and scan five local malicious text-layer PDFs. Results show attack, hash and blocked/missed status. No model call; the exercise creates a local security/audit event.'],
        ['Centre-scoped access and resilience','Explains Centre 1 access and isolated centres; fail-closed signed entitlements. Fallback toggle selects the associated test/chat behavior, not global provider policy.'],
    ],[.29,.71]),
    p('<b>Other accessible screens:</b> shared Queue, Workbench, Agent Orchestrator, Prompt Studio (inspection), AI Portal Assistant. CISO cannot review/attest, assign cases, submit/analyze bundles, save/activate prompts, read CFO dashboard data or download CRO audit reconstructions.','small'),
    p('<b>Accountability in principle:</b> CISO owns security policy and control effectiveness requirements. Engineering implements the scanner, entitlements and gateway. CISO does not replace the Financial Crime team’s sanctions-clearance authority.','small'),
])

page('11. CRO login: Model Risk & Audit','RISK & ASSURANCE / VIKRAM DESAI / /exec/cro',[
    Screenshot('cro-home.png',205),Spacer(1,7),p('Actual CRO localhost screen, top excerpt. Audit downloads and prompt activation are privileged CRO actions.','small'),
    table(['Panel','Details available to CRO'],[
        ['Risk KPIs','Reviewed-finding dismissal rate with <12% target; 3-minute active review floor; zero autonomous verdicts; zero sanctions auto-clears. Dismissal rate is unavailable until findings are reviewed.'],
        ['Anti-automation-bias controls','180 seconds of active review; human confirm/dismiss responses; archived CDCS attestation; deterministic 5% centre sampling plus rapid-review streak escalation. Sampling is a QA marker, not completed independent QA.'],
        ['Append-only archive','Event count and eight-year retention intent; signed local mirrors and PostgreSQL write restrictions. Local WORM simulation, not regulated hardware-enforced immutable infrastructure.'],
        ['Case reconstructor','Select a Centre 1 presentation, reconstruct its event trail and verify HMAC signatures. Inspect hashes, LC snapshot, versions, observations, sanctions, costs, review duration and attestation.'],
        ['Audit downloads','Download signed JSON or generated audit PDF for the selected case. Can inspect each event’s payload and retention date. Only CRO can call the reconstruction API.'],
    ],[.29,.71]),
    p('<b>Other permissions:</b> all shared screens; simulated assignment; propose Tier-2 guidance; activate or restore a prompt version; local evaluation and assistants. CRO cannot submit/analyze customer bundles, review findings, earn checker time, attest, run the CISO red-team action or view CFO/CISO dashboard data.','small'),
    p('<b>Accountability in principle:</b> CRO owns model/prompt governance and assurance expectations. The CRO persona’s activation permission implements one governance checkpoint. It does not make CRO the document examiner or technical owner of every agent.','small'),
])

page('12. Who owns each core agent in principle?','ACCOUNTABLE BUSINESS / CONTROL OWNER ≠ TECHNICAL MAINTAINER ≠ USER',[
    p('The following mapping explains who should answer for each component’s behavior in the capstone operating model. It is a responsibility recommendation grounded in the slice, not a claim that every responsibility is encoded as a separate portal permission. Engineering maintains all implementations.'),
    table(['Agent / component','Primary accountable owner in principle','Users, controls and boundary'],[
        ['Orchestrator Supervisor / triage router','Head of Trade Finance / Trade Operations — workflow correctness, scope and exception routing.','CHECKER initiates case processing. All four roles inspect traces. CRO governs model-use limits; CISO security; CFO cost guardrails. No user bypasses lane locks.'],
        ['Intake Sandbox Gate','CISO / Information Security — document security policy and allowed intake.','Automatically checks submissions before agent processing. CHECKER can submit; all roles inspect results. CISO owns the red-team exercise; engineering maintains checks.'],
        ['Cited Field Extraction Agent','Trade Operations — required trade fields, source usability and operational correctness.','CRO governs model validation/grounding requirements. CHECKER launches synthetic runs; all roles inspect cited output. Insufficient evidence becomes a gap.'],
        ['Deterministic date / amount / currency engine','Trade Operations / qualified trade subject-matter lead — exact-rule interpretation.','Runs automatically. All roles can inspect results; rules are maintained in code. “UCP 600 engine” does not mean a complete legal compliance engine.'],
        ['Sanctions pre-screen simulator','Financial Crime / sanctions compliance — screening policy and every hit’s disposition.','Called automatically. All roles may inspect case status. No clearance action exists. CISO security ownership and CRO model governance do not transfer sanctions-clearance authority.'],
    ],[.24,.35,.41]),
    h('Why Trade Operations owns the business agents'),
    p('The purpose is earlier evidence and correct triage of digital LC presentations. The Trade Finance process owner defines what a useful pre-check must do; the CDCS checker remains accountable for examining individual cases. The implementation team supplies the software, and control functions govern its use.'),
    note('Financial Crime is an accountable function, not a fifth login','The brief requires Financial Crime to review all potential hits. The prototype simulates that boundary and keeps hits locked. It does not implement a Financial Crime account or a clearance workbench.'),
])

page('13. Ownership of critics, assistants and controls','PRINCIPLED RESPONSIBILITY MAPPING / PERMISSIONS DOCUMENTED SEPARATELY',[
    table(['Agent / supporting component','Primary accountable owner in principle','Who uses or controls it in this prototype'],[
        ['Semantic Comparison Agent','Trade Operations — materiality and usable trade observations; CRO governs model risk.','CHECKER initiates permitted synthetic analysis; all roles inspect results. Models suggest findings, never a final bank verdict.'],
        ['Independent semantic evidence critic','CRO / Model Risk — independent challenge and acceptance standards; Trade Operations supplies domain judgement.','Runs automatically in the AI analysis path. All roles inspect traces/interceptions. No portal user can disable or overrule its checks.'],
        ['Mandatory exact-source critic','CRO / Model Risk — grounding standard; CISO shares responsibility for instruction and prohibited-output controls.','Deterministic validation of evidence and safe outputs. Shared inspection; no manual bypass. Engineering maintains the validators.'],
        ['Prompt Tuner / prompt lifecycle','CRO / Model Risk — guidance approval and version governance. Trade Operations owns business feedback.','CHECKER and CRO propose; CRO activates/restores. Tier-1 cannot be edited in the UI. A candidate is not automatically approved.'],
        ['LC Copilot / Q Copilot / Portal Assistant','Trade Operations / portal product owner — user guidance and business correctness.','All four roles use role-aware help. CFO owns financial guidance assumptions; CISO security guidance; CRO assurance guidance. Engineering maintains retrieval; CRO governs grounded model behavior.'],
        ['LLM Gateway Router / budget controls','Engineering / platform owner — provider reliability and configuration. CISO owns security requirements; CFO cost policy.','Automatic provider/schema/retry/budget behavior. No secret/model-admin UI; all roles can inspect relevant traces. A fallback toggle is request-scoped.'],
        ['Cost ledger and ROI reporting','CFO / Finance — accounting interpretation, assumptions and cost oversight.','Recorded by backend; financial dashboard is CFO-only. Cost limits also constrain automated runs. No financial screen owns legal examination decisions.'],
        ['Audit archive / reconstruction','CRO / Risk & Assurance — evidential completeness and audit use. CISO owns integrity requirements.','Engineering operates storage/signatures. CRO reconstructs/downloads; other roles see permitted case evidence but not the audit packet endpoint.'],
    ],[.25,.38,.37],padding=7),
    p('For each agent: name one primary accountable function, distinguish its operators from its maintainers, and retain cross-cutting CRO/CISO/CFO controls. A CXO having an oversight duty does not imply access to every dashboard or permission to perform every action.','small'),
])

page('14. Visible controls and restricted actions','IMPORTANT DETAILS WHEN PRESENTING THE CURRENT UI',[
    Screenshot('checker-cfo-restricted.png',175),Spacer(1,7),p('CDCS opening Commercial & FinOps: the sidebar link is visible, but the content is restricted.','small'),
    table(['Current behavior','How to explain it accurately'],[
        ['All eight navigation links are visible to all four roles.','Shared navigation is deliberate in this demo. Different-role executive links show a lock and open an authorization page. Backend executive APIs also enforce the role.'],
        ['Customer simulator is shown on the shared queue.','CFO/CISO/CRO may open its UI, but catalogue/import/upload APIs require CHECKER. Presence of the button does not authorize a submission.'],
        ['Synthetic AI-run card can appear on a CXO’s case view.','The frontend checks the feature flag, not the user role. Backend analysis requires CHECKER; a CXO attempt is rejected. This is a UI/permission mismatch, not extra access.'],
        ['Prompt text areas remain editable for CFO/CISO.','Typing is only local editor state. The proposal button is disabled and save API rejects unauthorized roles. Activation remains CRO-only.'],
        ['CHECKER and CRO can see assignment selectors.','Roster API allows those roles. CFO/CISO receive no roster; their queue omits the populated assignment control. Assignment does not confer review ownership.'],
    ],[.36,.64],padding=7),
    note('Suggested UI polish — not implemented for this document','Hide or disable customer-submission and synthetic-AI-run actions for CXO viewers, and make non-editable prompt views read-only. Keep the existing backend checks. This would make the UI communicate its permissions more clearly without changing Slice 1 scope.'),
])

page('15. A role-by-role teammate walkthrough','A PRACTICAL DEMO SCRIPT / NO CLOUD OR BANK INTEGRATION',[
    table(['Step / login','Show','Explain'],[
        ['1 · Trade Operations','Start at /queue. Filter a lane; search LC-DEMO-20261128-04; open workbench.','Analysts begin with prior customer submissions. The customer-upload simulator is just a prototype stand-in.'],
        ['2 · Trade Operations','Follow the goods comparison’s invoice citation; inspect original PDF and counterpart.','AI/rules provide evidence; CDCS performs the examination. Finding review and attestation are checker privileges.'],
        ['3 · Trade Operations','Open Agent Orchestrator; inspect a saved trace.','CDCS can inspect every pipeline stage. Observing agents does not give permission to edit their internals.'],
        ['4 · Trade Operations','Open each Executive Oversight link.','All links are visible, but each dashboard requires its corresponding CXO persona. Do not claim dashboard contents are shared with CDCS.'],
        ['5 · Finance','Switch persona. Inspect Commercial & FinOps, scenario toggles and cost ledger.','Finance owns economic assumptions and cost oversight. Shared cases and agents remain accessible; examination writes do not.'],
        ['6 · Security','Switch persona. Inspect the security chain, payload chart and red-team control.','CISO owns security controls. The exercise is a local diagnostic action, and residency is simulated.'],
        ['7 · Risk & Assurance','Inspect Model Risk & Audit; select a case and reconstruct its record. Visit Prompt Studio.','CRO can reconstruct/download audit evidence and activate local prompt versions; CRO cannot attest a trade case.'],
        ['8 · Any role','Open AI Portal Assistant; inspect role-aware suggestions.','Guidance follows the current role. Changing a response lens or selected case does not change permissions.'],
    ],[.20,.40,.40]),
    h('Three questions to close the discussion'),
    b('<b>Who owns the trade outcome?</b> Trade Finance / Trade Operations owns the workflow; the qualified CDCS checker owns individual examination and attestation.'),
    b('<b>Who governs agent use?</b> CRO governs model/prompt risk, CISO security, Financial Crime sanctions, and CFO financial assumptions/spend. Engineering maintains the system.'),
    b('<b>Who can inspect it?</b> All four local roles inspect centre-scoped shared workspaces. Privileged actions and executive data remain separately controlled.'),
])

page('16. Verification and implementation references','CURRENT IMPLEMENTATION / NOT A PROPOSED PERMISSION REDESIGN',[
    p('Verified on 29 November 2026 against the running local application. Read-only checks covered ten API endpoints for each of four roles; browser checks confirmed all four landing screens, shared sidebar links, shared Agent Orchestrator access and the CDCS → CFO restriction screen.'),
    table(['Read API / result','CDCS','CFO','CISO','CRO'],[
        ['Queue, case, agents, prompts, assistant context','200','200','200','200'],
        ['Simulated checker roster','200','403','403','200'],
        ['CFO dashboard','403','200','403','403'],
        ['CISO dashboard','403','403','200','403'],
        ['CRO dashboard and case audit packet','403','403','403','200'],
    ],[.44,.14,.14,.14,.14]),
    p('200 = successful authorized read. 403 = forbidden for the selected role. Write-action permissions were inspected in code rather than exercised; no findings, assignments, prompts or audit records were changed for this guide. A real checker examination may normally update review time, so screenshot capture avoided case-review activity.','small'),
    table(['Source','What it establishes'],[
        ['frontend/src/App.tsx','Login choices, default landing pages, shared sidebar links, routes and lock indicators.'],
        ['frontend/src/pages.tsx','Executive role gating; Agents, Prompt Studio, CFO, CISO and CRO screen contents and controls.'],
        ['frontend/src/trade.tsx; EvidenceReview.tsx','Queue/workbench, assignment visibility, review controls and synthetic analysis UI.'],
        ['backend/app/main.py; auth.py','Action-specific require_role checks, signed centre entitlements and centre-scoped document access.'],
        ['backend/app/seed.py; services/prompt_registry.py','Seeded role identities, certification flags, locked envelope and prompt lifecycle.'],
        ['backend/app/services/portal_assistant.py; agents/','Role-aware retrieval and agent implementations. Ownership mapping is conceptual, not a stored owner-role ACL.'],
        ['brief description.txt; supplied capstone PDF','Business scope, Trade Finance sponsor, human accountability and Financial Crime boundary.'],
    ],[.43,.57],padding=7),
    p('Local verification files: .runtime/role-access-guide/api-access-check.json and browser-access-check.json. Screenshots contain only synthetic demo data. They support the current access description, not a production identity or security certification.','small'),
    note('Scope of this deliverable','This PDF adds the requested role, screen, action and ownership explanation. It does not change application permissions or deploy the prototype. For the wider first-slice processing walkthrough, use the companion teammate guide.'),
])

if __name__ == '__main__':
    # Ensure the published access summary matches the actual read-check results.
    report=json.loads((ASSETS/'api-access-check.json').read_text(encoding='utf-8'))
    for role in ['checker','cfo','ciso','cro']:
        statuses=report['roles'][role]['status']
        assert statuses['/agents']==200
        for executive in ['cfo','ciso','cro']:
            assert statuses['/exec/'+executive]==(200 if role==executive else 403)
    OUT.parent.mkdir(exist_ok=True)
    doc=Guide(str(OUT),pagesize=A4,title='Coastal Pulse — Screen Access and Agent Ownership',author='Coastal Pulse Project Team',leftMargin=48,rightMargin=48,topMargin=58,bottomMargin=57)
    doc.addPageTemplates(PageTemplate(id='guide',frames=Frame(48,57,W,PH-115,leftPadding=0,bottomPadding=0,rightPadding=0,topPadding=0),onPage=furniture))
    doc.multiBuild(story)
    print(OUT)
