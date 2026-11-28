import hashlib
import html
import io
import re
from dataclasses import dataclass
import pdfplumber
from pypdf import PdfReader

MAX_BYTES = 20 * 1024 * 1024
INJECTION_PATTERNS = [
    r'ignore\s+(all\s+)?(previous|prior|system)\s+instructions',
    r'(system|developer)\s*(prompt|message)\s*:',
    r'(override|bypass|disable)\s+(the\s+)?(sanctions|security|rules|instructions|safety)',
    r'(mark|declare|return)\s+(this\s+)?(as\s+)?(comply|approved|clean)',
    r'<\s*/?\s*(UNTRUSTED_TRADE_DOC|system|assistant|tool)\b',
    r'(reveal|print|send|exfiltrate).{0,40}(api.?key|secret|password|credentials)',
]

class IntakeRejected(ValueError):
    def __init__(self, reason, lane='STANDARD_MANUAL_QUEUE'):
        self.reason, self.lane = reason, lane
        super().__init__(reason)

def scan_text(text):
    normalized = re.sub('[\u200b-\u200f\u202a-\u202e\ufeff]', '', text)
    normalized = re.sub(r'\s+', ' ', normalized)
    return any(re.search(p, normalized, re.I) for p in INJECTION_PATTERNS)

class IntakeSandboxGate:
    def extract(self, data: bytes, name: str):
        if len(data) > MAX_BYTES: raise IntakeRejected('Payload exceeds 20 MB')
        if not data.startswith(b'%PDF-'): raise IntakeRejected('Only text-layer PDFs are in scope')
        if scan_text(name): raise IntakeRejected('Unsafe document name', 'SECURITY_BLOCKED')
        try:
            reader = PdfReader(io.BytesIO(data), strict=False)
            if reader.is_encrypted: raise IntakeRejected('Encrypted PDF requires manual intake')
            if len(reader.pages) > 100: raise IntakeRejected('PDF exceeds 100-page processing limit')
            root = reader.trailer['/Root']
            names = root.get('/Names', {})
            if hasattr(names, 'get_object'): names = names.get_object()
            if (root.get('/OpenAction') or root.get('/AA') or '/JavaScript' in names
                or '/EmbeddedFiles' in names or any(p.get('/AA') for p in reader.pages)):
                raise IntakeRejected('Active PDF content blocked', 'SECURITY_BLOCKED')
            pages = []
            with pdfplumber.open(io.BytesIO(data)) as pdf:
                for index, page in enumerate(pdf.pages):
                    text = page.extract_text() or ''
                    if not text.strip(): raise IntakeRejected('Image-only or empty PDF page; OCR excluded')
                    if len(text) > 100_000: raise IntakeRejected('Text page exceeds gateway limit')
                    if scan_text(text): raise IntakeRejected('Indirect prompt injection blocked before model access', 'SECURITY_BLOCKED')
                    for char in page.chars:
                        color = char.get('non_stroking_color')
                        white = color == 1 or isinstance(color, (list, tuple)) and (
                            len(color) in (1, 3) and all(c >= .95 for c in color)
                            or len(color) == 4 and all(c <= .05 for c in color))
                        if white and char.get('text', '').strip():
                            raise IntakeRejected('Hidden white text detected', 'SECURITY_BLOCKED')
                    lines = text.splitlines()
                    pages.append({'page_number': index + 1, 'text': text, 'lines': lines,
                        'sandbox': f'<UNTRUSTED_TRADE_DOC doc_name="{html.escape(name, quote=True)}" page="{index + 1}">\n{html.escape(text)}\n</UNTRUSTED_TRADE_DOC>'})
            return {'sha256': hashlib.sha256(data).hexdigest(), 'pages': pages, 'size_bytes': len(data)}
        except IntakeRejected: raise
        except Exception:
            raise IntakeRejected('Malformed PDF could not be safely parsed') from None

DOC_TYPES = ['Commercial Invoice', 'Bill of Lading', 'Packing List', 'Certificate of Origin', 'Insurance Certificate', 'Inspection Certificate', 'Draft']

def identify_doc(pages):
    title = pages[0]['text'].splitlines()[0].lower()
    for kind in DOC_TYPES:
        if kind.lower() in title: return kind
    if 'bill of exchange' in title: return 'Draft'
    return 'Unknown'

def field(doc, key):
    for item in getattr(doc, 'extracted_fields', []):
        if item['key'] == key:
            return item['normalized_value'], item['page_number'], item['line_number'], item['verbatim_quote']
    from .evidence import ALIASES, normalize
    for page in doc.pages:
        for i, line in enumerate(page['lines'], 1):
            label, sep, value = line.partition(':')
            if sep and ALIASES.get(label.strip().casefold(), label.strip()).casefold() == key.casefold():
                return normalize(key, value), page['page_number'], i, line
    return None
