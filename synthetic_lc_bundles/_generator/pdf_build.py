"""Generic multi-page PDF builder used by every document template.

Each "page" is a dict:
  {
    'banner': (title, subtitle, accent_color) | None,   # draws the top banner
    'blocks': [{'header': str, 'lines': [str, ...]}, ...],
    'seals': [(x, y, label)],
    'sigs': [(x, y, name, role)],
    'white_lines': [str],   # TRUE white-on-white text -- bundle #12 ONLY
    'footer': str,
  }

Writing happens immediately: build_pdf() opens the canvas, draws every page,
and calls canvas.save() straight to `out_path` before returning -- no bytes
are batched in memory across documents.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from reportlab.pdfgen import canvas as _canvas_mod
from pdf_kit import (
    banner, section_header, kv_lines, rule, footer as draw_footer,
    seal, signature, finish, save_pdf, PAGE_W, PAGE_H, TRUE_WHITE,
)


def build_pdf(out_path, pages, default_footer='COASTAL COMMERCE BANK | SYNTHETIC CAPSTONE EVIDENCE - NOT A LIVE TRADE DOCUMENT'):
    c = _canvas_mod.Canvas(str(out_path), pagesize=(PAGE_W, PAGE_H))
    total = len(pages)
    for i, page in enumerate(pages, 1):
        y = PAGE_H - 92
        if page.get('banner'):
            title, subtitle, accent = page['banner']
            banner(c, title, subtitle, accent)
        for block in page.get('blocks', []):
            if block.get('header'):
                y = section_header(c, y, block['header'])
            y = kv_lines(c, y, block['lines'])
            y -= 8
        for (x, sy, label) in page.get('seals', []):
            seal(c, x, sy, label)
        for (x, sy, name, role) in page.get('sigs', []):
            signature(c, x, sy, name, role)
        for text in page.get('white_lines', []):
            c.setFillColor(TRUE_WHITE)
            c.setFont('Helvetica', 9)
            c.drawString(60, y, text)
            y -= 14
        rule(c, 56)
        draw_footer(c, page.get('footer', default_footer), i, total)
        finish(c)
    save_pdf(c, out_path)
