"""Render the reviewed architecture Markdown as a self-contained vector PDF.

Run: backend/.venv/Scripts/python.exe scripts/build_architecture_report.py
No network, provider calls, database writes or application deployment are involved.
"""
from __future__ import annotations

import hashlib
import math
import re
import textwrap
from html import escape
from pathlib import Path

from reportlab import rl_config
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    BaseDocTemplate, Flowable, Frame, NextPageTemplate, PageBreak, PageTemplate,
    Paragraph, Preformatted, Spacer, Table, TableStyle,
)
from reportlab.platypus.tableofcontents import TableOfContents

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'docs/Coastal_Pulse_Technical_Architecture.md'
OUTPUT = SOURCE.with_suffix('.pdf')
PAGE_W, PAGE_H = A4
MARGIN = 45
WIDTH = PAGE_W - 2 * MARGIN
NAVY = colors.HexColor('#102A43')
TEAL = colors.HexColor('#087F8C')
MINT = colors.HexColor('#65E4CC')
INK = colors.HexColor('#243B53')
MUTED = colors.HexColor('#627D98')
PALE = colors.HexColor('#F1F6FA')
LINE = colors.HexColor('#D9E4ED')


def register_fonts():
    families = [
        (Path('C:/Windows/Fonts'), ['segoeui.ttf','segoeuib.ttf','segoeuii.ttf','segoeuiz.ttf','consola.ttf']),
        (Path('/usr/share/fonts/truetype/dejavu'), ['DejaVuSans.ttf','DejaVuSans-Bold.ttf','DejaVuSans-Oblique.ttf','DejaVuSans-BoldOblique.ttf','DejaVuSansMono.ttf']),
        (Path(rl_config.TTFSearchPath[-1]), ['Vera.ttf','VeraBd.ttf','VeraIt.ttf','VeraBI.ttf','Vera.ttf']),
    ]
    for root, files in families:
        if all((root / f).exists() for f in files):
            for name, filename in zip(['Arch','Arch-Bold','Arch-Italic','Arch-BoldItalic','Arch-Mono'],files):
                pdfmetrics.registerFont(TTFont(name,str(root / filename)))
            pdfmetrics.registerFontFamily('Arch',normal='Arch',bold='Arch-Bold',italic='Arch-Italic',boldItalic='Arch-BoldItalic')
            return
    raise RuntimeError('No complete TrueType family found; install Segoe UI or DejaVu Sans.')


register_fonts()
STYLES = {
    'body': ParagraphStyle('ArchitectureBody',fontName='Arch',fontSize=9.5,leading=14.5,textColor=INK,spaceAfter=9),
    'small': ParagraphStyle('ArchitectureSmall',fontName='Arch',fontSize=8,leading=11.6,textColor=MUTED,spaceAfter=8),
    'h1': ParagraphStyle('ArchitectureSection',fontName='Arch-Bold',fontSize=23,leading=29,textColor=NAVY,spaceAfter=16,keepWithNext=True),
    'h2': ParagraphStyle('ArchitectureSubheading',fontName='Arch-Bold',fontSize=12.5,leading=17,textColor=TEAL,spaceBefore=10,spaceAfter=8,keepWithNext=True),
    'cell': ParagraphStyle('ArchitectureCell',fontName='Arch',fontSize=8.35,leading=12.1,textColor=INK,splitLongWords=True),
    'head': ParagraphStyle('ArchitectureCellHead',fontName='Arch-Bold',fontSize=8.3,leading=11.5,textColor=colors.white),
    'code': ParagraphStyle('ArchitectureCode',fontName='Arch-Mono',fontSize=7.3,leading=11,textColor=INK,backColor=PALE,borderPadding=10,spaceBefore=3,spaceAfter=13),
    'bullet': ParagraphStyle('ArchitectureBullet',fontName='Arch',fontSize=9.5,leading=14.5,textColor=INK,leftIndent=13,firstLineIndent=-13,spaceAfter=7),
    'quote': ParagraphStyle('ArchitectureQuote',fontName='Arch',fontSize=10,leading=15,textColor=TEAL,leftIndent=13,borderColor=LINE,borderWidth=.5,borderPadding=10,spaceAfter=12),
}


def inline(text: str) -> str:
    text = escape(text.strip())
    text = re.sub(r'`([^`]+)`',r'<font name="Arch-Mono" size="7.8" color="#264D66">\1</font>',text)
    text = re.sub(r'\*\*([^*]+)\*\*',r'<b>\1</b>',text)
    text = re.sub(r'\[([^]]+)\]\(([^)]+)\)',r'\1',text)
    return text


def paragraph(text, style='body'):
    return Paragraph(inline(text), STYLES[style])


def wrap_label(text, max_width, font='Arch', size=8):
    result=[]
    for explicit in text.split('<br/>'):
        line=''
        for word in explicit.split():
            candidate=(line+' '+word).strip()
            if line and pdfmetrics.stringWidth(candidate,font,size)>max_width:
                result.append(line); line=word
            else: line=candidate
        if line:result.append(line)
    return result


class ArchitectureFigure(Flowable):
    """Render the constrained Mermaid flowchart notation used in the report.

    Mermaid comments carry row layout only; node labels and edges are read from
    the same source as the Markdown, avoiding separate diagram content copies.
    """
    def __init__(self, source):
        super().__init__()
        rows=re.search(r'%% rows: (.+)',source)
        if not rows: raise ValueError('Diagram is missing its print layout')
        self.rows=[row.split(',') for row in rows[1].split(';')]
        self.nodes=dict(re.findall(r'^\s*(\w+)\["(.+)"\]',source,re.M))
        self.edges=re.findall(r'^\s*(\w+)\s+(-->|-\.->)\s+(\w+)\s*$',source,re.M)
        self.title=re.search(r'%% (\w+)',source)[1]
        self.row_step=59 if self.title in ('deployment','delivery') else 68
        self.width=WIDTH
        self.height=len(self.rows)*self.row_step+24

    def draw(self):
        c=self.canv; w=self.width; h=self.height
        c.setFillColor(PALE); c.roundRect(0,0,w,h,12,fill=1,stroke=0)
        positions={}
        for ri,row in enumerate(self.rows):
            inner=w-28; gap=12; bw=(inner-gap*(len(row)-1))/len(row)
            for ci,node in enumerate(row):
                positions[node]=(14+ci*(bw+gap),h-16-ri*self.row_step-46,bw,46)
        c.setLineWidth(1)
        for a,style,b in self.edges:
            x,y,bw,bh=positions[a]; xx,yy,ww,hh=positions[b]
            start=(x+bw/2,y); end=(xx+ww/2,yy+hh)
            if yy>y: start=(x+bw/2,y+bh);end=(xx+ww/2,yy)
            c.setStrokeColor(TEAL if style=='-->' else MUTED)
            c.setDash(3,3) if style!='-->' else c.setDash()
            path=c.beginPath();path.moveTo(*start)
            mid=(start[1]+end[1])/2
            path.lineTo(start[0],mid);path.lineTo(end[0],mid);path.lineTo(*end)
            c.drawPath(path)
            sign=1 if end[1]>start[1] else -1
            c.line(end[0],end[1],end[0]-3,end[1]-sign*4)
            c.line(end[0],end[1],end[0]+3,end[1]-sign*4)
        c.setDash()
        for key,(x,y,bw,bh) in positions.items():
            dark=key in self.rows[0] or key in self.rows[-1]
            c.setFillColor(NAVY if dark else colors.white); c.setStrokeColor(NAVY if dark else LINE)
            c.roundRect(x,y,bw,bh,7,stroke=1,fill=1)
            lines=wrap_label(self.nodes[key],bw-15,'Arch',8)
            if len(lines)>4: raise ValueError(f'Diagram label exceeds node: {key}')
            first=y+bh/2+(len(lines)-1)*5-3
            for i,line in enumerate(lines):
                c.setFillColor(colors.white if dark else INK)
                c.setFont('Arch-Bold' if i==0 else 'Arch',8.2 if i==0 else 7.6)
                c.drawCentredString(x+bw/2,first-i*10,line)


def make_table(lines):
    def cells(line):return [v.strip() for v in line.strip().strip('|').split('|')]
    headers=cells(lines[0]);raw=[cells(line) for line in lines[2:]]
    if any(len(row)!=len(headers) for row in raw):raise ValueError('Invalid Markdown table: '+lines[0])
    cols=len(headers)
    if cols==2: ratios=[.31,.69]
    elif cols==3: ratios=[.28,.40,.32]
    elif cols==4:
        ratios=[.16,.17,.32,.35] if headers[0]=='Persona' else [.49,.17,.17,.17] if 'rate' in headers[0] else [.18,.22,.30,.30]
    else:ratios=[1/cols]*cols
    if headers[0]=='Scenario result':ratios=[.44,.28,.28]
    rows=[[paragraph(v,'head') for v in headers]]+[[paragraph(v,'cell') for v in row] for row in raw]
    t=Table(rows,colWidths=[WIDTH*r for r in ratios],repeatRows=1,hAlign='LEFT',spaceBefore=4,spaceAfter=14,rowSplitRange=(3,-1) if len(rows)>4 else None)
    t.setStyle(TableStyle([
        ('BACKGROUND',(0,0),(-1,0),NAVY),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,PALE]),
        ('VALIGN',(0,0),(-1,-1),'TOP'),('LEFTPADDING',(0,0),(-1,-1),9),('RIGHTPADDING',(0,0),(-1,-1),9),
        ('TOPPADDING',(0,0),(-1,-1),8),('BOTTOMPADDING',(0,0),(-1,-1),8),
        ('LINEBELOW',(0,0),(-1,0),.5,TEAL),('LINEBELOW',(0,1),(-1,-1),.3,LINE),
    ]))
    return t


def body_page(c,doc):
    c.saveState()
    c.setFillColor(TEAL);c.roundRect(MARGIN,PAGE_H-35,5,5,2,fill=1,stroke=0)
    c.setFont('Arch-Bold',8);c.setFillColor(NAVY);c.drawString(MARGIN+12,PAGE_H-36,'COASTAL PULSE')
    c.setFont('Arch',7);c.setFillColor(MUTED);c.drawRightString(PAGE_W-MARGIN,PAGE_H-36,'TECHNICAL ARCHITECTURE / 30 NOV 2026')
    c.setStrokeColor(LINE);c.line(MARGIN,42,PAGE_W-MARGIN,42)
    c.setFont('Arch',7);c.drawString(MARGIN,29,'Synthetic capstone prototype | Architecture baseline 1.0')
    c.setFont('Arch-Bold',8);c.drawRightString(PAGE_W-MARGIN,29,str(doc.page))
    c.restoreState()


def cover(c,doc):
    c.saveState();c.setFillColor(NAVY);c.rect(0,0,PAGE_W,PAGE_H,fill=1,stroke=0)
    c.setStrokeColor(colors.HexColor('#214B63'));c.setLineWidth(.7)
    for i in range(7):c.circle(PAGE_W+20,PAGE_H-145,75+i*38,fill=0,stroke=1)
    c.setFillColor(MINT);c.roundRect(46,PAGE_H-67,28,5,2,fill=1,stroke=0)
    c.setFont('Arch-Bold',9);c.drawString(46,PAGE_H-98,'ENGINEERING REPORT / NOVEMBER 2026')
    c.setFillColor(colors.white);c.setFont('Arch-Bold',54)
    c.drawString(43,PAGE_H-190,'Coastal Pulse')
    c.setFont('Arch',26);c.drawString(46,PAGE_H-240,'Technical Architecture')
    c.drawString(46,PAGE_H-277,'& Engineering Report')
    lead=Paragraph('An assistive export LC pre-check, human review and intraday triage platform.<br/><br/>Architecture, role boundaries, agent execution, grounded assistance, evidence retention and delivery operations.',ParagraphStyle('CoverLead',fontName='Arch',fontSize=12,leading=19,textColor=colors.HexColor('#D2E5EF')))
    _,height=lead.wrap(WIDTH-20,200);lead.drawOn(c,46,PAGE_H-338-height)
    labels=['REACT + FASTAPI','GOVERNED TEXT AI','HUMAN AUTHORITY']
    for i,label in enumerate(labels):
        x=46+i*169;c.setFillColor(colors.HexColor('#1C4056'));c.roundRect(x,222,156,29,7,fill=1,stroke=0)
        c.setFillColor(MINT);c.setFont('Arch-Bold',7.3);c.drawCentredString(x+78,233,label)
    c.setStrokeColor(MINT);c.setLineWidth(1.2);c.line(46,175,PAGE_W-46,175)
    c.setFillColor(colors.white);c.setFont('Arch-Bold',10);c.drawString(46,150,'Coastal Commerce Bank | First-slice capstone')
    c.setFillColor(colors.HexColor('#BAD2E0'));c.setFont('Arch',8.5)
    c.drawString(46,130,'Baseline: 30 November 2026 / Asia-Calcutta')
    c.drawString(46,112,'Inspected local working tree, including uncommitted implementation')
    c.setFont('Arch',7.5);c.drawString(46,64,'Prepared for engineering handoff, teammate explanation and architecture review.')
    c.restoreState()


class ArchitectureDocument(BaseDocTemplate):
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs);self.heading_counter=0

    def afterFlowable(self,flowable):
        if isinstance(flowable,Paragraph) and flowable.style.name=='ArchitectureSection':
            text=flowable.getPlainText();key='section-'+hashlib.sha1(text.encode()).hexdigest()[:12]
            if text=='Read this report': return
            self.canv.bookmarkPage(key);self.canv.addOutlineEntry(text,key,level=0,closed=False)
            self.notify('TOCEntry',(0,text,self.page,key))


def parse_markdown(text):
    lines=text.splitlines();result=[];i=0;first=True
    while i<len(lines):
        line=lines[i]
        if not line.strip() or line=='---':i+=1;continue
        if line.startswith('# '):i+=1;continue
        if line.startswith('## '):
            if not first:result.append(PageBreak())
            first=False;result.append(paragraph(line[3:],'h1'));i+=1;continue
        if first:i+=1;continue
        if line.startswith('### '):result.append(paragraph(line[4:],'h2'));i+=1;continue
        if line.startswith('```'):
            language=line[3:].strip();block=[];i+=1
            while i<len(lines) and not lines[i].startswith('```'):block.append(lines[i]);i+=1
            i+=1
            if language=='mermaid':
                result.append(ArchitectureFigure('\n'.join(block)));result.append(Spacer(1,9))
            else:
                wrapped=[]
                for row in block:wrapped.extend(textwrap.wrap(row,width=102,replace_whitespace=False,drop_whitespace=False) or [''])
                result.append(Preformatted('\n'.join(wrapped),STYLES['code']))
            continue
        if line.startswith('|'):
            block=[]
            while i<len(lines) and lines[i].startswith('|'):block.append(lines[i]);i+=1
            result.append(make_table(block));continue
        if line.startswith('- '):result.append(paragraph('\u2022 '+line[2:],'bullet'));i+=1;continue
        if re.match(r'^\d+\. ',line):result.append(paragraph(line,'bullet'));i+=1;continue
        para=[line];i+=1
        while i<len(lines) and lines[i].strip() and not lines[i].startswith(('#','|','```','- ')) and not re.match(r'^\d+\. ',lines[i]):
            para.append(lines[i]);i+=1
        result.append(paragraph(' '.join(para)))
    return result


def build():
    source=SOURCE.read_text(encoding='utf-8')
    OUTPUT.parent.mkdir(parents=True,exist_ok=True)
    doc=ArchitectureDocument(str(OUTPUT),pagesize=A4,leftMargin=MARGIN,rightMargin=MARGIN,
        topMargin=57,bottomMargin=57,title='Coastal Pulse - Technical Architecture & Engineering Report',
        author='Coastal Pulse Engineering',subject='Current first-slice implementation and trust boundaries',allowSplitting=True)
    frame=Frame(MARGIN,57,WIDTH,PAGE_H-114,leftPadding=0,rightPadding=0,topPadding=0,bottomPadding=0)
    doc.addPageTemplates([PageTemplate(id='Cover',frames=[frame],onPage=cover),PageTemplate(id='Body',frames=[frame],onPage=body_page)])
    toc=TableOfContents();toc.levelStyles=[ParagraphStyle('ArchitectureTOC',fontName='Arch',fontSize=9,leading=14,textColor=INK,leftIndent=0,firstLineIndent=0,spaceBefore=0)]
    toc.dotsMinLevel=0
    story=[Spacer(1,10),NextPageTemplate('Body'),PageBreak(),paragraph('Read this report','h1'),
        paragraph('This report follows the implemented system from business scope through runtime execution, persistence, controls, deployment and verification. Diagram nodes are rendered as vector artwork from the same labels and edges used by the Markdown source.'),
        paragraph('Status language: implemented behavior is distinguished from simulations, targets, scenario assumptions and engineering recommendations. Current local changes are included; the hosted revision is not independently verified.','small'),
        paragraph('Contents','h2'),toc]
    story.append(PageBreak());story.extend(parse_markdown(source))
    doc.multiBuild(story)
    from pypdf import PdfReader
    reader=PdfReader(OUTPUT)
    print(f'Built {OUTPUT.name}: {len(reader.pages)} pages; {OUTPUT.stat().st_size:,} bytes')


if __name__=='__main__':build()
