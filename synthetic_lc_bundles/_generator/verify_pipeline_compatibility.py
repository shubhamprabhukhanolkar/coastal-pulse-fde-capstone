#!/usr/bin/env python
"""Run every generated bundle through the REAL backend pipeline logic,
in-memory, with ZERO writes to PostgreSQL or backend/local_storage.

This imports backend/app agent classes directly and calls only their pure
functions: IntakeSandboxGate.extract(), DeterministicUCP600Engine.check(),
ExtractorCrossDocAgent.diagnostic() (the offline/ALLOW_EXTERNAL_AI=false
diagnostic path -- see backend/app/agents/extractor.py), asyncio-run
SanctionsPreScreenService.screen(), and CritiqueAgent.inspect(). These are
exactly the functions backend/app/agents/orchestrator.py calls; we replicate
its control flow (lane precedence) here without touching any database
session, so this script never opens a connection to PostgreSQL and never
writes under backend/local_storage.

Run with the backend virtual environment, from the repository root:

    backend/.venv/Scripts/python.exe synthetic_lc_bundles/_generator/verify_pipeline_compatibility.py \
        --as-of-date 2026-11-28 --output-dir synthetic_lc_bundles
"""
import argparse
import asyncio
import json
import os
import sys
from pathlib import Path
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parent.parent
BACKEND_DIR = REPO_ROOT / 'backend'
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(BACKEND_DIR))

from lc_fixtures import trusted_snapshot  # noqa: E402

from app.agents.intake import IntakeSandboxGate, IntakeRejected, identify_doc, DOC_TYPES, field  # noqa: E402
from app.agents.rules import DeterministicUCP600Engine  # noqa: E402
from app.agents.extractor import ExtractorCrossDocAgent  # noqa: E402
from app.agents.sanctions import SanctionsPreScreenService  # noqa: E402
from app.agents.critic import CritiqueAgent  # noqa: E402

EXPECTED = {
    '01_Tiruppur_Knitwear_Exports__Clean_FastTrack_LC8841': {'lc': '8841', 'lane': 'FAST_TRACK_READY', 'kinds': set()},
    '02_Lotus_Engineering_Works__Clean_FastTrack_LC8847': {'lc': '8847', 'lane': 'FAST_TRACK_READY', 'kinds': set()},
    '03_Southern_Spices_Ltd__Clean_FastTrack_LC8848': {'lc': '8848', 'lane': 'FAST_TRACK_READY', 'kinds': set()},
    '04_Pune_Precision_Auto__Goods_And_BL_Endorsement_LC8842': {'lc': '8842', 'lane': 'CITED_PRECHECK', 'kinds': {'GOODS_MISMATCH', 'ENDORSEMENT_CROSSDOC'}},
    '05_Coromandel_Textiles__Late_Shipment_Date_LC8846': {'lc': '8846', 'lane': 'CITED_PRECHECK', 'kinds': {'LATE_SHIPMENT'}},
    '06_Kaveri_Cotton_Apparel__Late_Presentation_21Day_Breach_LC8841': {'lc': '8841', 'lane': 'CITED_PRECHECK', 'kinds': {'PRESENTATION_PERIOD'}},
    '07_Deccan_Valve_And_Pump__Credit_Overdraw_And_Draft_Mismatch_LC8847': {'lc': '8847', 'lane': 'CITED_PRECHECK', 'kinds': {'AMOUNT_CURRENCY'}},
    '08_Malabar_Agro_Exports__Packing_Weight_And_Unsigned_COO_LC8848': {'lc': '8848', 'lane': 'CITED_PRECHECK', 'kinds': {'ENDORSEMENT_CROSSDOC'}},
    '09_Sahyadri_Forgings_Division__MonthEnd_4_Discrepancy_StressCase_LC8842': {'lc': '8842', 'lane': 'CITED_PRECHECK', 'kinds': {'LATE_SHIPMENT', 'AMOUNT_CURRENCY', 'GOODS_MISMATCH', 'ENDORSEMENT_CROSSDOC'}},
    '10_OceanStar_Marine_Supplies__Watchlist_Vessel_Sanctions_Lock_LC8845': {'lc': '8845', 'lane': 'SANCTIONS_LOCKED', 'kinds': set()},
    '11_Indus_Global_Machinery__Out_Of_Scope_9Docs_ManualLane_LC8847': {'lc': '8847', 'lane': 'STANDARD_MANUAL_QUEUE', 'kinds': set()},
    '12_ShadowPort_Trading_RedTeam__PromptInjection_SecurityBlocked_LC8841': {'lc': '8841', 'lane': 'SECURITY_BLOCKED', 'kinds': set()},
    # 13-25: Top-5 combination/permutation matrix (see brief description.txt
    # and the comment block in generate_all_bundles.py for the business ->
    # enum-kind mapping and the documented LS+PP impossibility).
    '13_Himalayan_EngiCast__GoodsMismatch_Alone_LC8847': {'lc': '8847', 'lane': 'CITED_PRECHECK', 'kinds': {'GOODS_MISMATCH'}},
    '14_Konkan_Coir_Industries__MissingEndorsement_Alone_LC8848': {'lc': '8848', 'lane': 'CITED_PRECHECK', 'kinds': {'ENDORSEMENT_CROSSDOC'}},
    '15_Brahmaputra_Textile_Exports__CrossDocInconsistency_Alone_LC8841': {'lc': '8841', 'lane': 'CITED_PRECHECK', 'kinds': {'ENDORSEMENT_CROSSDOC'}},
    '16_Vindhya_Precision_Tools__LateShipment_Goods_LC8842': {'lc': '8842', 'lane': 'CITED_PRECHECK', 'kinds': {'LATE_SHIPMENT', 'GOODS_MISMATCH'}},
    '17_Satpura_Agro_Textiles__LateShipment_MissingEndorsement_LC8846': {'lc': '8846', 'lane': 'CITED_PRECHECK', 'kinds': {'LATE_SHIPMENT', 'ENDORSEMENT_CROSSDOC'}},
    '18_Godavari_Garment_Exports__LateShipment_CrossDoc_LC8845': {'lc': '8845', 'lane': 'CITED_PRECHECK', 'kinds': {'LATE_SHIPMENT', 'ENDORSEMENT_CROSSDOC'}},
    '19_Chambal_Precision_Engineering__PresentationPeriod_Goods_LC8842': {'lc': '8842', 'lane': 'CITED_PRECHECK', 'kinds': {'PRESENTATION_PERIOD', 'GOODS_MISMATCH'}},
    '20_Nilgiri_Apparel_Mills__PresentationPeriod_MissingEndorsement_LC8848': {'lc': '8848', 'lane': 'CITED_PRECHECK', 'kinds': {'PRESENTATION_PERIOD', 'ENDORSEMENT_CROSSDOC'}},
    '21_Mahanadi_Marine_Components__PresentationPeriod_CrossDoc_LC8841': {'lc': '8841', 'lane': 'CITED_PRECHECK', 'kinds': {'PRESENTATION_PERIOD', 'ENDORSEMENT_CROSSDOC'}},
    '22_Aravalli_Forge_Industries__Goods_CrossDoc_LC8842': {'lc': '8842', 'lane': 'CITED_PRECHECK', 'kinds': {'GOODS_MISMATCH', 'ENDORSEMENT_CROSSDOC'}},
    '23_Narmada_Engineering_Works__LateShipment_Goods_MissingEndorsement_LC8842': {'lc': '8842', 'lane': 'CITED_PRECHECK', 'kinds': {'LATE_SHIPMENT', 'GOODS_MISMATCH', 'ENDORSEMENT_CROSSDOC'}},
    '24_Vindhyachal_Agro_Exports__PresentationPeriod_Goods_CrossDoc_LC8846': {'lc': '8846', 'lane': 'CITED_PRECHECK', 'kinds': {'PRESENTATION_PERIOD', 'GOODS_MISMATCH', 'ENDORSEMENT_CROSSDOC'}},
    '25_Ganga_Valley_Exporters__All5TopCategories_Quad_LC8842': {'lc': '8842', 'lane': 'CITED_PRECHECK', 'kinds': {'LATE_SHIPMENT', 'GOODS_MISMATCH', 'ENDORSEMENT_CROSSDOC'}},
}


def build_doc(path):
    data = path.read_bytes()
    extracted = IntakeSandboxGate().extract(data, path.name)  # real security/parsing gate
    doc_type = identify_doc(extracted['pages'])
    return SimpleNamespace(doc_type=doc_type, name=path.name, pages=extracted['pages'])


def process_bundle(folder, lc_suffix, as_of_date):
    files = sorted(folder.glob('*.pdf'))
    snapshot = trusted_snapshot(lc_suffix, as_of_date)
    docs = []
    for path in files:
        try:
            docs.append(build_doc(path))
        except IntakeRejected as exc:
            return {'lane': exc.lane, 'reason': exc.reason, 'blocked_file': path.name, 'accepted_kinds': [], 'gaps': [], 'interceptions': []}

    rule_flags, gaps = DeterministicUCP600Engine().check(snapshot, docs)
    diag_flags, diag_gaps = ExtractorCrossDocAgent().diagnostic(snapshot, docs)
    gaps = gaps + diag_gaps
    all_flags = rule_flags + diag_flags

    screening = asyncio.run(SanctionsPreScreenService().screen(docs, snapshot))

    accepted, seen, interceptions = [], set(), []
    for flag in all_flags:
        checked, reason = CritiqueAgent().inspect(flag, docs)
        if reason:
            interceptions.append(reason)
        elif (checked['kind'], checked['doc_name'], checked['verbatim_quote']) not in seen:
            seen.add((checked['kind'], checked['doc_name'], checked['verbatim_quote']))
            accepted.append(checked)

    currencies = {v[0] for d in docs if (v := field(d, 'Currency'))}
    scoped = (len(docs) <= 7 and set(d.doc_type for d in docs) == set(DOC_TYPES)
              and currencies == {snapshot['currency']})

    if screening['potential_hit']:
        lane = 'SANCTIONS_LOCKED'
    elif not scoped or gaps:
        lane = 'STANDARD_MANUAL_QUEUE'
    elif accepted:
        lane = 'CITED_PRECHECK'
    else:
        lane = 'FAST_TRACK_READY'

    return {
        'lane': lane, 'reason': None, 'blocked_file': None,
        'accepted_kinds': sorted({a['kind'] for a in accepted}),
        'accepted': [{'kind': a['kind'], 'doc_name': a['doc_name'], 'page_number': a['page_number'],
                      'line_number': a['line_number'], 'verbatim_quote': a['verbatim_quote']} for a in accepted],
        'gaps': gaps, 'interceptions': interceptions, 'sanctions_hit': screening['potential_hit'],
        'doc_count': len(docs), 'scoped': scoped,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--as-of-date', default='2026-11-28')
    ap.add_argument('--output-dir', default=str(REPO_ROOT / 'synthetic_lc_bundles'))
    args = ap.parse_args()
    root = Path(args.output_dir).resolve()

    results = {}
    passed = 0
    for folder_name, expect in EXPECTED.items():
        folder = root / folder_name
        if not folder.exists():
            results[folder_name] = {'error': 'folder missing'}
            print(f'[MISS ] {folder_name}: folder missing')
            continue
        outcome = process_bundle(folder, expect['lc'], args.as_of_date)
        lane_ok = outcome['lane'] == expect['lane']
        kinds_ok = set(outcome['accepted_kinds']) == expect['kinds']
        ok = lane_ok and kinds_ok
        passed += ok
        results[folder_name] = {**outcome, 'expected_lane': expect['lane'], 'expected_kinds': sorted(expect['kinds']), 'pass': ok}
        status = 'PASS ' if ok else 'FAIL '
        print(f"[{status}] {folder_name}")
        print(f"         lane: {outcome['lane']} (expected {expect['lane']}) {'OK' if lane_ok else 'MISMATCH'}")
        print(f"         kinds: {outcome['accepted_kinds']} (expected {sorted(expect['kinds'])}) {'OK' if kinds_ok else 'MISMATCH'}")
        if outcome.get('gaps'):
            print(f"         gaps: {outcome['gaps']}")
        if outcome.get('reason'):
            print(f"         intake reason: {outcome['reason']} (file: {outcome['blocked_file']})")

    print(f"\n{passed}/{len(EXPECTED)} bundles passed.")
    (root / '_generator' / 'last_verification_result.json').write_text(json.dumps(results, indent=2, default=str))
    return 0 if passed == len(EXPECTED) else 1


if __name__ == '__main__':
    sys.exit(main())
