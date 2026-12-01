"""Process submitted PDFs identically for seeded history and streamed submissions."""
import asyncio

from ..agents.intake import IntakeSandboxGate, IntakeRejected, identify_doc
from ..agents.orchestrator import OrchestratorSupervisor
from ..config import settings
from ..models import Document, Interception
from .audit import archive


async def process_documents(db, lc, staged, emit=None, force_fallback=False, diagnostic_only=False, ai_demo=False):
    try:
        folder = settings().storage / 'pdfs' / lc.id
        folder.mkdir(parents=True, exist_ok=True)
        names = set()
        if emit: await emit({'agent':'IntakeSandboxGate','status':'RUNNING','message':'Scanning submitted PDFs'})
        for index, (name, data) in enumerate(staged):
            if name in names:
                name = f'{index + 1}_{name}'
            names.add(name)
            extracted = await asyncio.to_thread(IntakeSandboxGate().extract, data, name)
            path = folder / name
            path.write_bytes(data)
            db.add(Document(lc_id=lc.id, name=name, doc_type=identify_doc(extracted['pages']), path=str(path), **extracted))
            if emit:
                await emit({'agent': 'IntakeSandboxGate', 'message': f'Indexed {name}', 'status': 'DONE'})
        await db.flush()
        record = await OrchestratorSupervisor().run(db, lc, emit, force_fallback, diagnostic_only=diagnostic_only, ai_demo=ai_demo)
        return record, None
    except IntakeRejected as exc:
        if emit: await emit({'agent':'IntakeSandboxGate','message':exc.reason,'status':'BLOCKED'})
        lc.triage_lane = exc.lane
        lc.trace = [{'agent': 'IntakeSandboxGate', 'message': exc.reason, 'status': 'BLOCKED'}]
        db.add(Interception(lc_id=lc.id, reason=exc.reason, raw={'type': 'INTAKE_BLOCK', 'no_model_call': True}))
        await db.flush()
        return await archive(db, lc, 'INTAKE_REJECTED', {'reason': exc.reason}), exc.reason
