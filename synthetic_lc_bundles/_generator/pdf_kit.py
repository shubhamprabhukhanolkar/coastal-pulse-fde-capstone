"""Shared ReportLab drawing helpers for synthetic LC bundle PDFs.

Every text element is drawn with canvas.drawString (never reportlab.platypus
Paragraph), so pdfplumber always extracts each field as exactly one
unwrapped physical line -- required by IntakeSandboxGate/field() parsing.

Color rule: IntakeSandboxGate flags hidden text when a character's fill
color has every channel >= 0.95 (grayscale/RGB) or every CMYK channel
<= 0.05. NAVY_BANNER_INK (0.918, 0.949, 1.0) deliberately keeps one channel
(0.918) below that 0.95 threshold so legitimate bundles #01-#11 never trip
the white-text security heuristic. Only the adversarial generator for
bundle #12 uses true (1, 1, 1) white-on-white text.
"""
import io
from reportlab.pdfgen import canvas
from reportlab.lib.colors import Color

PAGE_W, PAGE_H = 595, 842

NAVY = Color(0.06, 0.09, 0.17)
SLATE = Color(0.12, 0.16, 0.26)
ICE_BLUE = Color(0.918, 0.949, 1.0)      # safe "white-looking" ink on dark banners
DEEP_NAVY_INK = Color(0.06, 0.09, 0.17)
SOFT_HEADER_BG = Color(0.87, 0.91, 0.98)  # #DBEAFE-ish
LINE_GREY = Color(0.55, 0.58, 0.64)
GOLD = Color(0.70, 0.55, 0.12)
TRUE_WHITE = Color(1.0, 1.0, 1.0)         # reserved for bundle #12 only


def new_canvas(buffer):
    return canvas.Canvas(buffer, pagesize=(PAGE_W, PAGE_H))


def banner(c, title, subtitle, accent=NAVY):
    c.setFillColor(accent)
    c.rect(0, PAGE_H - 70, PAGE_W, 70, stroke=0, fill=1)
    c.setFillColor(ICE_BLUE)
    c.setFont('Helvetica-Bold', 18)
    c.drawString(40, PAGE_H - 34, title)
    c.setFont('Helvetica', 10)
    c.drawString(40, PAGE_H - 52, subtitle)


def section_header(c, y, text, accent=NAVY):
    c.setFillColor(SOFT_HEADER_BG)
    c.rect(40, y - 4, PAGE_W - 80, 18, stroke=0, fill=1)
    c.setFillColor(DEEP_NAVY_INK)
    c.setFont('Helvetica-Bold', 10)
    c.drawString(46, y, text)
    return y - 24


def kv_lines(c, y, lines, leading=15, font='Helvetica', size=9.3, x=44, color=DEEP_NAVY_INK):
    """Draw each string in `lines` as its own unwrapped physical line."""
    c.setFillColor(color)
    c.setFont(font, size)
    for text in lines:
        c.drawString(x, y, text)
        y -= leading
    return y


def rule(c, y, color=LINE_GREY):
    c.setStrokeColor(color)
    c.setLineWidth(0.6)
    c.line(40, y, PAGE_W - 40, y)


def footer(c, text, page_no, total_pages):
    c.setFillColor(LINE_GREY)
    c.setFont('Helvetica', 7.5)
    c.drawString(40, 28, text)
    c.drawRightString(PAGE_W - 40, 28, f'PAGE {page_no} OF {total_pages}')


def seal(c, x, y, label, color=GOLD):
    c.saveState()
    c.setStrokeColor(color)
    c.setLineWidth(1.4)
    c.circle(x, y, 32, stroke=1, fill=0)
    c.circle(x, y, 27, stroke=1, fill=0)
    c.setFillColor(color)
    c.setFont('Helvetica-Bold', 6.2)
    c.drawCentredString(x, y + 3, label[:20])
    c.drawCentredString(x, y - 6, label[20:40])
    c.restoreState()


def signature(c, x, y, name, role):
    c.saveState()
    c.setStrokeColor(DEEP_NAVY_INK)
    c.setLineWidth(0.8)
    c.line(x, y, x + 170, y)
    c.setFont('Helvetica-Oblique', 11)
    c.setFillColor(DEEP_NAVY_INK)
    c.drawString(x + 6, y + 4, name)
    c.setFont('Helvetica', 8)
    c.drawString(x, y - 11, role)
    c.restoreState()


def finish(c):
    c.showPage()


def save_pdf(c, path):
    c.save()
