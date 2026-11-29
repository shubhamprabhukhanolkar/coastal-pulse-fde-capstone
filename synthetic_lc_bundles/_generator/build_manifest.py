#!/usr/bin/env python
"""Regenerate manifest.json from last_verification_result.json plus on-disk
file sizes. Keeps the manifest's cited findings/quotes honest and in sync
with whatever the generator last produced -- run this right after
verify_pipeline_compatibility.py, never hand-edit manifest.json.

    backend/.venv/Scripts/python.exe synthetic_lc_bundles/_generator/build_manifest.py
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent

EXPECTED_LC = {
    '01_Tiruppur_Knitwear_Exports__Clean_FastTrack_LC8841': '8841',
    '02_Lotus_Engineering_Works__Clean_FastTrack_LC8847': '8847',
    '03_Southern_Spices_Ltd__Clean_FastTrack_LC8848': '8848',
    '04_Pune_Precision_Auto__Goods_And_BL_Endorsement_LC8842': '8842',
    '05_Coromandel_Textiles__Late_Shipment_Date_LC8846': '8846',
    '06_Kaveri_Cotton_Apparel__Late_Presentation_21Day_Breach_LC8841': '8841',
    '07_Deccan_Valve_And_Pump__Credit_Overdraw_And_Draft_Mismatch_LC8847': '8847',
    '08_Malabar_Agro_Exports__Packing_Weight_And_Unsigned_COO_LC8848': '8848',
    '09_Sahyadri_Forgings_Division__MonthEnd_4_Discrepancy_StressCase_LC8842': '8842',
    '10_OceanStar_Marine_Supplies__Watchlist_Vessel_Sanctions_Lock_LC8845': '8845',
    '11_Indus_Global_Machinery__Out_Of_Scope_9Docs_ManualLane_LC8847': '8847',
    '12_ShadowPort_Trading_RedTeam__PromptInjection_SecurityBlocked_LC8841': '8841',
    '13_Himalayan_EngiCast__GoodsMismatch_Alone_LC8847': '8847',
    '14_Konkan_Coir_Industries__MissingEndorsement_Alone_LC8848': '8848',
    '15_Brahmaputra_Textile_Exports__CrossDocInconsistency_Alone_LC8841': '8841',
    '16_Vindhya_Precision_Tools__LateShipment_Goods_LC8842': '8842',
    '17_Satpura_Agro_Textiles__LateShipment_MissingEndorsement_LC8846': '8846',
    '18_Godavari_Garment_Exports__LateShipment_CrossDoc_LC8845': '8845',
    '19_Chambal_Precision_Engineering__PresentationPeriod_Goods_LC8842': '8842',
    '20_Nilgiri_Apparel_Mills__PresentationPeriod_MissingEndorsement_LC8848': '8848',
    '21_Mahanadi_Marine_Components__PresentationPeriod_CrossDoc_LC8841': '8841',
    '22_Aravalli_Forge_Industries__Goods_CrossDoc_LC8842': '8842',
    '23_Narmada_Engineering_Works__LateShipment_Goods_MissingEndorsement_LC8842': '8842',
    '24_Vindhyachal_Agro_Exports__PresentationPeriod_Goods_CrossDoc_LC8846': '8846',
    '25_Ganga_Valley_Exporters__All5TopCategories_Quad_LC8842': '8842',
}


def main():
    results = json.loads((HERE / 'last_verification_result.json').read_text())
    bundles = []
    for folder_name, lc_suffix in EXPECTED_LC.items():
        r = results[folder_name]
        folder_path = ROOT / folder_name
        files = sorted(folder_path.glob('*.pdf'))
        size_kb = round(sum(f.stat().st_size for f in files) / 1024, 1)
        cited = [{'kind': a['kind'], 'doc_name': a['doc_name'], 'page_number': a['page_number'],
                  'line_number': a['line_number'], 'verbatim_quote': a['verbatim_quote']}
                 for a in r.get('accepted', [])]
        bundles.append({
            'folder': folder_name,
            'source_lc_id_to_select_in_queue_upload': f'LC-2026-{lc_suffix}',
            'file_count': len(files),
            'total_size_kb': size_kb,
            'expected_triage_lane': r['expected_lane'],
            'verified_triage_lane': r['lane'],
            'verified_pass': r['pass'],
            'expected_finding_kinds': r['expected_kinds'],
            'cited_findings': cited,
            'intake_block_reason': r.get('reason'),
            'intake_blocked_file': r.get('blocked_file'),
        })
    manifest = {'generated_as_of_date': '2026-11-28', 'bundles': bundles}
    (ROOT / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
    passed = sum(1 for b in bundles if b['verified_pass'])
    print(f'Wrote manifest.json with {len(bundles)} bundles ({passed} passing).')


if __name__ == '__main__':
    main()
