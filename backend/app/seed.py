import asyncio
import hashlib
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
from decimal import Decimal
from sqlalchemy import select
from reportlab.pdfgen import canvas
from .config import settings
from .db import Session
from .models import User, Entitlement, Presentation, Document, PromptVersion, ResponseLens, ModelPricing, Interception
from .services.audit import sign, mirror
from .services.prompt_registry import LENSES, DEFAULT_TIER2
from .services.cost_ledger import PRICES
from .agents.intake import IntakeSandboxGate, DOC_TYPES, identify_doc

PERSONAS = [
    ('checker', 'Meera Krishnan', 'CHECKER', 1, True), ('cfo', 'Arjun Shah', 'CFO', 1, False),
    ('ciso', 'Ananya Rao', 'CISO', 1, False), ('cro', 'Vikram Desai', 'CRO', 1, False),
    ('checker2', 'Mumbai Checker', 'CHECKER', 2, True)]

def pdf_bytes(title, lines):
    import io
    buffer = io.BytesIO()
    c = canvas.Canvas(buffer, pagesize=(595, 842))
    for page in range(2):
        c.setFillColorRGB(.08, .12, .22)
        c.setFont('Helvetica-Bold', 19)
        c.drawString(44, 786, title)
        c.setFont('Helvetica', 11)
        content = lines if page == 0 else ['Supporting schedule', 'Synthetic capstone evidence - not a live trade document', 'Terms: As stipulated in the Letter of Credit', 'Place of issue: Chennai, India']
        for index, text in enumerate(content): c.drawString(44, 750-index*24, text)
        c.setFont('Helvetica', 9)
        c.drawString(44, 42, f'COASTAL COMMERCE BANK | SYNTHETIC LOCAL PILOT | PAGE {page+1} OF 2')
        c.showPage()
    c.save()
    return buffer.getvalue()

def snapshot(exporter, goods='100% cotton knitted garments', amount='125000.00'):
    return {'source': 'LOCAL_TRADE_PLATFORM_READ_API_SIMULATOR', 'exporter': exporter,
        'currency': 'USD', 'available_amount': amount, 'goods_description': goods,
        'latest_shipment_date': '2026-11-20', 'expiry_date': '2026-12-20', 'presentation_date': '2026-11-25',
        'presentation_period_days': 21, 'bl_endorsement_required': True, 'country': 'IN', 'ai_mode': 'DIAGNOSTIC'}

def bundle_lines(exporter, goods, bad=False, sanctions=False, late=False):
    from .services.exporter_metadata import exporter_metadata
    metadata=exporter_metadata(exporter)
    common = [f'Exporter: {exporter}', 'Applicant: Meridian Imports Limited', 'Beneficiary: ' + exporter]
    return {
        'Commercial Invoice': common + [f'GSTIN: {metadata["gstin"]}', f'CIN: {metadata["cin"]}', f'Registered Factory Address: {metadata["factory_address"]}', f'Tel: {metadata["tel"]}'] + ['Invoice: INV-2026-089', f'Goods: {"Precision steel shafts Grade 42CrMo4" if bad else goods}', 'Currency: USD', 'Total: 125000.00', 'Weight kg: 2500', 'Units: 1000'],
        'Bill of Lading': common + [f'On board date: {"2026-11-23" if late else "2026-11-18"}', f'Vessel: {"OCEANSTAR 7" if sanctions else "MV Coastal Horizon"}', f'IMO: {"9074729" if sanctions else "9123456"}', 'Carrier: Coastal Shipping Lines', 'Load port: Chennai', 'Discharge port: Singapore', 'Consignee: To order', f'Endorsement: {"Missing" if bad else "Carrier signed; order endorsed"}'],
        'Packing List': common + ['Weight kg: 2500', 'Units: 1000', 'Packages: 50 cartons'],
        'Certificate of Origin': common + ['Origin: India', 'Signature: Signed'],
        'Insurance Certificate': common + ['Coverage: 110 percent CIF', 'Currency: USD', 'Signature: Signed'],
        'Inspection Certificate': common + ['Inspection: Quantity and quality checked', 'Signature: Signed'],
        'Draft': common + ['Currency: USD', 'Total: 125000.00', 'Tenor: At sight', 'Signature: Signed']}

async def refresh_manifests(db):
    today = datetime.now(ZoneInfo('Asia/Kolkata')).date().isoformat()
    for user in (await db.scalars(select(User))).all():
        existing = (await db.scalars(select(Entitlement).where(Entitlement.user_id == user.id, Entitlement.manifest_date == today))).first()
        if not existing:
            payload = {'user_id': user.id, 'centre_id': user.centre_id, 'manifest_date': today}
            db.add(Entitlement(**payload, signature=sign(payload)))


async def seed_customer_submissions(db):
    """Preload synthetic submissions with completed pre-checks, preserving human review."""
    from .services import demo_bundles
    from .services.presentation_intake import process_documents
    archives = []
    catalog = demo_bundles.catalog()
    for item in catalog['bundles']:
        lc_id = f"LC-DEMO-{catalog['as_of_date'].replace('-', '')}-{item['number']}"
        existing = await db.get(Presentation, lc_id)
        if existing:
            from .services.demo_refresh import synchronize_demo_case
            bundle, _, staged = await asyncio.to_thread(demo_bundles.load_bundle, item['id'])
            archives.extend(await synchronize_demo_case(db, existing, bundle, staged))
            continue
        source = await db.get(Presentation, item['source_lc_id'])
        if source is None:
            continue
        bundle, as_of, staged = await asyncio.to_thread(demo_bundles.load_bundle, item['id'])
        submitted_at = datetime.fromisoformat(as_of).replace(hour=8, tzinfo=ZoneInfo('Asia/Kolkata')) + timedelta(minutes=5 * int(item['number']))
        snapshot = demo_bundles.build_snapshot(bundle, as_of, source)
        snapshot['synthetic_demo'].update({'preloaded_submission': True, 'submitted_at': submitted_at.isoformat()})
        lc = Presentation(id=lc_id, exporter=bundle['organization'], centre_id=source.centre_id,
            amount=source.amount, currency=source.currency, snapshot=snapshot, created_at=submitted_at)
        db.add(lc)
        await db.flush()
        record, _ = await process_documents(db, lc, staged, diagnostic_only=True)
        archives.append(record)
    return archives

async def seed():
    from .agents.orchestrator import OrchestratorSupervisor
    async with Session() as db:
        for id, name, role, centre, cdcs in PERSONAS:
            if not await db.get(User, id): db.add(User(id=id, name=name, role=role, centre_id=centre, cdcs=cdcs))
        if not (await db.scalars(select(PromptVersion))).first():
            db.add(PromptVersion(version='1.4.1', content=DEFAULT_TIER2, active=True, parent_version=None, benchmark={}))
        for id, (label, instruction) in LENSES.items():
            if not await db.get(ResponseLens, id): db.add(ResponseLens(id=id, label=label, instruction=instruction))
        for id, rates in PRICES.items():
            if not await db.get(ModelPricing, id): db.add(ModelPricing(model_id=id, input_per_million=Decimal(rates[0]), output_per_million=Decimal(rates[1]), cache_per_million=Decimal(rates[2])))
        await db.flush()
        await refresh_manifests(db)
        fixtures = [('8841','Tiruppur Knitwear Exports',False,False,False,1), ('8842','Pune Precision Auto',True,False,False,1),
            ('8845','OceanStar Marine',False,True,False,1), ('8846','Coromandel Textiles',False,False,True,1),
            ('8847','Lotus Engineering',False,False,False,1), ('8848','Southern Spices Ltd.',False,False,False,1),
            ('9901','Mumbai Export House',False,False,False,2)]
        archives = []
        for suffix, exporter, bad, sanction, late, centre in fixtures:
            lc_id = 'LC-2026-' + suffix
            if await db.get(Presentation, lc_id): continue
            goods = 'Precision steel shafts Grade 41Cr4' if bad else '100% cotton knitted garments'
            lc = Presentation(id=lc_id, exporter=exporter, centre_id=centre, amount=Decimal('125000'), snapshot=snapshot(exporter, goods))
            db.add(lc)
            await db.flush()
            folder = settings().storage / 'pdfs' / lc_id
            folder.mkdir(parents=True, exist_ok=True)
            from .services.demo_bundles import primary_bundle
            realistic = primary_bundle(lc_id) if centre == 1 else None
            if realistic:
                bundle, _, staged = realistic
                lc.snapshot = {**lc.snapshot, 'primary_realistic_bundle': bundle['id']}
            else:
                staged = [(kind.replace(' ', '_') + '.pdf', pdf_bytes(kind, lines))
                          for kind, lines in bundle_lines(exporter, goods, bad, sanction, late).items()]
            for name, data in staged:
                path = folder / name
                path.write_bytes(data)
                extracted = IntakeSandboxGate().extract(data, name)
                db.add(Document(lc_id=lc_id, name=name, doc_type=identify_doc(extracted['pages']), path=str(path), **extracted))
            await db.flush()
            # Seed critique saves through the actual critic, not a fabricated quality metric.
            if bad:
                from .agents.critic import CritiqueAgent
                docs = (await db.scalars(select(Document).where(Document.lc_id == lc_id))).all()
                raw = {'kind':'PARTY_NAME','doc_name':'Commercial_Invoice.pdf','page_number':1,
                    'verbatim_quote':'Applicant: Meridian Imports Limited','lc_clause':'Applicant: Meridian Imports Ltd.'}
                _, reason = CritiqueAgent().inspect(raw, docs)
                db.add(Interception(lc_id=lc_id, reason=reason, raw=raw))
            archives.append(await OrchestratorSupervisor().run(db, lc))
        archives.extend(await seed_customer_submissions(db))
        from .services.demo_refresh import synchronize_synthetic_replays
        archives.extend(await synchronize_synthetic_replays(db))
        from .services.demo_history import seed_history, refresh_demo_metadata, upgrade_primary_documents
        archives.extend(await upgrade_primary_documents(db))
        archives.extend(await seed_history(db))
        archives.extend(await refresh_demo_metadata(db))
        await db.commit()
        for record in archives: mirror(record)
    print('Local seed complete: synthetic text PDFs, personas, model prices, manifests and append-only audit.')

if __name__ == '__main__': asyncio.run(seed())
