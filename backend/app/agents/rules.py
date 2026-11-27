from datetime import date, timedelta
from decimal import Decimal, InvalidOperation
from .intake import field

def make_flag(doc, key, kind, title, article, clause, source='DETERMINISTIC'):
    value = field(doc, key)
    if not value: return None
    return {'kind': kind, 'title': title, 'article': article, 'doc_name': doc.name,
            'page_number': value[1], 'line_number': value[2], 'verbatim_quote': value[3], 'lc_clause': clause, 'source': source}

class DeterministicUCP600Engine:
    def check(self, snapshot, docs):
        findings, gaps = [], []
        by_type = {d.doc_type: d for d in docs}
        bl = by_type.get('Bill of Lading')
        board = field(bl, 'On board date') if bl else None
        try:
            if not board: raise ValueError()
            onboard = date.fromisoformat(board[0])
            latest = date.fromisoformat(snapshot['latest_shipment_date'])
            present = date.fromisoformat(snapshot['presentation_date'])
            expiry = date.fromisoformat(snapshot['expiry_date'])
            if onboard > latest:
                findings.append(make_flag(bl, 'On board date', 'LATE_SHIPMENT', 'Shipment after LC latest shipment date', 'UCP 600 Art. 20 / 14(c)', f'Latest shipment date: {latest}'))
            deadline = min(expiry, onboard + timedelta(days=snapshot.get('presentation_period_days', 21)))
            if present > deadline:
                findings.append(make_flag(bl, 'On board date', 'PRESENTATION_PERIOD', 'Presentation outside period or expiry', 'UCP 600 Art. 6 / 14(c)', f'Presentation {present}; deadline {deadline}; expiry {expiry}'))
        except (ValueError, KeyError, TypeError): gaps.append('Shipment/presentation dates need manual verification')
        values = []
        for kind in ('Commercial Invoice', 'Draft'):
            doc = by_type.get(kind)
            total = field(doc, 'Total') if doc else None
            currency = field(doc, 'Currency') if doc else None
            try:
                if not total or not currency: raise ValueError()
                amount = Decimal(total[0].replace(',', ''))
                if not amount.is_finite() or amount < 0: raise ValueError()
                values.append((doc, amount, currency[0]))
                if amount > Decimal(str(snapshot['available_amount'])) or currency[0] != snapshot['currency']:
                    findings.append(make_flag(doc, 'Total' if amount > Decimal(str(snapshot['available_amount'])) else 'Currency', 'AMOUNT_CURRENCY', f'{kind} exceeds available credit or currency differs', 'UCP 600 Art. 18 / 30', f"Available: {snapshot['currency']} {snapshot['available_amount']}"))
            except (InvalidOperation, ValueError, KeyError): gaps.append(f'{kind} amount/currency needs manual verification')
        if len(values) == 2 and values[0][1:] != values[1][1:]:
            findings.append(make_flag(values[1][0], 'Total', 'AMOUNT_CURRENCY', 'Invoice and draft totals or currencies differ', 'UCP 600 Art. 18 / 30', f'Invoice: {values[0][2]} {values[0][1]}'))
        return [f for f in findings if f], gaps
