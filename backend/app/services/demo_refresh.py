"""Refresh changed, untouched server-owned demo cases; never rewrite reviewed evidence."""
import hashlib
from pathlib import Path
from sqlalchemy import select, delete
from ..models import Presentation, Document, Finding, Sanctions
from ..config import settings
from ..agents.intake import IntakeSandboxGate, IntakeRejected, identify_doc
from ..agents.orchestrator import OrchestratorSupervisor
from .audit import archive
from .demo_bundles import bundle_revision


async def synchronize_demo_case(db, lc, bundle, staged, primary=False):
    lc = (await db.scalars(select(Presentation).where(Presentation.id == lc.id)
        .with_for_update().execution_options(populate_existing=True))).one()
    flags = (await db.scalars(select(Finding).where(Finding.lc_id == lc.id))).all()
    if lc.attested or any(f.status != 'PENDING' for f in flags) or lc.triage_lane == 'SECURITY_BLOCKED':
        return []
    revision = bundle_revision(staged)
    if lc.snapshot.get('rejected_source_revision') == revision:
        return []
    docs = (await db.scalars(select(Document).where(Document.lc_id == lc.id))).all()
    expected = {name: hashlib.sha256(data).hexdigest() for name, data in staged}
    if len(docs) == len(staged) and {d.name: d.sha256 for d in docs} == expected and all(
        Path(d.path).is_file() and hashlib.sha256(Path(d.path).read_bytes()).hexdigest() == d.sha256 for d in docs
    ):
        return []
    try:
        prepared = [(name, data, IntakeSandboxGate().extract(data, name)) for name, data in staged]
    except IntakeRejected as exc:
        lc.triage_lane = exc.lane
        lc.trace = [{'agent':'IntakeSandboxGate','message':exc.reason,'status':'BLOCKED'}]
        lc.snapshot = {**lc.snapshot, 'rejected_source_revision':revision}
        await db.flush()
        return [await archive(db, lc, 'SYNTHETIC_SOURCE_UPDATE_REJECTED', {'reason':exc.reason,'source_revision':revision})]
    records = [await archive(db, lc, 'SYNTHETIC_SOURCE_REFRESH_STARTED',
        {'source_revision':revision, 'previous_trace':lc.trace, 'original_pdf_files_retained':True})]
    # These are only machine observations on an untouched case, protected by its row lock.
    await db.execute(delete(Finding).where(Finding.lc_id == lc.id))
    await db.execute(delete(Sanctions).where(Sanctions.lc_id == lc.id))
    await db.execute(delete(Document).where(Document.lc_id == lc.id))
    for name, data, evidence in prepared:
        path = settings().storage / 'pdfs' / lc.id / 'source-revisions' / revision / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
        db.add(Document(lc_id=lc.id, name=name, doc_type=identify_doc(evidence['pages']), path=str(path), **evidence))
    cached = {'extracted_fields','field_extraction','semantic_analysis','evidence_gaps','routing_reason','metadata_revision'}
    lc.snapshot = {k:v for k,v in lc.snapshot.items() if k not in cached}
    lc.snapshot = {**lc.snapshot, 'synthetic_source_revision':revision}
    if primary:
        lc.snapshot = {**lc.snapshot, 'primary_realistic_bundle':bundle['id']}
    else:
        lc.snapshot = {k:v for k,v in lc.snapshot.items() if k != 'primary_realistic_bundle'}
    # A new document revision must not inherit examination time from the old evidence.
    lc.active_review_seconds = 0
    lc.review_started_at = lc.review_heartbeat_at = lc.review_user_id = None
    await db.flush()
    records.append(await OrchestratorSupervisor().run(db, lc, diagnostic_only=True))
    return records
