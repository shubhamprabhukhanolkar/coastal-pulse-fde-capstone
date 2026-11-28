"""Citation-linked fields shared by the prototype's rules, screening and review UI."""
import re
from datetime import datetime
from decimal import Decimal, InvalidOperation

ALIASES = {
    'goods': 'Goods', 'description of goods': 'Goods', 'goods description': 'Goods',
    'on board date': 'On board date', 'on-board date': 'On board date', 'shipped on board': 'On board date',
    'shipment date': 'On board date', 'total': 'Total', 'invoice total': 'Total', 'draft amount': 'Total',
    'currency': 'Currency', 'weight kg': 'Weight kg', 'gross weight kg': 'Weight kg',
    'units': 'Units', 'quantity': 'Units', 'endorsement': 'Endorsement', 'signature': 'Signature',
    'exporter': 'Exporter', 'shipper': 'Exporter', 'applicant': 'Applicant', 'buyer': 'Applicant',
    'consignee': 'Consignee', 'notify party': 'Notify party', 'beneficiary': 'Beneficiary',
    'assured': 'Beneficiary', 'drawee': 'Drawee', 'drawer': 'Drawer', 'issuing bank': 'Issuing bank',
    'carrier': 'Carrier', 'vessel': 'Vessel', 'imo': 'IMO', 'port': 'Port',
    'port of loading': 'Load port', 'load port': 'Load port', 'loading port': 'Load port',
    'port of discharge': 'Discharge port', 'discharge port': 'Discharge port',
    'transshipment port': 'Transshipment port',
}
KEYS = sorted(set(ALIASES.values()))
REQUIRED = {'Commercial Invoice': ['Goods', 'Total', 'Currency', 'Weight kg', 'Units'],
    'Bill of Lading': ['On board date', 'Endorsement'], 'Packing List': ['Weight kg', 'Units'],
    'Certificate of Origin': ['Signature'], 'Draft': ['Total', 'Currency']}


def normalize(key, value):
    value = value.strip()
    if key == 'On board date':
        for fmt in ('%Y-%m-%d', '%d %B %Y', '%d %b %Y', '%d/%m/%Y'):
            try: return datetime.strptime(value, fmt).date().isoformat()
            except ValueError: pass
    if key in ('Total', 'Weight kg', 'Units'):
        try:
            number = Decimal(value.replace(',', ''))
            if number.is_finite(): return format(number.normalize(), 'f')
        except InvalidOperation: pass
    return value.upper() if key == 'Currency' else value


def scan_fields(docs):
    result = []
    for doc in docs:
        seen = set()
        for page in doc.pages:
            for line_number, line in enumerate(page['lines'], 1):
                label, sep, value = line.partition(':')
                key = ALIASES.get(label.strip().casefold())
                if not sep or not key or key in seen or not value.strip(): continue
                seen.add(key)
                result.append({'key': key, 'value': value.strip(), 'normalized_value': normalize(key, value),
                    'doc_name': doc.name, 'doc_type': doc.doc_type, 'page_number': page['page_number'],
                    'line_number': line_number, 'verbatim_quote': line, 'source': 'LOCAL_LABEL_PARSER'})
    return result


def validate_fields(candidates, docs):
    """Models supply source values; normalization and source coordinates remain local."""
    accepted, errors, seen = [], [], set()
    for item in candidates:
        doc = next((d for d in docs if d.name == item.get('doc_name')), None)
        page = next((p for p in doc.pages if p['page_number'] == item.get('page_number')), None) if doc else None
        key, quote, value = item.get('key'), item.get('verbatim_quote', ''), item.get('value', '')
        source_key = ALIASES.get(quote.partition(':')[0].strip().casefold())
        line = next((i for i, text in enumerate(page['lines'], 1) if quote and quote in text), None) if page else None
        if key not in KEYS or not line or not value.strip() or value.casefold() not in quote.casefold() or source_key and source_key != key:
            errors.append(f"Unsupported field evidence: {item.get('doc_name', '?')} / {key}")
            continue
        identity = (doc.name, key)
        if identity in seen:
            errors.append(f'Conflicting or duplicate extracted field: {doc.name} / {key}')
            continue
        seen.add(identity)
        accepted.append({**item, 'doc_type': doc.doc_type, 'line_number': line,
            'normalized_value': normalize(key, value), 'source': 'TEXT_LLM'})
    for doc in docs:
        for key in REQUIRED.get(doc.doc_type, []):
            if (doc.name, key) not in seen: errors.append(f'Missing extracted field: {doc.name} / {key}')
    return accepted, errors


def attach_fields(docs, fields):
    for doc in docs: doc.extracted_fields = [f for f in fields if f['doc_name'] == doc.name]


def goods_relation(actual, expected):
    stop = {'of', 'from', 'made', 'the', 'and', 'in', 'a', 'an'}
    def tokens(value): return set(re.findall(r'[a-z0-9]+', value.casefold())) - stop
    a, b = tokens(actual), tokens(expected)
    if a == b: return 'MATCH'
    materials = {'cotton', 'silk', 'steel', 'polyester', 'wool', 'linen'}
    grades = lambda words: {w for w in words if re.fullmatch(r'(?=.*[a-z])(?=.*\d)[a-z0-9]+', w)}
    if a & materials and b & materials and a & materials != b & materials: return 'DIFFERENCE'
    if grades(a) and grades(b) and grades(a) != grades(b): return 'DIFFERENCE'
    return 'UNCERTAIN'
