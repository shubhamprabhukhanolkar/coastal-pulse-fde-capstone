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
        relevant = {'GOODS_MISMATCH': ['Goods'], 'LATE_SHIPMENT': ['On board date'], 'PRESENTATION_PERIOD': ['On board date'],
            'AMOUNT_CURRENCY': ['Total', 'Currency'], 'ENDORSEMENT_CROSSDOC': ['Endorsement', 'Signature', 'Weight kg', 'Units']}
        evidence = [field(doc, key) for key in relevant[flag['kind']]]
        if not any(value and quote in value[3] for value in evidence):
            return None, 'Quote does not support the claimed check category'
        kind_docs = {'GOODS_MISMATCH': {'Commercial Invoice'}, 'LATE_SHIPMENT': {'Bill of Lading'},
            'PRESENTATION_PERIOD': {'Bill of Lading'}, 'AMOUNT_CURRENCY': {'Commercial Invoice', 'Draft'}}
        if flag['kind'] in kind_docs and getattr(doc, 'doc_type', '') not in kind_docs[flag['kind']]:
            return None, 'Finding cites the wrong document type for this check'
        for related in flag.get('related_evidence', []):
            other = next((d for d in docs if d.name == related.get('doc_name')), None)
            other_page = next((p for p in other.pages if p['page_number'] == related.get('page_number')), None) if other else None
            if not other_page or not related.get('verbatim_quote') or related['verbatim_quote'] not in other_page['text']:
                return None, 'Cross-document counterpart evidence is ungrounded'
        if flag['kind'] == 'GOODS_MISMATCH':
            from .evidence import goods_relation
            goods = field(doc, 'Goods')
            if goods and goods_relation(goods[0], flag.get('lc_clause', '')) == 'MATCH':
                return None, 'Equivalent goods wording is not a material mismatch'
        if flag['kind'] == 'ENDORSEMENT_CROSSDOC':
            for key in ('Weight kg', 'Units'):
                value = field(doc, key)
                if not value or quote not in value[3]: continue
                other_kind = 'Packing List' if getattr(doc, 'doc_type', '') == 'Commercial Invoice' else 'Commercial Invoice'
                other = next((d for d in docs if getattr(d, 'doc_type', '') == other_kind), None)
                counterpart = field(other, key) if other else None
                if not counterpart or value[0] == counterpart[0]: return None, 'Cross-document difference is not supported by counterpart values'
                if flag.get('source') == 'TEXT_LLM' and not flag.get('related_evidence'):
                    return None, 'Cross-document AI finding requires a counterpart citation'
                if flag.get('source') == 'TEXT_LLM' and not any(r['doc_name'] == other.name and r['page_number'] == counterpart[1] and r['verbatim_quote'] in counterpart[3] for r in flag['related_evidence']):
                    return None, 'Counterpart quote does not support the cross-document comparison'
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
