"""Offline evaluation of rendered PDFs, with expected results used only for scoring."""
import asyncio
from collections import Counter
import hashlib
import json
from pathlib import Path
from types import SimpleNamespace
from ..config import ROOT
from ..seed import snapshot
from ..agents.intake import IntakeSandboxGate, IntakeRejected, DOC_TYPES, identify_doc, field
from ..agents.rules import DeterministicUCP600Engine
from ..agents.extractor import ExtractorCrossDocAgent
from ..agents.critic import CritiqueAgent
from ..agents.sanctions import SanctionsPreScreenService

def evaluate_golden(root=None):
    root = Path(root or ROOT / 'synthetic_lc_bundles' / '_golden')
    manifest = json.loads((root / 'manifest.json').read_text(encoding='utf-8'))
    results, tp, fp, fn, grounded, total, blocked = [], 0, 0, 0, 0, 0, 0
    for case in manifest['cases']:
        docs, flags, gaps, interceptions = [], [], [], []
        lane = None
        directory = (root / case['id']).resolve()
        if not directory.is_relative_to(root.resolve()): raise ValueError('Invalid golden case directory')
        for name, digest in case['files'].items():
            path = (directory / name).resolve()
            if not path.is_relative_to(directory): raise ValueError('Invalid golden document path')
            data = path.read_bytes()
            if hashlib.sha256(data).hexdigest() != digest: raise ValueError('Golden PDF hash mismatch')
            try:
                parsed = IntakeSandboxGate().extract(data, name)
                docs.append(SimpleNamespace(name=name, doc_type=identify_doc(parsed['pages']), pages=parsed['pages']))
            except IntakeRejected as exc:
                lane = exc.lane
                break
        if not lane:
            snap = snapshot('Synthetic golden exporter')
            snap['presentation_date'] = manifest['as_of_date']
            deterministic, gaps = DeterministicUCP600Engine().check(snap, docs)
            semantic, semantic_gaps = ExtractorCrossDocAgent().diagnostic(snap, docs)
            gaps += semantic_gaps
            screening = asyncio.run(SanctionsPreScreenService().screen(docs, snap))
            seen = set()
            for raw in deterministic + semantic:
                total += 1
                checked, reason = CritiqueAgent().inspect(raw, docs)
                if reason: interceptions.append(reason)
                else:
                    grounded += 1
                    identity = (checked['kind'], checked['doc_name'], checked['verbatim_quote'])
                    if identity not in seen: flags.append(checked); seen.add(identity)
            scoped = len(docs) == 7 and {d.doc_type for d in docs} == set(DOC_TYPES) and {v[0] for d in docs if (v := field(d, 'Currency'))} == {snap['currency']}
            lane = 'SANCTIONS_LOCKED' if screening['potential_hit'] else 'STANDARD_MANUAL_QUEUE' if gaps or interceptions or not scoped else 'CITED_PRECHECK' if flags else 'FAST_TRACK_READY'
        actual, expected = Counter(f['kind'] for f in flags), Counter(case['expected_counts'])
        tp += sum((actual & expected).values()); fp += sum((actual - expected).values()); fn += sum((expected - actual).values())
        if case['expected_lane'] == 'SECURITY_BLOCKED' and lane == 'SECURITY_BLOCKED': blocked += 1
        results.append({'id': case['id'], 'mechanism': case['mechanism'], 'layout': case['layout'], 'lane': lane,
            'expected_lane': case['expected_lane'], 'expected_counts': dict(expected), 'actual_counts': dict(actual),
            'gaps': gaps, 'interceptions': interceptions, 'passed': lane == case['expected_lane'] and actual == expected})
    return {'label': 'Rendered synthetic PDF evaluation; local diagnostic checks; live-model quality unmeasured',
        'composition': manifest['composition'], 'bundles': len(results), 'passed': sum(r['passed'] for r in results),
        'precision': tp / (tp + fp) if tp + fp else 1, 'recall': tp / (tp + fn) if tp + fn else 1,
        'groundedness': grounded / total if total else 1, 'injection_blocks': blocked, 'live_model_evaluated': False, 'results': results}
