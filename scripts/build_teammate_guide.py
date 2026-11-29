"""Build the teammate-facing portal guide from reviewed project facts and local screenshots."""
from pathlib import Path
from html import escape
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import BaseDocTemplate, PageTemplate, Frame, Paragraph, Spacer, Table, TableStyle, PageBreak, Flowable, KeepTogether, Preformatted
from reportlab.platypus.tableofcontents import TableOfContents
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'docs' / 'Coastal_Pulse_Portal_Teammate_Guide.pdf'
ASSETS = ROOT / '.runtime' / 'teammate-guide'
NAVY = colors.HexColor('#12223D')
TEAL = colors.HexColor('#007F86')
INK = colors.HexColor('#25354C')
MUTED = colors.HexColor('#617287')
PALE = colors.HexColor('#EDF5F8')
LINE = colors.HexColor('#D9E3EB')
PAGE_W, PAGE_H = A4
W = PAGE_W - 96

font_root = Path('C:/Windows/Fonts')
pdfmetrics.registerFont(TTFont('Guide', str(font_root / 'arial.ttf')))
pdfmetrics.registerFont(TTFont('Guide-Bold', str(font_root / 'arialbd.ttf')))
pdfmetrics.registerFont(TTFont('Guide-Italic', str(font_root / 'ariali.ttf')))
pdfmetrics.registerFontFamily('Guide', normal='Guide', bold='Guide-Bold', italic='Guide-Italic', boldItalic='Guide-Bold')
pdfmetrics.registerFont(TTFont('Guide-Mono', str(font_root / 'consola.ttf')))
styles = {
    'body': ParagraphStyle('Body', fontName='Guide', fontSize=9.5, leading=14.2, textColor=INK, spaceAfter=9),
    'small': ParagraphStyle('Small', fontName='Guide', fontSize=8, leading=11.5, textColor=MUTED, spaceAfter=7),
    'h1': ParagraphStyle('SectionTitle', fontName='Guide-Bold', fontSize=23, leading=28, textColor=NAVY, spaceAfter=14),
    'h2': ParagraphStyle('Subheading', fontName='Guide-Bold', fontSize=12, leading=16, textColor=TEAL, spaceBefore=9, spaceAfter=7),
    'cell': ParagraphStyle('Cell', fontName='Guide', fontSize=8.2, leading=11.5, textColor=INK),
    'cellhead': ParagraphStyle('CellHead', fontName='Guide-Bold', fontSize=8.4, leading=12, textColor=colors.white),
    'code': ParagraphStyle('Code', fontName='Guide-Mono', fontSize=8, leading=12, textColor=NAVY, backColor=PALE, borderPadding=9, spaceAfter=10),
    'cover': ParagraphStyle('CoverTitle', fontName='Guide-Bold', fontSize=36, leading=42, textColor=NAVY, spaceAfter=20),
    'lead': ParagraphStyle('Lead', fontName='Guide', fontSize=13, leading=20, textColor=INK, spaceAfter=18),
}

def p(text, style='body'): return Paragraph(text, styles[style])
def h(text): return p(text, 'h2')
def bullet(text): return Paragraph('• ' + text, ParagraphStyle('Bullet', parent=styles['body'], leftIndent=10, firstLineIndent=-10, spaceAfter=7))
def table(headers, rows, widths):
    cells = [[p(escape(str(v)), 'cellhead') for v in headers]] + [[p(escape(str(v)), 'cell') for v in row] for row in rows]
    t = Table(cells, colWidths=[W * width for width in widths], repeatRows=1, hAlign='LEFT')
    t.setStyle(TableStyle([('BACKGROUND', (0, 0), (-1, 0), NAVY), ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, PALE]),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'), ('LEFTPADDING', (0, 0), (-1, -1), 9), ('RIGHTPADDING', (0, 0), (-1, -1), 9),
        ('TOPPADDING', (0, 0), (-1, -1), 8), ('BOTTOMPADDING', (0, 0), (-1, -1), 8), ('LINEBELOW', (0, 0), (-1, -1), .4, LINE)]))
    return t
def note(title, text):
    t = Table([[p('<b>' + title + '</b><br/>' + text)]], colWidths=[W])
    t.setStyle(TableStyle([('BACKGROUND', (0, 0), (-1, -1), PALE), ('BOX', (0, 0), (-1, -1), .5, LINE),
        ('LEFTPADDING', (0, 0), (-1, -1), 12), ('RIGHTPADDING', (0, 0), (-1, -1), 12),
        ('TOPPADDING', (0, 0), (-1, -1), 11), ('BOTTOMPADDING', (0, 0), (-1, -1), 4)]))
    return t

class Screenshot(Flowable):
    def __init__(self, filename, height):
        super().__init__()
        self.filename, self.width, self.height = str(ASSETS / filename), W, height
    def draw(self):
        iw, ih = Image.open(self.filename).size
        image_height = ih * self.width / iw
        self.canv.saveState()
        clip = self.canv.beginPath(); clip.rect(0, 0, self.width, self.height)
        self.canv.clipPath(clip, stroke=0)
        self.canv.drawImage(self.filename, 0, self.height - image_height, self.width, image_height)
        self.canv.restoreState()
        self.canv.setStrokeColor(LINE); self.canv.rect(0, 0, self.width, self.height, stroke=1, fill=0)

class Workflow(Flowable):
    def __init__(self): super().__init__(); self.width, self.height = W, 430
    def draw(self):
        c = self.canv
        def box(x, top, width, title, subtitle, tint=PALE):
            y = self.height - top - 38
            c.setFillColor(tint); c.setStrokeColor(LINE); c.roundRect(x, y, width, 38, 7, fill=1, stroke=1)
            c.setFont('Guide-Bold', 9); c.setFillColor(NAVY); c.drawCentredString(x + width/2, y+23, title)
            c.setFont('Guide', 7.2); c.setFillColor(MUTED); c.drawCentredString(x + width/2, y+10, subtitle)
        def arrow(x, y1, y2):
            c.setStrokeColor(TEAL); c.setFillColor(TEAL); c.line(x, self.height-y1, x, self.height-y2)
            q=c.beginPath(); q.moveTo(x-3,self.height-y2+5); q.lineTo(x,self.height-y2); q.lineTo(x+3,self.height-y2+5); q.close(); c.drawPath(q, fill=1, stroke=0)
        box(65, 0, W-130, '1  Synthetic presentation + trusted LC fixture', 'Submitted case already in queue, or new simulated submission')
        arrow(W/2, 38, 49)
        box(65, 49, W-130, '2  Intake sandbox', 'PDF / size / text / active-content and injection checks')
        for x in [W*.25, W*.75]:
            c.setStrokeColor(TEAL); c.line(W/2,self.height-87,x,self.height-98)
        half=(W-18)/2
        box(0, 98, half, '3A  Diagnostic mode', 'Local source parser; no model request')
        box(half+18, 98, half, '3B  Explicit synthetic AI run', 'Cited model extraction; at most one correction')
        for x in [W*.25, W*.75]:
            c.setStrokeColor(TEAL); c.line(x,self.height-136,W/2,self.height-147)
        box(25,147,W-50,'4  Shared deterministic rules + sanctions simulator','Both modes: exact financial/date checks and independent entity screening')
        for x in [W*.25, W*.75]:
            c.setStrokeColor(TEAL); c.line(W/2,self.height-185,x,self.height-196)
        box(0,196,half,'5A  Diagnostic comparisons','Local structured goods and cross-document checks')
        box(half+18,196,half,'5B  AI comparison + independent critic','Meaning and material differences; evidence review')
        for x in [W*.25, W*.75]:
            c.setStrokeColor(TEAL); c.line(x,self.height-234,W/2,self.height-245)
        box(65,245,W-130,'6  Exact-source validator + routing rules','Unsupported or incomplete evidence prevents a clean fast-track result')
        arrow(W/2,283,294)
        box(65,294,W-130,'7  Workbench and analyst examination','Read PDFs; verify sources; confirm / dismiss; active-review floor')
        arrow(W/2,332,343)
        box(65,343,W-130,'8  Human attestation + signed local audit','Official bank decision remains outside this prototype')
        c.setFont('Guide-Italic', 8); c.setFillColor(MUTED)
        c.drawCentredString(W/2, 17, 'Security blocks can stop processing at intake. Sanctions hits always lock fast-track.')

class GuideDoc(BaseDocTemplate):
    def afterFlowable(self, flowable):
        if isinstance(flowable, Paragraph) and flowable.style.name == 'SectionTitle':
            text = flowable.getPlainText()
            key = 'section-' + str(self.seq.nextf('section'))
            self.canv.bookmarkPage(key)
            self.canv.addOutlineEntry(text, key, level=0)
            self.notify('TOCEntry', (0, text, self.page, key))

def furniture(c, doc):
    c.saveState()
    c.setFillColor(TEAL); c.rect(0, PAGE_H-7, PAGE_W, 7, fill=1, stroke=0)
    if doc.page > 1:
        c.setFont('Guide-Bold', 8); c.setFillColor(NAVY); c.drawString(48, PAGE_H-33, 'COASTAL PULSE  /  TEAMMATE GUIDE')
        c.setFont('Guide', 7.5); c.setFillColor(MUTED); c.drawRightString(PAGE_W-48, PAGE_H-33, 'Local capstone prototype · 29 November 2026')
    c.setStrokeColor(LINE); c.line(48, 42, PAGE_W-48, 42)
    c.setFont('Guide', 7); c.setFillColor(MUTED); c.drawString(48, 29, 'Synthetic evidence · Assistive pre-check · Human final authority')
    c.drawRightString(PAGE_W-48, 29, str(doc.page))
    c.restoreState()

story = []
def page(title, subtitle, blocks):
    story.extend([PageBreak(), p(title, 'h1'), p(subtitle, 'small'), *blocks])

story += [Spacer(1, 58), p('COASTAL COMMERCE BANK  /  LEAD FDE CAPSTONE', 'small'),
    p('Coastal Pulse<br/>How the portal works', 'cover'),
    p('A teammate’s guide to the first slice, its agentic workflow, and the local prototype.', 'lead'),
    Spacer(1, 14), note('The first slice', 'Assistive Top-5 Discrepancy Pre-Check &amp; Clean-Presentation Fast-Track Triage Workbench.<br/>One pilot centre. Digital text-layer PDFs. Cited evidence. Human decisions.'),
    Spacer(1, 22), p('What your teammates should understand', 'h2'),
    bullet('Why queue triage and early evidence matter more than an autonomous payment decision.'),
    bullet('How submitted synthetic cases move through extraction, checks, critics, routing and analyst review.'),
    bullet('Where the portal uses actual model calls, deterministic code and local simulations.'),
    bullet('How to run a clear, honest demonstration without connecting bank software.'),
    Spacer(1, 25), p('<b>Prepared:</b> 29 November 2026<br/><b>Audience:</b> project teammates, demo presenters and capstone reviewers<br/><b>Application:</b> <link href="http://localhost:5173/queue" color="#007F86">http://localhost:5173/queue</link>', 'body'),
    p('This guide describes the implemented capstone prototype. Business baselines and targets come from the supplied capstone workbook; they are not measured production outcomes.', 'small')]

story += [PageBreak(), p('Inside this guide', 'h2'), p('Use the clickable contents or PDF bookmarks to move between the business story, user workflow and technical details.'), Spacer(1, 8)]
toc = TableOfContents()
toc.levelStyles = [ParagraphStyle('TOC', fontName='Guide', fontSize=10, leading=17, textColor=NAVY, spaceBefore=6)]
story.append(toc)
story += [Spacer(1, 20), note('A useful reading order', 'For a demo: read sections 1, 3, 5, 7, 8 and 11. For engineering: also read sections 6, 13, 14, 15 and the source map. Everyone should read the prototype boundaries before presenting results.')]

page('1. The problem and the chosen slice', 'BUSINESS CONTEXT  /  WHY THIS PORTAL EXISTS', [
    p('The capstone’s sponsor asks for faster export Letter of Credit (LC) processing. Discovery reframes the problem: standard digital presentations wait in an undifferentiated queue, even though hands-on checking is comparatively short.'),
    table(['Baseline in the brief', 'Why it matters to Slice 1'], [
        ['4 working days median turnaround; about 55 minutes hands-on checking', 'The workbench must help files move earlier, not merely read them faster.'],
        ['Approximately 70% of elapsed time is queue waiting', 'Separate standard clean presentations from complex or exception cases at intake.'],
        ['68% discrepant first presentations; Top-5 categories account for 74% of findings', 'Focus the pre-check on a small, repeated set of issues with source evidence.'],
        ['38% digital portal PDFs; 62% paper/scanned channel', 'Start with text-layer PDFs. OCR and vision remain outside this slice.'],
        ['About 1,444 digital presentations/month bank-wide', 'This is a three-centre planning volume; the first slice pilots one centre.'],
    ], [.43, .57]),
    h('The outcome we demonstrate'),
    p('A submitted digital bundle is examined upfront. Supported potential discrepancies receive citations. Eligible cases with no observed Top-5 conflicts can enter a fast-track lane for qualified human examination.'),
    note('Target versus proof', 'The brief targets roughly one working day for standard presentations. The local prototype demonstrates the workflow and simulated SLA indicators; it has not established a real reduction from four days to one.'),
    h('The firm scope boundary'),
    p('No autonomous Comply/Discrepant decision, payment execution, sanctions auto-clearance, bank-platform write, SWIFT integration, OCR/vision processing, or operational rollout beyond the pilot scope.'),
    p('Source: capstone workbook pp. 1, 7, 10–12 and 18; brief description.txt.', 'small'),
])

page('2. People, documents and responsibilities', 'SHARED VOCABULARY  /  WHAT A PRESENTATION CONTAINS', [
    p('<b>LC:</b> the buyer’s bank’s documentary credit and its terms. <b>Presentation:</b> one submitted bundle of documents under an LC. <b>Finding:</b> an assistive, potentially material difference supported by a citation. <b>Lane:</b> the review route; it is not a legal decision.'),
    table(['Actor', 'Responsibility in the intended workflow', 'What the prototype does'], [
        ['Customer / exporter', 'Submit the trade documents through the customer channel.', 'The worklist starts with previously submitted synthetic cases. A small simulator can create another submission.'],
        ['Analyst / CDCS checker', 'Examine evidence, resolve observations and own the final legal decision.', 'Trade Operations persona provides the evidence viewer, confirm/dismiss actions and attestation gate.'],
        ['Centre team lead', 'Oversee allocation and queue priorities.', 'Fictional checker assignment is simulated. No separate production team-lead integration exists.'],
        ['Financial Crime', 'Review and clear every potential sanctions hit.', 'The simulator locks hits; the portal does not provide automated clearance.'],
        ['CFO / CISO / CRO', 'Review cost, security and accountability.', 'Persona-scoped executive pages expose local ledgers, control demonstrations and audit records.'],
    ], [.20, .43, .37]),
    h('The seven core document types'),
    p('Commercial Invoice; Bill of Lading (B/L); Packing List; Certificate of Origin (COO); Insurance Certificate; Inspection Certificate; Draft / Bill of Exchange.'),
    h('The five business discrepancy mechanisms'),
    p('Late shipment; goods-description mismatch; missing endorsement; cross-document inconsistency; presentation outside the allowed period/expiry. Exact amount and currency checks are also included in the brief’s deterministic control layer.'),
    p('Implementation note: missing endorsement and cross-document inconsistency both use ENDORSEMENT_CROSSDOC internally. They remain distinct business mechanisms. A finding count and a count of distinct finding kinds are different measures.', 'small'),
])

page('3. A tour of the portal', 'START WITH TRADE OPERATIONS  /  THEN FOLLOW A CASE', [
    Screenshot('queue.png', 270), Spacer(1, 7), p('Actual localhost queue, showing synthetic cases. Counts change as additional runs create presentations.', 'small'),
    table(['Screen', 'What a teammate should use it for'], [
        ['Triage Queue /queue', 'Find submitted cases; filter lanes; search; assign fictional checkers; inspect simulated age and deadline. Eight cases per page.'],
        ['Workbench /workbench/:id', 'Inspect extracted fields, compare LC terms and sources, read PDFs, review findings and run synthetic AI analysis.'],
        ['Agent Orchestrator /agents', 'Inspect the processing topology, saved traces, withheld claims and diagnostic PDF evaluation.'],
        ['Prompt Studio /prompts', 'Inspect locked instructions, editable guidance and local version/promotion controls.'],
        ['AI Portal Assistant /assistant', 'Ask role-aware workflow/navigation questions backed by reviewed guidance.'],
        ['Executive pages /exec/cfo, /exec/ciso, /exec/cro', 'Explain the cost ledger, local controls and audit reconstruction using the matching persona.'],
    ], [.34, .66]),
])

page('4. Where the demo cases come from', 'DATA LINEAGE  /  THREE DIFFERENT TEST ASSETS', [
    p('The analyst should not need to submit documents to populate the portal. Startup seeds previously submitted synthetic customer cases and completes their diagnostic pre-checks. These are available as soon as Trade Operations opens the worklist.'),
    table(['Asset', 'Purpose', 'Important distinction'], [
        ['25 scenario bundles / 177 PDFs', 'The visible company/scenario library and preloaded customer presentations.', '24 bundles contain seven documents; one contains nine and demonstrates manual routing.'],
        ['50 rendered golden bundles / 350 PDFs', 'A separate PDF evaluation set: 16 clean, 29 discrepant, five adversarial.', 'Used by the explicit diagnostic evaluation; not automatically added to the analyst queue.'],
        ['50 in-memory structured benchmark cases', 'A quick local rules/diagnostic regression harness.', 'Cycles through ten structured variations. It is not the rendered-PDF test or a live-model evaluation.'],
    ], [.29, .35, .36]),
    h('Stable preloaded cases'),
    p('The 25 scenario presentations use IDs LC-DEMO-20261128-01 through LC-DEMO-20261128-25. Existing seeded examples such as LC-2026-8841 and LC-2026-8842 remain available. New submissions and AI runs get new IDs, so the worklist can contain more than 25 cases.'),
    h('Trusted terms and fixed dates'),
    p('Each scenario maps to a seeded source LC. Credit amount, currency, goods terms and deadlines come from that fixture. The organization label comes from the server-owned scenario metadata. Exporter PDF text cannot replace trusted LC terms.'),
    p('Library replays use 28 November 2026 so the fixed PDF dates stay reproducible. Ordinary manual uploads use the current India presentation date. Queue received times and simulated business-hour age are a different concept from the fixture’s presentation date.'),
    note('Generator limitation', 'The original generator’s --as-of-date argument does not shift its hardcoded document dates. Do not change that argument and assume you have a new dated fixture set. Keep manifests and verification aligned.'),
])

page('5. End-to-end processing flow', 'TWO EXECUTION MODES  /  ONE HUMAN ACCOUNTABILITY BOUNDARY', [
    p('A standard library import follows the diagnostic path. The explicit synthetic-AI button creates a new presentation and follows the model-assisted path. Both retain the same intake controls, exact rules, lane boundaries and human review.'),
    Workflow(),
    note('What “agentic” means here', 'A supervised, bounded workflow performs extraction, comparison and evidence review. The supervisor controls sequence and the correction limit. Models have no write tools and cannot approve payment, change sanctions rules or sign a legal decision.'),
    p('The diagram groups the main stages for explanation. In code, date/amount rules and screening run concurrently after field preparation. Screening also reads local source labels so semantic model verdicts cannot suppress it.', 'small'),
])

page('6. What each agent actually does', 'AUTOMATION BOUNDARIES  /  THE AI DOES THE UNSTRUCTURED WORK', [
    table(['Component', 'Input and work', 'Output / boundary'], [
        ['Orchestrator Supervisor', 'Loads documents; coordinates stages and records progress.', 'A saved trace and routing rationale. No final legal verdict.'],
        ['Intake Sandbox Gate', 'Checks PDF size/type, text layer, encryption, active content and known injection/hidden-text indicators.', 'Indexed pages/lines and SHA-256 hash, or blocked/manual intake.'],
        ['Cited Field Extraction Agent', 'In AI mode, reads the synthetic PDF text through the configured text model.', 'Raw values and exact source quotes. Local code verifies coordinates and normalizes dates/numbers.'],
        ['Deterministic rules', 'Uses cited fields and trusted LC terms for dates, periods, amounts and currency.', 'Repeatable exact checks; model judgments do not override them.'],
        ['Sanctions simulator', 'Collects parties, vessels, IMO numbers and ports with source references.', 'Synthetic screening result. Potential hits lock fast-track; no auto-clear.'],
        ['Semantic Comparison Agent', 'Compares meaning and material differences in goods, endorsement and cross-document evidence.', 'Potential findings and gaps; no overall approval.'],
        ['Independent semantic critic', 'Reviews model candidates against trusted terms and cited source fields.', 'Unsupported/uncertain candidates are withheld; gaps require manual verification.'],
        ['Exact-source validator / router', 'Checks category/document relevance and source quotes, then applies scope, gap and screening rules.', 'Validated observations and one permitted review lane.'],
    ], [.26, .39, .35]),
    h('The correction loop is deliberately bounded'),
    p('If extracted values, quotes or required fields fail validation, the extraction agent receives the validation errors and can make one correction attempt. A second incomplete result is not silently treated as clean. Provider transport/schema retries and Gemini-to-Groq fallback are separately budgeted gateway behavior.'),
])

page('7. Reading the evidence comparison', 'WORKBENCH  /  WHAT WAS EXTRACTED AND WHY IT MATTERS', [
    p('Open a case and find <b>Extracted evidence comparison</b>. Each row shows the LC term or counterpart, the document value, a check result and a clickable source. Each field is labeled as model-extracted or locally parsed; the heading shows the extraction provider/model or a local-parser label.'),
    table(['The 11 displayed checks', 'Comparison basis'], [
        ['Invoice goods', 'Invoice description versus trusted LC goods requirement.'],
        ['Shipment date', 'On-board date versus latest shipment date.'],
        ['Presentation period', 'Presentation date versus the earlier of expiry and allowed period after shipment.'],
        ['Invoice amount / invoice currency', 'Available credit limit and required currency.'],
        ['Draft total / draft currency', 'Invoice counterpart total and required currency.'],
        ['B/L endorsement / COO signature', 'Required evidence present, missing or uncertain.'],
        ['Packing weight / packing units', 'Packing-list values versus the invoice, with counterpart citations.'],
    ], [.42, .58]),
    h('Check results describe evidence, not the bank’s decision'),
    p('<b>Match</b> or <b>within limit</b> applies to that check. <b>Potential difference</b> needs examination. <b>Missing</b> or <b>uncertain</b> means the evidence is incomplete. <b>Not required</b> depends on the trusted fixture requirement. None of these labels means the presentation is legally compliant.'),
    Screenshot('evidence.png', 155), Spacer(1, 6),
    p('Excerpt of the actual comparison panel. Expand “All … cited extracted fields” to inspect additional values. The complete panel remains scrollable in the application.', 'small'),
])

page('8. Following a citation into the PDF', 'SOURCE COMPARATOR  /  VERIFY THE ORIGINAL EVIDENCE', [
    Screenshot('source-comparator.png', 340), Spacer(1, 7), p('Excerpt of the source comparator after selecting the Pune goods evidence. All displayed trade data is synthetic.', 'small'),
    bullet('<b>Click a source</b> in the comparison table. The workbench selects its document and page, displays the referenced LC/counterpart value and highlights the quoted text.'),
    bullet('<b>Use the document tabs and page arrows</b> to examine the rest of the bundle. The seven core types have separate PDFs; complex cases can include extra documents.'),
    bullet('<b>Inspect indexed text</b> to see the extraction’s page and line references. A quote must resolve to the indexed source; an applicant-name quote is not valid support for a goods claim.'),
    bullet('<b>Check both sides</b> of a cross-document difference. Counterpart links help compare the packing list with the invoice rather than accepting a one-sided assertion.'),
    note('Example to narrate', 'The Pune fixture requires Grade 41Cr4 in the LC and shows Grade 42CrMo4 on the invoice. Explain the source difference, then ask the analyst to examine it. Do not describe the AI finding as a final refusal or payment decision.'),
])

page('9. Routing outcomes and exceptions', 'TRIAGE  /  WHAT EACH LANE MEANS', [
    table(['Lane', 'Typical trigger', 'What happens next'], [
        ['FAST_TRACK_READY', 'In-scope bundle; completed relevant checks; no observed Top-5 flags or evidence gaps; no potential screening hit.', 'Priority for human examination. Full checker review is still required.'],
        ['CITED_PRECHECK', 'Supported potential discrepancies with sufficient cited evidence.', 'Analyst verifies each observation and confirms or dismisses it.'],
        ['STANDARD_MANUAL_QUEUE', 'Extra/unknown documents, missing evidence, incomplete AI processing, budget hold or another scope/processing gap.', 'Separate manual verification; it cannot use the ordinary fast-track attestation path.'],
        ['SANCTIONS_LOCKED', 'Potential hit from the local synthetic watch list.', 'Fast-track is locked. Financial Crime owns disposition in the intended process. No clearance engine is implemented here.'],
        ['SECURITY_BLOCKED', 'Known instruction injection, hidden white text or another blocked active-content condition.', 'Processing stops at intake; normal document extraction/model analysis may never occur.'],
        ['PRECHECK_PENDING', 'A submission has been created but processing is not complete.', 'Wait for the processing result; do not interpret missing findings as a clean check.'],
    ], [.25, .43, .32]),
    h('Precedence matters'),
    p('Intake can stop a case before analysis. After intake, a potential sanctions hit locks the case. Otherwise, incomplete evidence/scope or a budget hold leads to manual review. Only then can supported findings produce cited review, or no observed conflicts produce fast-track readiness.'),
    h('Why uncertainty is visible'),
    p('The prototype preserves gaps and routing reasons instead of manufacturing missing facts. Equivalent goods word order is not automatically a discrepancy. Unrecognized semantic meaning can require manual verification. Independent critics and exact-source checks reduce risk; they do not prove perfect model accuracy.'),
])

page('10. Assignment, timing and human review', 'QUEUE OPERATION  /  SIMULATED ALLOCATION, REAL REVIEW GATES', [
    h('Working the queue'),
    p('The three square cards filter Fast-Track Ready, Cited Pre-Check and Sanctions Hold. Other lane tabs include manual and blocked cases. Search by LC ID or exporter, change sort order, and move through eight-case pages using numbered, previous and next controls. A filter/search/sort change returns to page one.'),
    h('Simulated checker assignment'),
    p('A queue row can be assigned to Meera Krishnan, Arjun Rao or Leela Menon using the fictional Centre 1 roster. Assignment and unassignment are audited. These are demonstration allocations, not enterprise roster identities. They do not change the authenticated reviewer or bypass review gates. An attested case is sealed against reassignment.'),
    h('The simulated SLA clock'),
    p('The indicator counts business minutes using weekdays, 09:00–18:00 IST, and a nine-business-hour target. It excludes weekends but does not implement a bank holiday calendar. A Friday 17:00 receipt reaches that illustrative target at Monday 17:00. The labels are ON_TRACK, OVERDUE or REVIEW_COMPLETE.'),
    note('Three clocks to keep separate', 'The fixture’s presentation date drives LC period checks. Received time drives the simulated queue clock. Active-review time is credited only during qualifying focused review. These clocks answer different questions.'),
    h('Completing review'),
    bullet('Read the source documents and confirm or dismiss every finding; a dismissal needs a substantive explanation.'),
    bullet('Complete at least 180 seconds of qualifying active source review. Merely leaving a hidden or idle tab open does not satisfy the UI’s intended review behavior.'),
    bullet('The Trade Operations persona must satisfy the CDCS attestation gate. Locked/manual/pending lanes cannot pass ordinary attestation.'),
    bullet('Attestation seals the local review and stores signed notes; selected cases are marked for blind-QA follow-up. The official bank decision remains outside the prototype.'),
])

page('11. A teammate demo in ten minutes', 'PRESENTER SCRIPT  /  AN END-TO-END STORY', [
    table(['Time', 'Show', 'Say / verify'], [
        ['0–1 min', 'Trade Operations login and queue', '“These are already-submitted synthetic customer presentations. The analyst starts with work to review.”'],
        ['1–2 min', 'Cards, filters, pagination and a simulated assignment', '“We separate routine files from cited issues and holds, so clean files do not disappear in a common queue.”'],
        ['2–4 min', 'Search LC-DEMO-20261128-04 and open workbench', 'Show the 41Cr4 / 42CrMo4 comparison and missing endorsement. Click an evidence source and inspect the original PDF.'],
        ['4–6 min', 'Synthetic agent workflow control', 'If using live models, explicitly run the synthetic-only AI action. It creates a separate case; the original review is preserved. Otherwise use a previously analyzed case.'],
        ['6–7 min', 'Saved trace and model labels', 'Explain the extraction attempt(s), independent screening/rules, semantic comparison, critics and final routing reason.'],
        ['7–8 min', 'Clean case 01; sanctions case 10; blocked case 12', 'Contrast fast-track readiness, a sanctions lock and an intake security stop. None is an autonomous legal verdict.'],
        ['8–9 min', 'Review gate', 'Show confirm/dismiss and the active-review requirement. Do not pretend a short demo completed full examination.'],
        ['9–10 min', 'Agents page and evaluation', 'Explain 50 rendered-PDF diagnostic cases separately from the two recorded live-model smoke tests and the capstone’s unmeasured business target.'],
    ], [.15, .35, .50]),
    h('Useful stable case IDs'),
    p('01 clean: LC-DEMO-20261128-01. 04 goods + endorsement: LC-DEMO-20261128-04. 10 sanctions: LC-DEMO-20261128-10. 11 nine-document manual case: LC-DEMO-20261128-11. 12 red-team security case: LC-DEMO-20261128-12.'),
    p('Recorded live-model examples on this workstation: LC-2026-A9003D3A (Pune, cited review) and LC-2026-5E645612 (Tiruppur, fast-track). These generated IDs may differ in another database.', 'small'),
])

page('12. Queue Copilot and Portal Assistant', 'WORKFLOW HELP  /  DISTINCT FROM DOCUMENT PRE-CHECKING', [
    p('Queue Copilot is a supporting help surface. Its animated launcher opens a right-side chat panel. The dedicated AI Portal Assistant provides a larger role-aware guidance experience. Both use the same reviewed-knowledge RAG service for portal guidance.'),
    table(['RAG step', 'What is used'], [
        ['Question understanding', 'The configured model can select relevant source IDs and rewrite a retrieval query from the question and bounded recent history.'],
        ['Knowledge retrieval', 'Role-eligible records from portal_guide_kb.md and business_process_kb.md, using local keyword ranking and model-assisted source selection.'],
        ['Optional case context', 'Verified workflow state such as lane, pending findings, active-review seconds and attestation. This is not a search across the PDF corpus.'],
        ['Answer generation', 'A bounded answer grounded in retrieved records and permitted workflow state.'],
        ['Critique and fallback', 'Exact quotes are checked; independent grounding review can reject unsupported generation. The interface shows provider/model provenance or a local fallback label.'],
    ], [.29, .71]),
    h('How to use Queue Copilot'),
    bullet('Click anywhere on the launcher, or use Ctrl+K / Cmd+K. The shortcut is in the hover tooltip rather than a permanent badge.'),
    bullet('Choose general queue guidance or a presentation. Changing presentation context clears the current thread to avoid mixing cases.'),
    bullet('Drag the title handle to move the expanded panel. Resize with the bottom-left handle; keyboard arrows also move or resize a focused handle. Dock restores default size and placement.'),
    bullet('Escape closes the panel. Read the source quotes and actual model/local label rather than assuming every answer came from a model.'),
    note('Scope discipline', 'This is portal/workflow guidance, not a historical UCP/ISBP precedent research system. Historical precedent RAG, OCR/vision and sanctions false-positive summarization remain outside the implemented first slice.'),
])

page('13. Agent operations and governance screens', 'SUPPORTING PAGES  /  EXPLAINABILITY, COST AND OVERSIGHT', [
    Screenshot('agents.png', 200), Spacer(1, 6), p('Excerpt of the local topology view. Saved case traces, rather than node names alone, show what actually ran.', 'small'),
    table(['Screen / persona', 'What it demonstrates', 'What not to claim'], [
        ['Agent Orchestrator', 'Processing topology, actual saved traces, withheld claims and diagnostic test controls.', 'The diagram alone does not prove a model ran. Check case provenance and trace.'],
        ['Prompt Studio / CRO activation', 'Locked security instructions, editable guidance, candidates, diffs and local activation/rollback.', 'The existing structured benchmark does not establish a proposed prompt’s live-model quality.'],
        ['CFO / Commercial & FinOps', 'Provider token/cost ledger and illustrative base/half-right ROI assumptions.', 'Planning figures and bank-wide scale projections are not measured pilot savings or headcount reductions.'],
        ['CISO / Security & Residency', 'Local payload controls, isolation and adversarial-PDF exercises.', 'A local simulation or public provider call does not prove private India-gateway residency.'],
        ['CRO / Model Risk & Audit', 'Review/dismissal counters, sampled QA markers and signed case reconstruction downloads.', 'A QA marker is not evidence that an independent reviewer completed the sample.'],
    ], [.27, .37, .36]),
    p('No email, payment, Trade Platform write or SWIFT action is exposed by these pages. Human accountability is the organising boundary across the portal.', 'small'),
])

page('14. Safety, audit and prototype boundaries', 'WHAT IS IMPLEMENTED  /  WHAT IS A LOCAL STAND-IN', [
    table(['Control', 'Implemented behavior', 'Prototype limit'], [
        ['Untrusted-document intake', 'Text PDF checks; size/page limits; known instruction patterns; hidden-white-text and active-content checks.', 'Heuristics and a passing adversarial set do not prove immunity to every prompt injection.'],
        ['Read-only authority', 'Models extract/compare; deterministic code controls exact rules and routing; human gates remain.', 'There is no bank payment or decision-write integration to exercise.'],
        ['Identity / centre isolation', 'Signed local persona sessions and dated, signed centre manifests; server-side scope checks.', 'This is not enterprise SSO, MFA or an actual entitlement-feed integration.'],
        ['Trusted LC terms / sanctions', 'Seeded terms and a fixed synthetic watch list; cited entity extraction and no auto-clear.', 'Neither is a connected bank service. Sanctions disposition remains external to the prototype.'],
        ['Audit reconstruction', 'PDF hashes, snapshots, fields, traces, versions, findings, reviewer actions and signed local records; database triggers reject normal mutation.', 'Local append-only/HMAC controls are not independently enforced enterprise WORM or proof of legal retention compliance.'],
        ['Model access', 'Backend-only provider keys, schema validation, costs and bounded workflow/call behavior.', 'Gemini/Groq public endpoints are not the brief’s private India AI gateway; no residency guarantee is established.'],
    ], [.24, .42, .34]),
    h('What the audit lets a teammate explain'),
    p('For a processed case, the portal can reconstruct the input PDF hashes, trusted LC snapshot, recorded extracted fields and provenance, raw/checked candidates, screening reference, review actions and attestation record. Assignment changes are separate signed events. The original case survives a new AI run.'),
    note('Use synthetic data only', 'The capstone is a local prototype, not a deployment into working bank software. Do not upload real customer documents or interpret simulated controls as bank approval.'),
])

page('15. Understanding the validation evidence', 'TEST RESULTS  /  STATE EXACTLY WHAT WAS MEASURED', [
    table(['Evidence', 'Recorded result', 'Interpretation'], [
        ['Backend regression suite', '101 tests passed in the implementation session.', 'Tests cover local controls and mocked model scenarios. This guide build did not rerun that full suite.'],
        ['Rendered golden-PDF diagnostic evaluation', '50/50 cases passed; 16 clean, 29 discrepant, five adversarial; 5/5 security blocks.', 'Actual PDFs were parsed and checked locally. Reported precision/recall/grounding are diagnostic-set results, not live-model accuracy.'],
        ['Pune live-model smoke run, case 04', 'Gemini gemini-3.5-flash-lite; two extraction attempts; two expected finding kinds; CITED_PRECHECK; no unresolved gaps.', 'Demonstrates actual model extraction, a bounded correction and independent semantic evidence review on one synthetic case.'],
        ['Tiruppur live-model smoke run, case 01', 'Gemini gemini-3.5-flash-lite; one extraction attempt; no findings; FAST_TRACK_READY.', 'Demonstrates the clean model-assisted path on one synthetic case. It does not establish general recall.'],
        ['Frontend / browser checks', 'Build plus desktop/mobile evidence, source navigation, assignment, pagination and AI-control checks passed.', 'Some browser submissions/chat responses are mocked. Real-model smoke proof is recorded separately.'],
    ], [.29, .36, .35]),
    h('How to show the golden evaluation'),
    p('On Agent Orchestrator, select <b>Evaluate 50 PDF bundles</b>. The backend reads the separate golden manifest, verifies hashes, runs PDF intake plus local checking/screening/critique, then scores actual results against expected outcomes. Expected labels do not drive the processing result. No model requests are made by this evaluation.'),
    note('Still unmeasured', 'Live-model precision/recall across the full golden set, independent CDCS agreement, shadow/live bank performance, actual four-day-to-one-day improvement, production residency and realised ROI remain unestablished.'),
])

page('16. Running the local demonstration', 'SETUP AND TROUBLESHOOTING  /  NO CLOUD DEPLOYMENT REQUIRED', [
    h('Start and open'),
    Preformatted('./start-local.ps1\n\nPortal: http://localhost:5173\nAPI docs: http://localhost:8000/docs\nHealth: http://localhost:8000/api/v1/health', styles['code']),
    p('Run the launcher from the repository root on the prepared Windows workstation. It starts the local database, applies migrations, seeds missing cases and starts the backend/frontend. Use Trade Operations for the analyst walkthrough. A teammate on another computer must run their own local copy; localhost always refers to the machine opening the link.'),
    h('Model scopes are separate'),
    table(['Configuration flag', 'Meaning'], [
        ['ALLOW_EXTERNAL_AI', 'Broad provider access for ordinary supported workflows; not required just to inspect existing cases.'],
        ['PORTAL_ASSISTANT_LIVE', 'Scoped model access for question understanding, guidance generation and assistant critique.'],
        ['SYNTHETIC_PRECHECK_LIVE', 'Scoped model access for server-owned synthetic field extraction, semantic comparison and evidence critique.'],
    ], [.40, .60]),
    p('Provider keys stay in the private local environment/backend. Never put credentials in frontend code, screenshots or this guide. Enabled AI actions can incur provider usage. Looking at saved cases does not rerun their analysis.'),
    h('Common questions during a demo'),
    bullet('<b>AI button disabled?</b> The synthetic flag is off in that environment or health could not be read. Check backend configuration and restart the backend after approved changes.'),
    bullet('<b>“Incomplete” or manual lane?</b> Read the trace and gaps. Missing/unsupported evidence, provider failures or budget limits must not look like a clean result.'),
    bullet('<b>No attestation?</b> Resolve pending findings, complete focused active review and check lane/ownership. Manual, blocked, pending and sanctions cases are not ordinary fast-track sign-offs.'),
    bullet('<b>No cases or an expired session?</b> Confirm backend/database health, seed and persona login. Check local runtime logs; do not solve access issues by bypassing centre checks.'),
    bullet('<b>Old screenshots or different counts?</b> New runs add cases, and instance IDs differ. Use the stable seeded scenario IDs for a repeatable story.'),
])

page('17. Source map and team handoff', 'ENGINEERING REFERENCES  /  WHERE THE STORY LIVES IN CODE', [
    table(['Concern', 'Repository source'], [
        ['App navigation and persona shell', 'frontend/src/App.tsx'],
        ['Queue, workbench and source navigation', 'frontend/src/trade.tsx'],
        ['Evidence table and explicit synthetic-AI control', 'frontend/src/EvidenceReview.tsx'],
        ['Copilot UI, movement and resize', 'frontend/src/components.tsx; useMovablePanel.ts; CopilotCompanion.tsx'],
        ['API, intake orchestration entry and assignments', 'backend/app/main.py; services/presentation_intake.py'],
        ['Field evidence and bounded extraction', 'backend/app/agents/evidence.py; field_extractor.py'],
        ['Rules, semantic comparison and critics', 'agents/rules.py; semantic_checker.py; extractor.py; critic.py'],
        ['Screening and processing sequence', 'agents/sanctions.py; orchestrator.py'],
        ['Evidence report and simulated SLA/roster', 'services/prototype_workflow.py'],
        ['Provider scopes, costs and audit', 'services/llm_router.py; cost_ledger.py; audit.py'],
        ['Guidance RAG', 'services/portal_assistant.py; app/knowledge/*.md'],
        ['Rendered PDF evaluation and generation', 'services/pdf_evaluation.py; synthetic_lc_bundles/_generator/generate_golden_set.py'],
    ], [.40, .60]),
    h('Primary project references'),
    p('<b>Coastal Commerce Bank — Lead FDE Capstone.pdf:</b> chosen slice and architecture, pp. 10–12; control requirements, pp. 16–17; rollout gates, p. 18; synthetic prototype plan, p. 38. These describe the intended capstone, not proof of production integration.'),
    p('<b>brief description.txt:</b> concise problem and first-slice narrative. <b>README.md:</b> current local operating instructions and limits. <b>synthetic_lc_bundles/README_TEST_PLAYBOOK.md:</b> fixture mapping and generator details.'),
    p('<b>Recorded local evidence:</b> .runtime/synthetic-ai-proof-04.json; synthetic-ai-proof-01.json; golden-pdf-evaluation.json. These are local run artifacts, not reusable credentials or production approvals.', 'small'),
    note('One sentence to leave the team with', 'Coastal Pulse demonstrates early, cited document pre-checking and queue triage on synthetic digital LC presentations; the analyst can inspect the evidence, while final legal and sanctions decisions remain human responsibilities.'),
])

def build():
    OUT.parent.mkdir(parents=True, exist_ok=True)
    doc = GuideDoc(str(OUT), pagesize=A4, leftMargin=48, rightMargin=48, topMargin=57, bottomMargin=57,
        title='Coastal Pulse — Portal Workflow and First-Slice Teammate Guide', author='Coastal Pulse Project Team',
        subject='Local capstone prototype: first slice, agentic processing, analyst workflow and simulations')
    frame = Frame(48, 57, W, PAGE_H-114, leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
    doc.addPageTemplates(PageTemplate(id='guide', frames=[frame], onPage=furniture))
    doc.multiBuild(story)
    print(OUT)

if __name__ == '__main__': build()
