"""Build the separate technology-stack explanation using the report design system.

Run from repository root:
    backend/.venv/Scripts/python.exe scripts/build_technology_stack_report.py
"""
from pathlib import Path
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Frame, NextPageTemplate, PageBreak, PageTemplate, Paragraph, Spacer
from reportlab.platypus.tableofcontents import TableOfContents
import build_architecture_report as design

ROOT=Path(__file__).resolve().parents[1]
SOURCE=ROOT/'docs/Coastal_Pulse_Technology_Stack.md'
OUTPUT=SOURCE.with_suffix('.pdf')


def body_page(c,doc):
    c.saveState()
    c.setFillColor(design.TEAL);c.roundRect(design.MARGIN,design.PAGE_H-35,5,5,2,fill=1,stroke=0)
    c.setFont('Arch-Bold',8);c.setFillColor(design.NAVY);c.drawString(design.MARGIN+12,design.PAGE_H-36,'COASTAL PULSE')
    c.setFont('Arch',7);c.setFillColor(design.MUTED);c.drawRightString(design.PAGE_W-design.MARGIN,design.PAGE_H-36,'TECHNOLOGY STACK / 30 NOV 2026')
    c.setStrokeColor(design.LINE);c.line(design.MARGIN,42,design.PAGE_W-design.MARGIN,42)
    c.setFont('Arch',7);c.drawString(design.MARGIN,29,'Component roles, runtime flows and engineering tradeoffs | Version 1.0')
    c.setFont('Arch-Bold',8);c.drawRightString(design.PAGE_W-design.MARGIN,29,str(doc.page))
    c.restoreState()


def cover(c,doc):
    c.saveState();w,h=design.PAGE_W,design.PAGE_H
    c.setFillColor(design.NAVY);c.rect(0,0,w,h,fill=1,stroke=0)
    # A stack motif, rendered as vector lines rather than a raster illustration.
    c.setStrokeColor(colors.HexColor('#275368'));c.setLineWidth(.8)
    for i in range(6):
        x=420-i*12;y=h-115-i*28
        path=c.beginPath();path.moveTo(x,y);path.lineTo(x+130,y+32);path.lineTo(x+245,y);path.lineTo(x+115,y-32);path.close()
        c.drawPath(path,fill=0,stroke=1)
    c.setFillColor(design.MINT);c.roundRect(46,h-67,28,5,2,fill=1,stroke=0)
    c.setFont('Arch-Bold',9);c.drawString(46,h-98,'TECHNOLOGY EXPLAINER / NOVEMBER 2026')
    c.setFillColor(colors.white);c.setFont('Arch-Bold',53);c.drawString(43,h-190,'Coastal Pulse')
    c.setFont('Arch',30);c.drawString(46,h-244,'Technology Stack')
    c.drawString(46,h-284,'Explained')
    lead=Paragraph('What each technology does.<br/>How the layers work together.<br/>Where the implementation boundaries are.<br/><br/>A detailed companion for engineering onboarding, capstone presentation and teammate discussion.',ParagraphStyle('StackCoverLead',fontName='Arch',fontSize=12,leading=20,textColor=colors.HexColor('#D2E5EF')))
    _,height=lead.wrap(design.WIDTH-20,220);lead.drawOn(c,46,h-338-height)
    for i,label in enumerate(['BROWSER + API','DATA + DOCUMENTS','AI + DELIVERY']):
        x=46+i*169;c.setFillColor(colors.HexColor('#1C4056'));c.roundRect(x,222,156,29,7,fill=1,stroke=0)
        c.setFillColor(design.MINT);c.setFont('Arch-Bold',7.8);c.drawCentredString(x+78,233,label)
    c.setStrokeColor(design.MINT);c.setLineWidth(1.2);c.line(46,175,w-46,175)
    c.setFillColor(colors.white);c.setFont('Arch-Bold',10);c.drawString(46,150,'Coastal Commerce Bank | First-slice capstone')
    c.setFillColor(colors.HexColor('#BAD2E0'));c.setFont('Arch',8.5)
    c.drawString(46,130,'Baseline: 30 November 2026 / Asia-Calcutta')
    c.drawString(46,112,'Based on the current repository, including local uncommitted changes')
    c.setFont('Arch',7.5);c.drawString(46,64,'Companion to the Technical Architecture & Engineering Report.')
    c.restoreState()


def build():
    doc=design.ArchitectureDocument(str(OUTPUT),pagesize=design.A4,leftMargin=design.MARGIN,rightMargin=design.MARGIN,
        topMargin=57,bottomMargin=57,title='Coastal Pulse - Technology Stack Explained',author='Coastal Pulse Engineering',
        subject='Detailed technology roles, interactions, examples and tradeoffs',allowSplitting=True)
    frame=Frame(design.MARGIN,57,design.WIDTH,design.PAGE_H-114,leftPadding=0,rightPadding=0,topPadding=0,bottomPadding=0)
    doc.addPageTemplates([PageTemplate(id='Cover',frames=[frame],onPage=cover),PageTemplate(id='Body',frames=[frame],onPage=body_page)])
    toc=TableOfContents();toc.levelStyles=[ParagraphStyle('StackTOC',fontName='Arch',fontSize=8.8,leading=13.3,textColor=design.INK,leftIndent=0,firstLineIndent=0,spaceBefore=0)];toc.dotsMinLevel=0
    story=[Spacer(1,10),NextPageTemplate('Body'),PageBreak(),design.paragraph('Read this report','h1'),
        design.paragraph('This standalone companion explains the technology stack rather than repeating the architecture inventory. Each section connects a technology concept to its actual use in Coastal Pulse.'),
        design.paragraph('The architecture report explains the system structure. This report explains the tools underneath it: their responsibilities, interactions, practical examples and limits.','small'),
        design.paragraph('Contents','h2'),toc,PageBreak()]
    story.extend(design.parse_markdown(SOURCE.read_text(encoding='utf-8')))
    doc.multiBuild(story)
    from pypdf import PdfReader
    print(f'Built {OUTPUT.name}: {len(PdfReader(OUTPUT).pages)} pages; {OUTPUT.stat().st_size:,} bytes')


if __name__=='__main__':build()
