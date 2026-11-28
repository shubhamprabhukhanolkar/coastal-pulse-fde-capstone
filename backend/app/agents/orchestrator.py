import asyncio
from sqlalchemy import select
from ..models import Document, Finding, Sanctions, Interception
from ..services.audit import archive
from .intake import DOC_TYPES, field
from .rules import DeterministicUCP600Engine
from .extractor import ExtractorCrossDocAgent
from .sanctions import SanctionsPreScreenService
from .critic import CritiqueAgent

class OrchestratorSupervisor:
    async def run(self, db, lc, emit=None, force_fallback=False, diagnostic_only=False):
        trace = []
        async def step(agent, message, status='DONE'):
            item = {'agent': agent, 'message': message, 'status': status}
            trace.append(item)
            if emit: await emit(item)
        docs = (await db.scalars(select(Document).where(Document.lc_id == lc.id))).all()
        await step('IntakeSandboxGate', f'{len(docs)} text-layer PDFs indexed; passive sandbox applied')
        # Sanctions and deterministic rules are independent; text extraction follows with its own gateway transaction.
        screening, deterministic = await asyncio.gather(SanctionsPreScreenService().screen(docs, lc.snapshot),
            asyncio.to_thread(DeterministicUCP600Engine().check, lc.snapshot, docs))
        db.add(Sanctions(lc_id=lc.id, **screening))
        flags, gaps = deterministic
        await step('SanctionsPreScreenService', 'Potential hit: Fast-Track locked; Financial Crime review required' if screening['potential_hit'] else 'Local sanctions pre-screen returned no potential hit')
        await step('DeterministicUCP600Engine', f'Date, period, expiry, amount and currency rules: {len(flags)} cited flags')
        extracted, semantic_gaps, meta, prompt_version = await ExtractorCrossDocAgent().run(db, lc, docs, force_fallback, diagnostic_only=diagnostic_only)
        gaps += semantic_gaps
        await step('ExtractorCrossDocAgent', f"{meta['mode']} · {meta.get('model', meta['provider'])} · {len(extracted)} candidate flags")
        snapshot = dict(lc.snapshot)
        snapshot.update({'prompt_version': prompt_version, 'ai_mode': meta['mode'], 'provider': meta['provider'], 'evidence_gaps': gaps})
        lc.snapshot = snapshot
        all_flags = flags + extracted
        accepted, seen = [], set()
        for flag in all_flags:
            checked, reason = CritiqueAgent().inspect(flag, docs)
            if reason:
                db.add(Interception(lc_id=lc.id, reason=reason, raw=flag))
                gaps.append('Critic rejected an unsupported candidate; manual verification required')
            elif (checked['kind'], checked['doc_name'], checked['verbatim_quote']) not in seen:
                seen.add((checked['kind'], checked['doc_name'], checked['verbatim_quote']))
                accepted.append(checked)
                db.add(Finding(lc_id=lc.id, **checked))
        await step('CritiqueAgent', f'{len(accepted)} exact-source flags retained; all candidates inspected')
        currencies = {value[0] for d in docs if (value := field(d, 'Currency'))}
        scoped = (len(docs) <= 7 and set(d.doc_type for d in docs) == set(DOC_TYPES)
                  and lc.channel == 'DIGITAL_PORTAL' and currencies == {lc.snapshot['currency']})
        if screening['potential_hit']: lc.triage_lane = 'SANCTIONS_LOCKED'
        elif not scoped or gaps or meta['mode'] == 'BUDGET_HOLD': lc.triage_lane = 'STANDARD_MANUAL_QUEUE'
        elif accepted: lc.triage_lane = 'CITED_PRECHECK'
        else: lc.triage_lane = 'FAST_TRACK_READY'
        await step('TriageRouter', lc.triage_lane + ' · CDCS review remains mandatory')
        lc.trace = trace
        await db.flush()
        record = await archive(db, lc, 'PRECHECK_COMPLETED', {'gateway': meta, 'raw_candidates': all_flags, 'checked_types': ['LATE_SHIPMENT','PRESENTATION_PERIOD','AMOUNT_CURRENCY','GOODS_MISMATCH','ENDORSEMENT_CROSSDOC']})
        return record
