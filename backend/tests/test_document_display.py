from decimal import Decimal
from types import SimpleNamespace
from pathlib import Path
from sqlalchemy import select
from app.benchmark import mock_doc
from app.models import Presentation, Document, Finding, WormRecord, uid
from app.seed import snapshot, bundle_lines, pdf_bytes
from app.db import Session
from app.services.prototype_workflow import document_summary
from app.services.presentation_intake import process_documents
from app.services.demo_refresh import synchronize_demo_case
from app.services.audit import sign


def test_invoice_total_is_separate_from_credit_limit_and_dates():
    lc = SimpleNamespace(snapshot=snapshot('Example'))
    doc = mock_doc('Commercial Invoice', ['Total: 60,010.25', 'Currency: USD', 'Invoice Date: 2026-11-13'])
    bill = mock_doc('Bill of Lading', ['On board date: 2026-11-18'])
    summary = document_summary(lc, [doc, bill])
    assert summary['invoice_amount'] == '60010.25'
    assert summary['lc_available_amount'] == '125000.00'
    assert summary['invoice_date'] == '2026-11-13'
    assert summary['shipment_date'] == '2026-11-18'
    assert lc.snapshot['latest_shipment_date'] == '2026-11-20'


def test_missing_or_ambiguous_invoice_is_not_the_lc_amount():
    lc = SimpleNamespace(snapshot=snapshot('Example'))
    assert document_summary(lc, [])['invoice_amount'] is None
    a = mock_doc('Commercial Invoice', ['Total: 60000', 'Currency: USD'])
    assert document_summary(lc, [a, a])['invoice_amount'] is None
    bad = mock_doc('Commercial Invoice', ['Total: NaN', 'Currency: USD'])
    assert document_summary(lc, [bad])['invoice_amount'] is None


async def test_changed_demo_refreshes_extraction_but_preserves_lc_and_archives():
    async with Session() as db:
        lc = Presentation(id='LC-TEST-REFRESH-' + uid(), exporter='Example', centre_id=1,
                          amount=Decimal('125000'), currency='USD', snapshot=snapshot('Example'))
        db.add(lc)
        await db.flush()
        lines = bundle_lines('Example', lc.snapshot['goods_description'])
        initial = [(kind.replace(' ', '_')+'.pdf', pdf_bytes(kind, content)) for kind, content in lines.items()]
        first, _ = await process_documents(db, lc, initial, diagnostic_only=True)
        original = (await db.scalars(select(Document).where(Document.lc_id == lc.id))).first()
        old_path, old_bytes, old_signature = Path(original.path), Path(original.path).read_bytes(), first.signature
        changed = []
        for kind, content in lines.items():
            revised = [line.replace('Total: 125000.00','Total: 60010.00') for line in content]
            if kind == 'Commercial Invoice': revised.append('Invoice Date: 2026-11-13')
            changed.append((kind.replace(' ', '_')+'.pdf', pdf_bytes(kind, revised)))
        lc.active_review_seconds = 25
        await db.flush()
        result = await synchronize_demo_case(db, lc, {'id':'test'}, changed)
        assert len(result) == 2
        docs = (await db.scalars(select(Document).where(Document.lc_id == lc.id))).all()
        assert document_summary(lc, docs)['invoice_amount'] == '60010'
        assert lc.amount == Decimal('125000') and lc.snapshot['available_amount'] == '125000.00'
        assert lc.active_review_seconds == 0
        assert old_path.read_bytes() == old_bytes
        assert first.signature == old_signature == sign(first.payload)
        assert await synchronize_demo_case(db, lc, {'id':'test'}, changed) == []
        lc.attested = True
        await db.flush()
        assert await synchronize_demo_case(db, lc, {'id':'test'}, initial) == []
        await db.rollback()
