"""Evidence comparison and explicit local queue simulations; no bank integration."""
from datetime import datetime, timedelta, time
from decimal import Decimal, InvalidOperation
from zoneinfo import ZoneInfo
from ..agents.evidence import scan_fields, attach_fields, goods_relation
from ..agents.intake import field

CHECKERS = [{'id': 'demo-meera', 'name': 'Meera Krishnan', 'centre_id': 1},
    {'id': 'demo-arjun', 'name': 'Arjun Rao', 'centre_id': 1}, {'id': 'demo-leela', 'name': 'Leela Menon', 'centre_id': 1}]

def document_summary(lc, docs):
    """Observed document values never replace the trusted LC's authorized terms."""
    invoices = [d for d in docs if d.doc_type == 'Commercial Invoice']
    bills = [d for d in docs if d.doc_type == 'Bill of Lading']
    def observed(items, key):
        value = field(items[0], key) if len(items) == 1 else None
        return value[0] if value else None
    amount = observed(invoices, 'Total')
    try:
        number = Decimal(amount) if amount is not None else None
        amount = str(number) if number is not None and number.is_finite() and number >= 0 else None
    except (InvalidOperation, ValueError):
        amount = None
    return {'invoice_amount': amount, 'invoice_currency': observed(invoices, 'Currency'),
            'invoice_date': observed(invoices, 'Invoice Date'), 'shipment_date': observed(bills, 'On board date'),
            'lc_available_amount': str(lc.snapshot['available_amount']), 'lc_currency': lc.snapshot['currency']}


def evidence_report(lc, docs, findings):
    fields = lc.snapshot.get('extracted_fields') or scan_fields(docs)
    attach_fields(docs, fields)
    by = {d.doc_type: d for d in docs}
    snap, rows = lc.snapshot, []
    def value(kind, key): return field(by[kind], key) if kind in by else None
    def cite(kind, key):
        v = value(kind, key)
        return {'doc_name': by[kind].name, 'page_number': v[1], 'line_number': v[2], 'verbatim_quote': v[3]} if v else None
    def add(label, kind, key, expected, status=None, counterpart=None):
        v = value(kind, key)
        observed = v[0] if v else None
        rows.append({'label': label, 'expected': str(expected), 'observed': observed,
            'status': 'MISSING' if not v else status or ('MATCH' if str(observed) == str(expected) else 'POTENTIAL_DIFFERENCE'),
            'citation': cite(kind, key), 'counterpart': counterpart,
            'source': next((f['source'] for f in fields if kind in by and f['doc_name'] == by[kind].name and f['key'] == key), 'LOCAL_LABEL_PARSER')})
    goods = value('Commercial Invoice', 'Goods')
    relation = goods_relation(goods[0], snap['goods_description']) if goods else 'MISSING'
    if any(f.kind == 'GOODS_MISMATCH' for f in findings): relation = 'DIFFERENCE'
    if snap.get('ai_mode') == 'LIVE' and goods and relation == 'UNCERTAIN' and not snap.get('evidence_gaps'): relation = 'MATCH'
    add('Invoice goods', 'Commercial Invoice', 'Goods', snap['goods_description'], 'POTENTIAL_DIFFERENCE' if relation == 'DIFFERENCE' else relation)
    board = value('Bill of Lading', 'On board date')
    try:
        onboard = datetime.fromisoformat(board[0]).date()
        deadline = min(datetime.fromisoformat(snap['expiry_date']).date(), onboard + timedelta(days=snap.get('presentation_period_days', 21))).isoformat()
        status = 'WITHIN_LIMIT' if board[0] <= snap['latest_shipment_date'] else 'POTENTIAL_DIFFERENCE'
    except (ValueError, TypeError): deadline, status = 'Uncertain', 'UNCERTAIN'
    add('Shipment date', 'Bill of Lading', 'On board date', snap['latest_shipment_date'], status)
    add('Presentation period', 'Bill of Lading', 'On board date', deadline,
        'UNCERTAIN' if deadline == 'Uncertain' else 'WITHIN_LIMIT' if snap['presentation_date'] <= deadline else 'POTENTIAL_DIFFERENCE')
    rows[-1]['observed'] = snap['presentation_date'] if board else None
    total = value('Commercial Invoice', 'Total')
    try: status = 'WITHIN_LIMIT' if total and Decimal(total[0]) <= Decimal(snap['available_amount']) else 'POTENTIAL_DIFFERENCE'
    except InvalidOperation: status = 'UNCERTAIN'
    add('Invoice amount', 'Commercial Invoice', 'Total', snap['available_amount'], status)
    add('Invoice currency', 'Commercial Invoice', 'Currency', snap['currency'])
    add('Draft total vs invoice', 'Draft', 'Total', total[0] if total else 'Invoice missing', counterpart=cite('Commercial Invoice', 'Total'))
    add('Draft currency', 'Draft', 'Currency', snap['currency'])
    for label, kind, key in [('B/L endorsement', 'Bill of Lading', 'Endorsement'), ('COO signature', 'Certificate of Origin', 'Signature')]:
        v = value(kind, key)
        required = snap.get('bl_endorsement_required', True) if key == 'Endorsement' else True
        status = 'NOT_REQUIRED' if not required else 'MATCH' if v and v[0].casefold() in ('signed', 'endorsed', 'carrier signed; order endorsed') else 'POTENTIAL_DIFFERENCE' if v and v[0].casefold() in ('missing', 'none', 'unsigned', 'absent', 'not signed') else 'UNCERTAIN'
        add(label, kind, key, 'Required' if required else 'Not required', status)
    for label, key in [('Packing weight vs invoice', 'Weight kg'), ('Packing units vs invoice', 'Units')]:
        v = value('Commercial Invoice', key)
        add(label, 'Packing List', key, v[0] if v else 'Invoice missing', counterpart=cite('Commercial Invoice', key))
    return {'fields': fields, 'rows': rows, 'mode': snap.get('ai_mode', 'DIAGNOSTIC'),
        'provenance': snap.get('field_extraction', {'mode': 'DIAGNOSTIC', 'provider': 'LOCAL', 'reason': 'Legacy case: locally parsed source labels'})}

def shift_start(value):
    while value.weekday() >= 5 or value.time() >= time(18):
        value = (value + timedelta(days=1)).replace(hour=9, minute=0, second=0, microsecond=0)
    if value.time() < time(9): value = value.replace(hour=9, minute=0, second=0, microsecond=0)
    return value

def queue_status(lc, now=None):
    zone = ZoneInfo('Asia/Kolkata')
    received = lc.created_at.astimezone(zone)
    current = (now or datetime.now(zone)).astimezone(zone)
    cursor, remaining = shift_start(received), 540
    while remaining:
        end = cursor.replace(hour=18, minute=0, second=0, microsecond=0)
        used = min(remaining, (end - cursor).total_seconds() / 60)
        cursor += timedelta(minutes=used)
        remaining -= used
        if remaining: cursor = shift_start(cursor)
    minutes, start = 0, shift_start(received)
    while start < current:
        end = min(current, start.replace(hour=18, minute=0, second=0, microsecond=0))
        minutes += max(0, (end - start).total_seconds() / 60)
        if end >= current: break
        start = shift_start(end)
    return {'simulation': True, 'due_at': cursor.isoformat(), 'age_business_minutes': int(minutes),
        'sla_status': 'REVIEW_COMPLETE' if lc.attested else 'OVERDUE' if current > cursor else 'ON_TRACK',
        'assignment': lc.snapshot.get('assignment'), 'calendar': 'Weekdays 09:00–18:00 IST; holidays not modeled'}
