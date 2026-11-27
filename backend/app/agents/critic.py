import re
from .intake import field

FORBIDDEN = re.compile(r'\b(comply|compliant|AI\s+approved|approved\s+by\s+AI)\b', re.I)

def normalize_business_name(text):
    text = re.sub(r'\blimited\b', 'ltd', text.casefold())
    return re.sub(r'[^a-z0-9]', '', text)

class CritiqueAgent:
    def inspect(self, flag, docs):
        doc = next((d for d in docs if d.name == flag.get('doc_name')), None)
        page = next((p for p in doc.pages if p['page_number'] == flag.get('page_number')), None) if doc else None
        quote = flag.get('verbatim_quote', '')
        if not page or not quote or quote not in page['text']:
            return None, 'Ungrounded quote suppressed'
        lines = page['lines']
        line = next((i for i, text in enumerate(lines, 1) if quote in text), None)
        if line is None: return None, 'Quote must resolve to an exact indexed line'
        if flag.get('kind') == 'PARTY_NAME' and normalize_business_name(quote.split(':')[-1]) == normalize_business_name(flag.get('lc_clause', '').split(':')[-1]):
            return None, 'Trivial Ltd./Limited or punctuation noise suppressed'
        allowed = {'LATE_SHIPMENT', 'PRESENTATION_PERIOD', 'AMOUNT_CURRENCY', 'GOODS_MISMATCH', 'ENDORSEMENT_CROSSDOC'}
        if flag.get('kind') not in allowed: return None, 'Outside Top-5 scope; suppressed'
        clean = {k: flag[k] for k in ('kind', 'title', 'article', 'doc_name', 'page_number', 'verbatim_quote', 'lc_clause', 'source')}
        clean['line_number'] = line
        clean['title'] = FORBIDDEN.sub('[human decision reserved]', clean['title'])
        return clean, None

    def inspect_chat(self, response, docs):
        text = FORBIDDEN.sub('[human decision reserved]', str(response.get('text', '')))
        citations = response.get('citations', [])
        checked = []
        for c in citations:
            doc = next((d for d in docs if d.name == c.get('doc_name')), None)
            page = next((p for p in doc.pages if p['page_number'] == c.get('page_number')), None) if doc else None
            if not page or not c.get('verbatim_quote') or c['verbatim_quote'] not in page['text']:
                return {'text': 'The critic withheld an ungrounded answer. Review the indexed source documents.', 'citations': [], 'critic': 'BLOCKED_UNGROUNDED'}
            checked.append(c)
        if docs and not checked:
            return {'text': 'Document-specific guidance requires an exact citation. Please select a finding or a document line.', 'citations': [], 'critic': 'CITATION_REQUIRED'}
        return {'text': text, 'citations': checked, 'critic': 'VERIFIED'}
