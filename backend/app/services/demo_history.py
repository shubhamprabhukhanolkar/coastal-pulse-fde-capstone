"""Idempotent historical review fixtures and non-destructive metadata refresh."""
import hashlib
from datetime import datetime, timezone
from decimal import Decimal
from sqlalchemy import select
from ..models import Presentation, Document, Finding
from ..config import settings
from ..agents.intake import IntakeSandboxGate
from .audit import archive

async def seed_history(db):
    from ..seed import snapshot, bundle_lines, pdf_bytes
    records=[]
    for number in (1,2):
        identifier=f'LC-HIST-20261125-{number:02d}'
        if await db.get(Presentation,identifier): continue
        snap=snapshot('Pune Historical Demo Auto', 'Precision steel shafts Grade 41Cr4')
        snap['historical_review_fixture']=True
        lc=Presentation(id=identifier,exporter=snap['exporter'],centre_id=1,amount=Decimal('125000'),snapshot=snap,
            triage_lane='CITED_PRECHECK',created_at=datetime(2026,11,25,9,number,tzinfo=timezone.utc))
        db.add(lc);await db.flush()
        lines=bundle_lines(lc.exporter,snap['goods_description'],bad=True,late=True)
        lines['Commercial Invoice']=[x.replace('Total: 125000.00','Total: 126000.00') for x in lines['Commercial Invoice']]
        lines['Certificate of Origin']=[x.replace('Signature: Signed','Signature: Missing') for x in lines['Certificate of Origin']]
        lines['Packing List']=[x.replace('Weight kg: 2500','Weight kg: 2600') for x in lines['Packing List']]
        docs={}
        folder=settings().storage/'pdfs'/identifier;folder.mkdir(parents=True,exist_ok=True)
        for kind,content in lines.items():
            name=kind.replace(' ','_')+'.pdf';data=pdf_bytes(kind,content);path=folder/name;path.write_bytes(data)
            doc=Document(lc_id=identifier,name=name,doc_type=kind,path=str(path),**IntakeSandboxGate().extract(data,name));db.add(doc);docs[kind]=doc
        await db.flush()
        specs=[('Commercial Invoice','Goods:','GOODS_MISMATCH','Goods grade differs',snap['goods_description']),
            ('Bill of Lading','Endorsement:','ENDORSEMENT_CROSSDOC','Missing order endorsement','Order endorsement required'),
            ('Bill of Lading','On board date:','LATE_SHIPMENT','Shipment after latest date',snap['latest_shipment_date']),
            ('Commercial Invoice','Total:','AMOUNT','Invoice exceeds credit','125000.00'),
            ('Certificate of Origin','Signature:','ENDORSEMENT_CROSSDOC','Origin certificate unsigned','Signed origin certificate required'),
            ('Packing List','Weight kg:','ENDORSEMENT_CROSSDOC','Packing weight differs from invoice','Invoice weight 2500 kg')]
        for kind,prefix,category,title,clause in specs:
            doc=docs[kind];quote=next(x for x in doc.pages[0]['lines'] if x.startswith(prefix))
            db.add(Finding(lc_id=identifier,kind=category,title=title,article='Synthetic historical review',doc_name=doc.name,page_number=1,
                line_number=doc.pages[0]['lines'].index(quote)+1,verbatim_quote=quote,lc_clause=clause,source='HISTORICAL_DEMO_REVIEW',status='CONFIRMED',reviewer_id='checker'))
        if number==2:
            doc=docs['Commercial Invoice'];quote=next(x for x in doc.pages[0]['lines'] if x.startswith('Applicant:'))
            db.add(Finding(lc_id=identifier,kind='PARTY_NAME',title='Minor company-name tolerance',article='Synthetic historical review',doc_name=doc.name,page_number=1,
                line_number=doc.pages[0]['lines'].index(quote)+1,verbatim_quote=quote,lc_clause='Meridian Imports Ltd.',source='HISTORICAL_DEMO_REVIEW',
                status='DISMISSED',dismissal_reason='Limited and Ltd. are equivalent company suffixes; no material party difference.',reviewer_id='checker'))
        lc.review_user_id='checker';lc.active_review_seconds=210+number*15;lc.review_started_at=lc.created_at
        await db.flush()
        records.append(await archive(db,lc,'HISTORICAL_REVIEW_SEEDED',{'simulation':True,'note':'Explicit historical demo fixture, not an observed live analyst review'}))
        lc.attested=True;lc.blind_qa=number==1
        await db.flush()
        flags=(await db.scalars(select(Finding).where(Finding.lc_id==identifier))).all()
        notes='Historical synthetic CDCS review; final bank action outside prototype.\n'+'\n'.join(f'[{f.status}] {f.title}: {f.verbatim_quote}' for f in flags)
        records.append(await archive(db,lc,'CDCS_ATTESTATION',{'simulation':True,'copied_notes':notes,'qa_selection':'Seeded QA example' if lc.blind_qa else 'Not selected'}))
    return records

async def refresh_demo_metadata(db):
    """New content-addressed paths; old files and signed archive records stay intact."""
    from ..seed import bundle_lines, pdf_bytes
    from .demo_bundles import load_bundle
    records=[]
    lcs=(await db.scalars(select(Presentation).where(Presentation.attested.is_(False)))).all()
    for lc in lcs:
        if lc.snapshot.get('primary_realistic_bundle'):
            continue
        staged={}
        demo=lc.snapshot.get('synthetic_demo',{})
        if demo.get('bundle_id'):
            _,_,files=load_bundle(demo['bundle_id']);staged=dict(files)
        elif lc.id in ('LC-2026-8841','LC-2026-8842','LC-2026-8845','LC-2026-8846','LC-2026-8847','LC-2026-8848','LC-2026-9901'):
            # Seeded source fixtures only. Never rewrite arbitrary customer uploads.
            for kind,lines in bundle_lines(lc.exporter,lc.snapshot['goods_description'],bad=lc.id.endswith('8842'),sanctions=lc.id.endswith('8845'),late=lc.id.endswith('8846')).items():
                staged[kind.replace(' ','_')+'.pdf']=pdf_bytes(kind,lines)
        if not staged or lc.snapshot.get('metadata_revision')=='state-v1': continue
        changed=False
        for doc in (await db.scalars(select(Document).where(Document.lc_id==lc.id))).all():
            data=staged.get(doc.name)
            if not data: continue
            # Quarantined attack bundles must remain quarantined and untouched.
            if lc.triage_lane=='SECURITY_BLOCKED': continue
            extracted=IntakeSandboxGate().extract(data,doc.name)
            if extracted['sha256']==doc.sha256: continue
            path=settings().storage/'pdfs'/lc.id/'metadata-v1'/extracted['sha256']/doc.name
            path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(data)
            doc.path=str(path);doc.sha256=extracted['sha256'];doc.size_bytes=extracted['size_bytes'];doc.pages=extracted['pages'];changed=True
            # Metadata is outside trade fields, but simple seeded fixtures acquire new line positions.
            for f in (await db.scalars(select(Finding).where(Finding.lc_id==lc.id,Finding.doc_name==doc.name))).all():
                for page in doc.pages:
                    if f.verbatim_quote in page['lines']:
                        f.page_number=page['page_number'];f.line_number=page['lines'].index(f.verbatim_quote)+1;break
        lc.snapshot={**lc.snapshot,'metadata_revision':'state-v1'}
        if changed:
            # Drop cached field locations and use the repaired source labels on next read.
            lc.snapshot={k:v for k,v in lc.snapshot.items() if k!='extracted_fields'}
            await db.flush();records.append(await archive(db,lc,'DEMO_METADATA_REFRESH',{'revision':'state-v1','previous_pdf_bytes_retained':True}))
    return records


async def upgrade_primary_documents(db):
    """Upgrade untouched legacy examples, retaining old files and signed history."""
    from sqlalchemy import delete
    from ..models import Sanctions
    from ..agents.intake import identify_doc
    from ..agents.orchestrator import OrchestratorSupervisor
    from .demo_bundles import primary_bundle
    records = []
    for suffix in ('8841', '8842', '8845', '8846', '8847', '8848'):
        lc = await db.get(Presentation, 'LC-2026-' + suffix)
        if not lc or lc.attested or lc.snapshot.get('primary_realistic_bundle'):
            continue
        flags = (await db.scalars(select(Finding).where(Finding.lc_id == lc.id))).all()
        if any(f.status != 'PENDING' for f in flags):
            continue  # Preserve every human-reviewed case, even before attestation.
        realistic = primary_bundle(lc.id)
        if not realistic:
            continue
        bundle, _, staged = realistic
        extracted = [(name, data, IntakeSandboxGate().extract(data, name)) for name, data in staged]
        docs = (await db.scalars(select(Document).where(Document.lc_id == lc.id))).all()
        by_kind = {d.doc_type: d for d in docs}
        if len(by_kind) != 7 or len(docs) != 7:
            continue
        records.append(await archive(db, lc, 'REALISTIC_DOCUMENT_UPGRADE_STARTED', {'retained_original_files': True}))
        for name, data, evidence in extracted:
            doc = by_kind[identify_doc(evidence['pages'])]
            path = settings().storage / 'pdfs' / lc.id / 'realistic-v1' / evidence['sha256'] / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
            doc.name, doc.path = name, str(path)
            doc.sha256, doc.size_bytes, doc.pages = evidence['sha256'], evidence['size_bytes'], evidence['pages']
        # Only untouched machine findings are recomputed. Immutable audit rows are never edited.
        await db.execute(delete(Finding).where(Finding.lc_id == lc.id))
        await db.execute(delete(Sanctions).where(Sanctions.lc_id == lc.id))
        lc.snapshot = {k: v for k, v in lc.snapshot.items() if k != 'extracted_fields'}
        lc.snapshot = {**lc.snapshot, 'primary_realistic_bundle': bundle['id']}
        await db.flush()
        records.append(await OrchestratorSupervisor().run(db, lc, diagnostic_only=True))
    return records
