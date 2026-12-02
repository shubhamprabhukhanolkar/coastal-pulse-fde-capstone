"""Build a concise five-page presentation: pipeline, critics and interview-to-feature rationale."""
from pathlib import Path
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
from pypdf import PdfReader
import build_architecture_report as design

ROOT=Path(__file__).resolve().parents[1]
OUTPUT=ROOT/'docs/Coastal_Pulse_Case_Pipeline_Presentation.pdf'
W,H=landscape(A4); WIDTH=W-64
body=ParagraphStyle('SpeakerBody',fontName='Arch',fontSize=10.5,leading=15,textColor=design.INK,spaceAfter=9)
cell=ParagraphStyle('SpeakerCell',parent=body,fontSize=9.2,leading=12.4,spaceAfter=0)
head=ParagraphStyle('SpeakerHead',parent=cell,fontName='Arch-Bold',textColor=colors.white)
title=ParagraphStyle('SpeakerTitle',parent=body,fontName='Arch-Bold',fontSize=22,leading=28,textColor=design.NAVY,spaceAfter=9)
sub=ParagraphStyle('SpeakerSub',parent=body,fontName='Arch-Bold',fontSize=13,leading=17,textColor=design.TEAL,spaceBefore=6,spaceAfter=6)
small=ParagraphStyle('SpeakerSmall',parent=body,fontSize=8.7,leading=12,textColor=design.MUTED,spaceAfter=6)
def p(text,style=body):return Paragraph(text,style)
rows=[
 ('Supervisor / Orchestrator','Coordinates the processing sequence and passes information between stages. Collects findings, evidence gaps and progress, then coordinates routing and archiving.','Running: coordinating. Done: execution finished. Blocked: execution interrupted.','No agentic work; programmed coordination.'),
 ('PDF Safety Gate','Checks whether PDFs are suitable and safe to process. Extracts searchable text and records hashes connecting the evidence to the original files.','Running: scanning. Done: indexed. Blocked: unsafe or unsupported document.','No agentic work.'),
 ('Cited Field Extraction','Uses AI to extract amounts, dates, parties and other required fields. Each field needs supporting source text; failed validation can trigger one corrective attempt.','Running: extracting. Retry: correcting. Done: validated. Blocked: unresolved gaps.','AI extraction and correction.'),
 ('Dates & Amount Rules','Compares shipment dates, presentation deadlines, amounts and currencies against LC terms. Exact calculations produce discrepancy flags or identify missing information.','Running: checking. Done: checks completed, possibly with flags or gaps.','No agentic work.'),
 ('Independent Sanctions','Screens parties, vessels and ports independently of AI interpretation. The prototype uses a local simulator; potential hits require Financial Crime review.','Running: screening. Done: screening returned a result. A hit locks the case lane.','No agentic work.'),
 ('Semantic Comparison','Uses AI to compare goods meaning, endorsements and consistency across documents. Proposes potential discrepancies supported by quotations.','Running: comparing. Done: completed. Blocked: incomplete analysis or unsupported evidence.','AI interpretation and comparison.'),
 ('Independent AI Critic','Separately reviews eligible AI findings. Challenges whether the evidence supports a meaningful discrepancy.','Running: reviewing. Done: review returned. Blocked: unavailable. Skipped: no eligible candidates.','AI critique and reasoning.'),
 ('Mandatory Source Critic','Uses code to verify quotations, references and supported finding categories. Findings that fail validation are withheld.','Running: validating. Done: validation finished, even with rejected findings.','No agentic work; code validates evidence.'),
 ('Evidence-led Triage','Combines findings, screening results and evidence gaps to choose the next queue. Directs cases to fast-track, cited review, manual review or sanctions hold.','Running: routing. Done: lane assigned, including a hold or manual lane.','No agentic work.'),
 ('Signed Execution Archive','Saves signed evidence, findings, costs and processing records. Allows reviewers to reconstruct what the system checked and produced.','Running: saving. Done: archived. Blocked: interrupted or failed execution.','No agentic work.'),
 ('Human Handoff','Identifies the appropriate human reviewer. The executive demonstration stops here and does not approve or attest the source customer case.','Shows the review destination; this is not an agent execution state.','No agentic work; human judgment.'),
]
def block_table(items):
 data=[[p(x,head) for x in ('Block','Function / speaking lines','States and meaning','Agentic work')]]
 data += [[p('<b>'+r[0]+'</b>',cell),*[p(x,cell) for x in r[1:]]] for r in items]
 t=Table(data,colWidths=[112,300,230,WIDTH-642],repeatRows=1,hAlign='LEFT')
 t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),design.NAVY),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,design.PALE]),('GRID',(0,0),(-1,-1),.4,design.LINE),('VALIGN',(0,0),(-1,-1),'TOP'),('LEFTPADDING',(0,0),(-1,-1),9),('RIGHTPADDING',(0,0),(-1,-1),9),('TOPPADDING',(0,0),(-1,-1),9),('BOTTOMPADDING',(0,0),(-1,-1),9)]))
 return t
story=[p('Case Pipeline — intake and checks',title),p('Presentation table · Functions, execution states and agentic work',small),Spacer(1,6),block_table(rows[:5]),Spacer(1,12),p('<b>Common states:</b> Waiting = not started; Running = working; Retry = another attempt; Skipped = unnecessary or not reached; Blocked = cannot complete. <b>Done means the step finished, not that the case is approved.</b>',small),PageBreak(),
 p('Case Pipeline — reasoning and handoff',title),p('AI proposes evidence-backed findings. Programmed controls and qualified human authority remain in place.',small),Spacer(1,6),block_table(rows[5:]),Spacer(1,10),p('<b>Triage means sorting and prioritizing.</b> A locked or manual case can still have a completed routing step. Security rejection happens earlier at intake.',small),PageBreak(),
 p('One orchestrator. Two different critics.',title),
 p('The orchestrator runs the defined sequence when the user presses Run. It passes outputs between stages and coordinates exact rules and screening together. It does not invent a plan or decide which safety checks to skip.'),
 p('Independent AI Critic — does the finding make sense?',sub),
 p('<b>When:</b> after semantic comparison produces eligible candidates that pass initial source checks. <b>How:</b> a separate AI call reviews each claim against the LC terms and evidence, then returns a supported/rejected decision with a reason.'),
 p('<b>States:</b> Running = reviewing; Done = a usable review returned, even if it rejected every finding; Blocked = no usable review; Skipped = no eligible candidates. Skipped can follow either a clean comparison or an upstream problem.'),
 p('<b>Agentic work:</b> AI critique and reasoning. The separate review call may use the same model as the proposer.'),
 p('Mandatory Source Critic — does the evidence pass our checks?',sub),
 p('<b>When:</b> its validation code is reused before AI criticism, then runs again over the merged findings before triage. <b>How:</b> code checks exact quotations, document/page/line references, supported categories and required counterpart evidence. It returns validated findings or rejection reasons.'),
 p('<b>States:</b> Running = validating; Done = validation finished, including rejections. Rejecting a finding does not normally make this block Blocked; withholding unsupported evidence is a valid result.'),
 p('<b>Agentic work:</b> No agentic work. These are programmed checks, despite the Agent name.'),
 p('<b>Combined effect:</b> the AI critic checks meaning; the source critic checks evidence. Unsupported findings are withheld, and resulting evidence gaps prevent normal fast-track routing. Neither critic approves the case; the qualified human retains that responsibility.',small)]

# Interview observations are paraphrased; prototype features are design responses.
INTERVIEW_SOURCE = 'Source: Coastal Commerce Bank - Lead FDE Capstone.pdf, Part III interviews, pp. 20-37. Page references use PDF page numbers.'
executive_rows = [
 ('COO<br/><font size="8">pp. 29-30</font>',
  'Digital PDFs arriving after 2 pm waited until the next morning. Manual allocation happened only once daily, and the digital cut-off was a habit rather than a regulatory requirement.',
  'Intraday Triage Queue, digital-hold-waived status, fast-track/cited/manual lanes and assignee controls in the Centre 1 prototype.',
  'Reduce idle queue time instead of only trying to make document reading faster.'),
 ('CFO<br/><font size="8">pp. 30-32</font>',
  'Rejected savings claims that ignored recurring AI costs or assumed staff cuts. Wanted bounded unit costs, a Half-Right scenario and commercial upside separated from operational payback.',
  'CFO cost ledger, per-agent running/final costs, INR 85 cap, allocated unit costs, Base/Half-Right ROI and separate exporter/risk proxies.',
  'Show what processing costs and whether the value case survives lower benefits. Discrepancy-cost metrics extend this cost-visibility need; they are not a quoted interview request.'),
 ('CRO<br/><font size="8">pp. 32-33</font>',
  'Payment-affecting AI needs formal MRM scrutiny. Required reconstructable prompts/models/citations, active human oversight, drift evidence and blind QA.',
  'Assistive-only findings, CRO read-only case audit, prompt governance, dismissal metrics, 50-PDF diagnostic evaluation, QA flags and signed audit records.',
  'Keep accountability with humans and make errors reviewable. Diagnostic evaluation is not proof of live-model quality or MRM approval.'),
 ('CIO<br/><font size="8">pp. 33-35</font>',
  'The vendor exposes a Read API; UI write-bots had failed during upgrades. The next upgrade was five months away, scans were unreliable and access was centre-scoped.',
  'A separate sidecar portal using demo LC snapshots, digital-PDF scope and backend centre-entitlement checks. No Trade Platform UI or SWIFT writes.',
  'Fit the existing estate and avoid waiting for a vendor upgrade. Demo snapshots represent the Read API; this is not live bank integration.'),
 ('CISO<br/><font size="8">pp. 35-37</font>',
  'Externally authored PDFs could contain hidden prompt injection. Required text-only approved access, a 20 MB limit, independent screening and synthetic test data.',
  'PDF safety gate, untrusted-text wrappers, hidden/active-content rejection, text-only gateway, payload limits, synthetic bundles and adversarial PDF evaluation.',
  'Reduce the effect of malicious documents. The India-only production requirement is documented; the prototype does not certify external-provider residency.'),
]
frontline_rows = [
 ('Rohan Mehta<br/>Head of Trade Finance<br/><font size="8">pp. 20-21</font>',
  'Exporters moved 18% of volume across two relationships after slow handling and Day-4 discrepancy notices. Standard digital files waited behind complex paper bundles.',
  'Assistive Top-5 pre-check, fast-track routing and queue/SLA visibility rather than autonomous Comply/Discrepant decisions.',
  'Address exporter waiting time and earlier discovery of fixable issues. One-day turnaround remains a pilot goal, not a measured outcome of this demo.'),
 ('Senior CDCS Checker<br/><font size="8">pp. 22-23</font>',
  'Most elapsed time was queue waiting. The ignored 2023 auto-check raised harmless differences and showed no page/line evidence; the checker still carried the signature risk.',
  'Source-linked findings, original PDF/LC comparison, semantic and source critics, harmless-noise filtering, AI-issue feedback and suppressed legacy panel.',
  'Make suggestions verifiable and reduce alert fatigue. The two-critic design is our engineering response to this trust problem, not a verbatim stakeholder specification.'),
 ('Head of Compliance &amp; Sanctions<br/><font size="8">pp. 23-25</font>',
  'Screening started late and analysts lacked source context. Even likely false-positive hits could never be cleared automatically.',
  'Independent intake-time party/vessel/port screening, source-linked entity context, SANCTIONS_LOCKED routing and Financial Crime handoff.',
  'Surface screening issues early while preserving human clearance. The prototype uses a local screening simulator, not a live watch-list service.'),
 ('Exporter RM Lead<br/><font size="8">pp. 25-27</font>',
  'Exporters received fixable issues near expiry; RMs repeatedly chased status. Early checker-confirmed warnings helped, but unverified AI alerts could cause unnecessary re-issuance.',
  'Queue/lane visibility and a checker-approved early RM alert draft containing confirmed findings, citations and LC expiry. Copy-only, with no automated exporter email.',
  'Support earlier correction without sending unverified claims. Actual cure-time and retention benefits still need pilot measurement.'),
 ('Operational Risk Lead<br/><font size="8">pp. 27-28</font>',
  'Three missed Top-5 discrepancies created INR 6.4 crore exposure during month-end rush. A green AI approval badge would encourage rubber-stamping.',
  'No AI legal verdict, confirm/dismiss review, a 180-second active-review gate, CDCS attestation, 5% QA selection flags and signed reconstruction evidence.',
  'Reduce automation bias and preserve human accountability. The interview called for review-time monitoring; 180 seconds is an implementation setting.'),
]
def interview_table(items):
 data=[[p(label,head) for label in ('Interview persona / source','What the interview revealed','Feature we implemented','Why this feature follows')]]
 data += [[p('<b>'+row[0]+'</b>',cell),*[p(value,cell) for value in row[1:]]] for row in items]
 t=Table(data,colWidths=[115,213,245,WIDTH-573],repeatRows=1,hAlign='LEFT')
 t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),design.NAVY),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,design.PALE]),('GRID',(0,0),(-1,-1),.4,design.LINE),('VALIGN',(0,0),(-1,-1),'TOP'),('LEFTPADDING',(0,0),(-1,-1),8),('RIGHTPADDING',(0,0),(-1,-1),8),('TOPPADDING',(0,0),(-1,-1),9),('BOTTOMPADDING',(0,0),(-1,-1),9)]))
 return t
story += [PageBreak(),p('From executive interviews to portal features',title),
 p('Interview findings are paraphrased. Features below are our design responses to those findings, not verbatim requests.',small),
 Spacer(1,5),interview_table(executive_rows),Spacer(1,9),p(INTERVIEW_SOURCE,small),
 PageBreak(),p('From frontline interviews to portal features',title),
 p('The first slice tackles queue delay and cited pre-checks while preserving human responsibility. All 10 interview personas are covered across these two slides.',small),
 Spacer(1,5),interview_table(frontline_rows),Spacer(1,9),p(INTERVIEW_SOURCE,small)]

def footer(c,doc):
 c.setFillColor(design.MUTED);c.setFont('Arch',7.5);c.drawString(32,17,'COASTAL PULSE | Presentation notes | 2 December 2026');c.drawRightString(W-32,17,f'{doc.page} / 5')
doc=SimpleDocTemplate(str(OUTPUT),pagesize=(W,H),leftMargin=32,rightMargin=32,topMargin=27,bottomMargin=32,title='Coastal Pulse - Case Pipeline Presentation',author='Coastal Pulse')
doc.build(story,onFirstPage=footer,onLaterPages=footer)
r=PdfReader(OUTPUT);assert len(r.pages)==5,f'Expected 5 presentation pages, got {len(r.pages)}'
text=' '.join(' '.join(pg.extract_text().split()) for pg in r.pages)
assert 'One orchestrator. Two different critics.' in text
assert text.count('No agentic work')>=8
print(f'Created {OUTPUT.name}: 5 pages, {OUTPUT.stat().st_size:,} bytes')
