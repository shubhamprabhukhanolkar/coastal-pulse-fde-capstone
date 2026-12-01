import asyncio
from sqlalchemy import select
from ..models import Document, Finding, Sanctions, Interception
from ..services.audit import archive
from .intake import DOC_TYPES, field
from .rules import DeterministicUCP600Engine
from .extractor import ExtractorCrossDocAgent
from .sanctions import SanctionsPreScreenService
from .critic import CritiqueAgent
from .field_extractor import CitedFieldExtractionAgent
from .semantic_checker import SemanticComparisonAgent

class OrchestratorSupervisor:
    async def run(self, db, lc, emit=None, force_fallback=False, diagnostic_only=False, ai_demo=False):
        trace = []
        async def agent_event(item):
            trace.append(item)
            if emit: await emit(item)
        async def step(agent, message, status='DONE'):
            item = {'agent': agent, 'message': message, 'status': status}
            trace.append(item)
            if emit: await emit(item)
        docs = (await db.scalars(select(Document).where(Document.lc_id == lc.id))).all()
        await step('IntakeSandboxGate', f'{len(docs)} text-layer PDFs indexed; passive sandbox applied')
        await step('CitedFieldExtractionAgent', 'Extracting and validating cited source fields', 'RUNNING')
        fields, field_gaps, field_meta = await CitedFieldExtractionAgent().run(db, lc, docs, ai_demo, force_fallback, agent_event)
        await step('CitedFieldExtractionAgent', f"{field_meta['mode']} · {len(fields)} cited fields · {field_meta.get('attempts', 0)} model attempts", 'BLOCKED' if field_gaps else 'DONE')
        # Screening and exact rules run independently of semantic model verdicts.
        await step('SanctionsPreScreenService', 'Independent local screening', 'RUNNING')
        await step('DeterministicUCP600Engine', 'Checking trusted date and amount terms', 'RUNNING')
        screening, deterministic = await asyncio.gather(SanctionsPreScreenService().screen(docs, lc.snapshot),
            asyncio.to_thread(DeterministicUCP600Engine().check, lc.snapshot, docs))
        db.add(Sanctions(lc_id=lc.id, **screening))
        flags, gaps = deterministic
        gaps += field_gaps
        await step('SanctionsPreScreenService', 'Potential hit: Fast-Track locked; Financial Crime review required' if screening['potential_hit'] else 'Local sanctions pre-screen returned no potential hit')
        await step('DeterministicUCP600Engine', f'Date, period, expiry, amount and currency rules: {len(flags)} cited flags')
        await step('ExtractorCrossDocAgent', 'Comparing document meaning and LC terms', 'RUNNING')
        if ai_demo and not field_gaps:
            extracted, semantic_gaps, meta, prompt_version, rejected = await SemanticComparisonAgent().run(db, lc, docs, fields, force_fallback, agent_event)
            for item in rejected: db.add(Interception(lc_id=lc.id, reason=item['reason'], raw=item['raw']))
            local_flags, _ = ExtractorCrossDocAgent().diagnostic(lc.snapshot, docs)
            extracted += local_flags
        elif ai_demo:
            extracted, semantic_gaps, meta, prompt_version = [], ['Semantic comparison withheld until extraction is complete'], {'mode': 'NOT_RUN', 'provider': 'LOCAL', 'reason': 'Field extraction incomplete'}, 'not-run'
        else:
            extracted, semantic_gaps, meta, prompt_version = await ExtractorCrossDocAgent().run(db, lc, docs, force_fallback, diagnostic_only=diagnostic_only)
        if not any(t['agent']=='SemanticEvidenceCritic' for t in trace):
            await step('SemanticEvidenceCritic', 'No eligible AI candidates for independent review', 'SKIPPED')
        gaps += semantic_gaps
        await step('ExtractorCrossDocAgent', f"{meta['mode']} · {meta.get('model', meta['provider'])} · {len(extracted)} candidate flags · goods, endorsement and cross-document checks", 'BLOCKED' if ai_demo and semantic_gaps else 'DONE')
        snapshot = dict(lc.snapshot)
        analysis_mode = 'INCOMPLETE' if ai_demo and (field_gaps or semantic_gaps) else meta['mode']
        snapshot.update({'prompt_version': prompt_version, 'ai_mode': analysis_mode, 'provider': meta['provider'], 'evidence_gaps': gaps,
            'extracted_fields': fields, 'field_extraction': field_meta, 'semantic_analysis': meta, 'pipeline_version': 'prototype-agentic-v2'})
        lc.snapshot = snapshot
        await step('CritiqueAgent', 'Validating exact sources, scope and materiality', 'RUNNING')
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
        await step('TriageRouter', 'Applying scope, evidence and sanctions routing gates', 'RUNNING')
        currencies = {value[0] for d in docs if (value := field(d, 'Currency'))}
        scoped = (len(docs) <= 7 and set(d.doc_type for d in docs) == set(DOC_TYPES)
                  and lc.channel in ('DIGITAL_PORTAL','EXECUTIVE_DEMO') and currencies == {lc.snapshot['currency']})
        if screening['potential_hit']: lc.triage_lane = 'SANCTIONS_LOCKED'
        elif not scoped or gaps or meta['mode'] == 'BUDGET_HOLD': lc.triage_lane = 'STANDARD_MANUAL_QUEUE'
        elif accepted: lc.triage_lane = 'CITED_PRECHECK'
        else: lc.triage_lane = 'FAST_TRACK_READY'
        reasons = ('Potential screening hit' if screening['potential_hit'] else '; '.join(gaps) if gaps else
            'Bundle outside the seven-document digital single-currency scope' if not scoped else
            f'{len(accepted)} supported potential discrepancies' if accepted else 'Complete scoped checks; no Top-5 conflicts observed')
        snapshot = dict(lc.snapshot)
        snapshot['routing_reason'] = reasons
        lc.snapshot = snapshot
        await step('TriageRouter', lc.triage_lane + ' · ' + reasons + ' · CDCS review remains mandatory')
        lc.trace = trace
        await db.flush()
        record = await archive(db, lc, 'PRECHECK_COMPLETED', {'gateway': meta, 'raw_candidates': all_flags, 'checked_types': ['LATE_SHIPMENT','PRESENTATION_PERIOD','AMOUNT_CURRENCY','GOODS_MISMATCH','ENDORSEMENT_CROSSDOC']})
        return record
