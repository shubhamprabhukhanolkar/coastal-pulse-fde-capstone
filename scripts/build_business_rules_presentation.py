"""Build a compact, three-page deterministic-rules presentation. No app changes."""
from pathlib import Path
from datetime import date, timedelta

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
from pypdf import PdfReader
import build_architecture_report as design

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / 'docs/Coastal_Pulse_Deterministic_Business_Rules.pdf'
W, H = landscape(A4)
WIDTH = W - 72
NAVY, TEAL, PALE, LINE = design.NAVY, design.TEAL, design.PALE, design.LINE
RED = colors.HexColor('#BE3652')
AMBER = colors.HexColor('#A9670C')
BLUE = colors.HexColor('#2358A6')
S = {
    'title': ParagraphStyle('RulesTitle', fontName='Arch-Bold', fontSize=25, leading=30, textColor=NAVY, spaceAfter=7),
    'lead': ParagraphStyle('RulesLead', fontName='Arch', fontSize=10.5, leading=15, textColor=design.INK, spaceAfter=10),
    'sub': ParagraphStyle('RulesSub', fontName='Arch-Bold', fontSize=12, leading=16, textColor=TEAL, spaceBefore=8, spaceAfter=7),
    'cell': ParagraphStyle('RulesCell', fontName='Arch', fontSize=9.4, leading=12.7, textColor=design.INK),
    'head': ParagraphStyle('RulesHead', fontName='Arch-Bold', fontSize=9, leading=12, textColor=colors.white),
    'small': ParagraphStyle('RulesSmall', fontName='Arch', fontSize=8.6, leading=12, textColor=design.MUTED, spaceAfter=5),
}


def p(text, style='cell'):
    return Paragraph(text, S[style])


def grid(headers, rows, widths):
    data = [[p(h, 'head') for h in headers]] + [[p(value) for value in row] for row in rows]
    t = Table(data, colWidths=widths, repeatRows=1, hAlign='LEFT')
    t.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), NAVY), ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, PALE]),
        ('GRID', (0, 0), (-1, -1), .35, LINE),
        ('LEFTPADDING', (0, 0), (-1, -1), 11), ('RIGHTPADDING', (0, 0), (-1, -1), 11),
        ('TOPPADDING', (0, 0), (-1, -1), 10), ('BOTTOMPADDING', (0, 0), (-1, -1), 10),
    ]))
    return t


def label(text, colour):
    return f'<font color="{colour.hexval()}"><b>{text}</b></font>'


def banner(title, text, tint=PALE):
    t = Table([[p(title, 'sub')], [p(text, 'small')]], colWidths=[WIDTH])
    t.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), tint), ('BOX', (0, 0), (-1, -1), .5, LINE),
        ('LEFTPADDING', (0, 0), (-1, -1), 12), ('RIGHTPADDING', (0, 0), (-1, -1), 12),
        ('TOPPADDING', (0, 0), (-1, 0), 7), ('BOTTOMPADDING', (0, -1), (-1, -1), 10),
    ]))
    return t


def frame(c, doc):
    c.saveState()
    c.setFillColor(NAVY); c.rect(0, H-39, W, 39, fill=1, stroke=0)
    c.setFillColor(design.MINT); c.roundRect(36, H-25, 5, 5, 2, fill=1, stroke=0)
    c.setFont('Arch-Bold', 9); c.setFillColor(colors.white)
    c.drawString(49, H-25, 'COASTAL PULSE / RULES THAT RUN IN CODE')
    c.setFont('Arch', 8); c.drawRightString(W-36, H-25, 'PRESENTATION EDITION · 2 DECEMBER 2026')
    c.setStrokeColor(LINE); c.line(36, 30, W-36, 30)
    c.setFont('Arch', 7.5); c.setFillColor(design.MUTED)
    c.drawString(36, 17, 'First-slice prototype · Fixed checks support review; humans retain the final decision')
    c.setFont('Arch-Bold', 8); c.drawRightString(W-36, 17, f'{doc.page} / 3')
    c.restoreState()


def build():
    FLAG = label('POTENTIAL FINDING', RED)
    MANUAL = label('MANUAL VERIFICATION', AMBER)
    core = [
        ('<b>01 · Shipment date</b>', 'On-board date must not be later than the LC latest permitted shipment date.', FLAG + '<br/>Late shipment.'),
        ('<b>02 · Presentation deadline</b>', 'Presentation must be on or before the earlier of LC expiry or shipment date plus the permitted period. Default period: <b>21 calendar days</b>.', FLAG + '<br/>Outside period or expiry.'),
        ('<b>03 · Available credit</b>', 'The invoice and draft amounts must each be within the LC available amount.', FLAG + '<br/>Amount exceeds available credit.'),
        ('<b>04 · Currency</b>', 'Invoice and draft currencies must match the LC currency.', FLAG + '<br/>Currency differs.'),
        ('<b>05 · Invoice vs. draft</b>', 'Invoice and draft totals and currencies must agree with each other.', FLAG + '<br/>Cross-document inconsistency.'),
        ('<b>06 · Valid source values</b>', 'Dates must be readable. Amounts must be valid, finite and non-negative.', MANUAL + '<br/>Record an evidence gap.'),
    ]
    story = [p('Exact checks. Traceable results.', 'title'),
        p('<b>Deterministic</b> means fixed if/then rules: the same inputs produce the same result, without an LLM deciding the check.', 'lead'),
        grid(['Document rule', 'What the code checks', 'If the check fails'], core, [170, 380, WIDTH-550]), Spacer(1, 11)]

    shipment = date(2026, 11, 10)
    period_end = shipment + timedelta(days=21)
    assert period_end == date(2026, 12, 1)
    story.append(banner('Deadline example — the earlier date wins',
        '<b>Shipment:</b> 10 Nov 2026 &nbsp; → &nbsp; <b>+21 calendar days:</b> 1 Dec 2026 &nbsp; | &nbsp; <b>LC expiry:</b> 25 Nov 2026<br/>'
        '<b>Effective presentation deadline: 25 Nov 2026.</b> Presentation on that date is within this date check; a later date is flagged. Illustrative example.'))

    story += [PageBreak(), p('Evidence first. Then choose the queue.', 'title'),
        p('Local structured checks supplement AI interpretation. Fixed routing gates determine where the case needs attention.', 'lead'),
        grid(['Additional check', 'Rule and result'], [
            ('<b>Endorsement / signature</b>', 'Local checks recognize explicit values such as missing, unsigned, signed or endorsed. Required B/L endorsement follows the LC snapshot; the local check also checks the Certificate of Origin signature. Absent or unrecognized evidence needs verification.'),
            ('<b>Invoice vs. packing list</b>', 'Compare extracted weight and unit values. Differences create potential cross-document findings; these structured checks do not replace semantic review.'),
            ('<b>Source evidence</b>', 'A finding needs an exact quotation, an appropriate document/field and required counterpart evidence. Unsupported findings are withheld and can create manual-review gaps.'),
            ('<b>Fast-track scope</b>', 'Requires the seven supported document types, an eligible digital channel and a single currency matching the LC. Unsupported scope goes to manual review.'),
        ], [173, WIDTH-173]),
        p('Triage priority — evaluated in this order', 'sub'),
        grid(['Priority / lane', 'Decision rule'], [
            (label('1 · SANCTIONS LOCKED', RED), 'A potential hit from independent local screening locks the case for Financial Crime review.'),
            (label('2 · STANDARD MANUAL', AMBER), 'Otherwise: unsupported scope, evidence gaps or a budget hold require manual handling.'),
            (label('3 · CITED PRE-CHECK', BLUE), 'Otherwise: retained supported findings go to cited human review.'),
            (label('4 · FAST-TRACK READY', TEAL), 'Otherwise: complete scoped checks with no retained Top-5 flags enter the fast-track lane.'),
        ], [200, WIDTH-200]), Spacer(1, 7),
        p('<b>Before triage:</b> unsafe PDFs can be rejected as SECURITY_BLOCKED at intake. <b>Fast-track ready is a queue status, not an AI approval.</b> Sanctions screening is a local simulator in this prototype.', 'small')]

    story += [PageBreak(), p('Human gates. Controlled spending.', 'title'),
        p('These workflow rules protect accountability and make processing costs and access predictable.', 'lead'),
        grid(['Control', 'What the project enforces'], [
            ('<b>Qualified human attestation</b>', 'Requires a qualified CHECKER, the same review owner, at least <b>180 credited active-review seconds</b>, no pending findings and an eligible lane. Sanctions, security, manual and pending lanes cannot use normal attestation.'),
            ('<b>Reasoned dismissal</b>', 'A dismissed finding needs a substantive reason of at least <b>10 characters</b>. The review action is archived.'),
            ('<b>Sealed review</b>', 'Once attested, normal review controls cannot edit the sealed review.'),
            ('<b>QA selection</b>', 'A stable hash selects approximately <b>5%</b> for QA. A current review plus four prior reviews at or below <b>185 seconds</b> also triggers a QA flag. Selection is not proof that QA has been completed.'),
            ('<b>Per-case cost protection</b>', 'Before case-linked model calls, the gateway checks recorded/reserved spend, the configured <b>INR 12</b> side allocation and conservative allowance for further attempts against the <b>INR 85</b> cap. Insufficient headroom returns a budget hold.'),
            ('<b>Role and centre access</b>', 'Backend role checks and signed centre-entitlement checks restrict protected actions and case access. A different browser URL does not grant permission.'),
        ], [190, WIDTH-190]), Spacer(1, 12),
        banner('What to say in the presentation',
            '“We use fixed code for exact checks and workflow boundaries, and AI for language interpretation. The system raises evidence-backed findings and routes work; a qualified human retains responsibility.”'), Spacer(1, 8),
        p('Scope: these are the prototype’s implemented checks, not exhaustive UCP/ISBP validation. The INR 12 is a configured infrastructure allocation, not a measured bill. Primary code: rules.py, extractor.py, critic.py, orchestrator.py, main.py, auth.py and llm_router.py.', 'small')]

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    doc = SimpleDocTemplate(str(OUTPUT), pagesize=(W, H), leftMargin=36, rightMargin=36,
        topMargin=55, bottomMargin=39, title='Coastal Pulse - Deterministic Business Rules',
        author='Coastal Pulse', subject='Presentation of implemented document checks, routing and human/cost controls')
    doc.build(story, onFirstPage=frame, onLaterPages=frame)
    reader = PdfReader(OUTPUT)
    assert len(reader.pages) == 3, f'Expected 3 pages, got {len(reader.pages)}'
    text = ' '.join(' '.join(page.extract_text().split()) for page in reader.pages)
    for term in ('21 calendar days', '180 credited', 'INR 85', '25 Nov 2026', 'SANCTIONS LOCKED'):
        assert term in text, term
    print(f'Created {OUTPUT.name}: 3 pages, {OUTPUT.stat().st_size:,} bytes')


if __name__ == '__main__':
    build()
