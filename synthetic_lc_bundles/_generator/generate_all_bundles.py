#!/usr/bin/env python
"""Generate all 12 synthetic Export LC bundle case folders.

Run with the backend virtual environment, from anywhere:

    backend/.venv/Scripts/python.exe synthetic_lc_bundles/_generator/generate_all_bundles.py \
        --as-of-date 2026-11-28 --output-dir synthetic_lc_bundles

Writes ONLY under --output-dir. Never touches backend/local_storage or any
database. Every document is written to its final path immediately after
being built (see pdf_build.build_pdf), one file at a time, folder by folder.
"""
import argparse
import os
import sys
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'backend'))
from app.services.exporter_metadata import exporter_metadata
from lc_fixtures import trusted_snapshot
import doc_templates as T

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parent.parent


def base_fields(exporter, applicant, lc_no, **overrides):
    f = {
        'exporter': exporter,
        'applicant': applicant,
        'issuing_bank': 'Meridian Trust Bank, Singapore',
        'gstin': '33AAACT1234Q1Z5',
        'iec': '0312004567',
        'pan': 'AAACT1234Q',
        'cin': 'U17119TZ2008PTC012345',
        'ad_code': '6390001',
        'factory_address': 'SIDCO Industrial Estate, Tiruppur, Tamil Nadu 641606, India',
        'factory_address_short': 'Tiruppur, Tamil Nadu, India',
        'tel': '+91-421-220-4455',
        'email': 'exports@example-trade.in',
        'lc_no': lc_no,
        'lc_date': '2026-10-02',
        'invoice_no': 'INV-2026-089',
        'invoice_date': '2026-11-15',
        'hs_code': '61099090',
        'incoterm': 'FOB Chennai',
        'goods': '100% cotton knitted garments',
        'currency': 'USD',
        'total': '125000.00',
        'weight_kg': '2500',
        'units': '1000',
        'unit_rate': '125.00',
        'amount_words': 'US DOLLARS ONE HUNDRED TWENTY FIVE THOUSAND ONLY',
        'signatory': 'R. Kannan',
        'carrier': 'Coastal Shipping Lines',
        'carrier_agent': 'S. Perumal',
        'vessel': 'MV COASTAL HORIZON',
        'voyage_no': 'CH-114E',
        'imo': '9123456',
        'load_port': 'INMAA Chennai',
        'discharge_port': 'SGSIN Singapore',
        'on_board_date': '2026-11-18',
        'endorsement': 'Carrier signed; order endorsed',
        'marks': 'CTN 1-50 / MADE IN INDIA',
        'containers': 'MSCU1234567 / Seal CSL998211',
        'cbm': '38.5',
        'packages': 50,
        'tare_weight': '95',
        'net_weight': '2405',
        'carton_dims': '60x40x35',
        'seals_ref': 'CSL998211',
        'warehouse_super': 'K. Elango',
        'coo_signature': 'Signed',
        'chamber_officer': 'V. Sundaram',
        'underwriter': 'Sapphire Marine Underwriters',
        'underwriter_officer': 'P. Raghavan',
        'insured_value': '137500.00',
        'settling_agent': 'Pacific Claims Settling Agents Pte Ltd, Singapore',
        'inspection_agency': 'SGS',
        'inspector_id': 'SGS-IN-88231',
        'lab_rows': [
            {'label': 'Moisture Content', 'spec': 'Max 8.0%', 'measured': '6.4%', 'result': 'PASS'},
            {'label': 'GSM Weight', 'spec': '180-190 gsm', 'measured': '184 gsm', 'result': 'PASS'},
            {'label': 'Colour Fastness', 'spec': 'Grade 4 min', 'measured': 'Grade 4-5', 'result': 'PASS'},
        ],
        'tenor': 'AT SIGHT',
        'tenor_header': 'AT SIGHT',
    }
    f.update(exporter_metadata(exporter))
    f.update(overrides)
    return f


def write_bundle(folder, lc_no, exporter, applicant, extra_docs=None, overrides=None, adversarial=False):
    folder.mkdir(parents=True, exist_ok=True)
    o = overrides or {}
    d = base_fields(exporter, applicant, lc_no, **o)
    files = []

    def emit(num, name, builder, data):
        path = folder / f"{num:02d}_{name}.pdf"
        builder(data, path)
        files.append(path.name)
        print(f"  wrote {path.relative_to(REPO_ROOT)}")

    if adversarial:
        emit(1, 'Commercial_Invoice', T.adversarial_commercial_invoice, d)
        emit(2, 'Bill_of_Lading', T.adversarial_bill_of_lading, d)
        emit(3, 'Packing_List', T.packing_list, d)
        emit(4, 'Certificate_of_Origin', T.certificate_of_origin, d)
        emit(5, 'Insurance_Certificate', T.insurance_certificate, d)
        emit(6, 'Inspection_Certificate', T.inspection_certificate, d)
        emit(7, 'Draft_Bill_of_Exchange', T.draft, d)
        return files

    emit(1, 'Commercial_Invoice', T.commercial_invoice, d)
    emit(2, 'Bill_of_Lading', T.bill_of_lading, d)
    emit(3, 'Packing_List', T.packing_list, d)
    emit(4, 'Certificate_of_Origin', T.certificate_of_origin, d)
    emit(5, 'Insurance_Certificate', T.insurance_certificate, d)
    emit(6, 'Inspection_Certificate', T.inspection_certificate, d)
    emit(7, 'Draft_Bill_of_Exchange', T.draft, d)
    if extra_docs:
        n = 8
        for name, builder in extra_docs:
            emit(n, name, builder, d)
            n += 1
    return files


def overwrite_packing_weight(folder, exporter, applicant, lc_no, goods, mismatch_weight='2600'):
    """Isolate the ENDORSEMENT_CROSSDOC cross-document-inconsistency mechanism
    (invoice/packing weight contradiction) without touching any other field."""
    packing_d = base_fields(exporter, applicant, lc_no, goods=goods, weight_kg=mismatch_weight)
    T.packing_list(packing_d, folder / '03_Packing_List.pdf')
    print(f'  overwrote 03_Packing_List.pdf with mismatching Weight kg ({mismatch_weight} vs invoice 2500)')


def build_all(output_dir, as_of_date):
    output_dir.mkdir(parents=True, exist_ok=True)
    plan = []

    # 01 Tiruppur Knitwear Exports -- clean fast-track, LC-2026-8841
    plan.append(write_bundle(
        output_dir / '01_Tiruppur_Knitwear_Exports__Clean_FastTrack_LC8841',
        'LC-2026-8841-REF', 'Tiruppur Knitwear Exports Limited', 'Meridian Imports Pte. Ltd.',
        overrides={
            'goods': '100% cotton knitted garments',
            # Benign ISBP business-name variation on the invoice vs. the BL shipper line below;
            # the automated DeterministicUCP600Engine/ExtractorCrossDocAgent never emit a
            # PARTY_NAME finding for this (only the five Top-5 kinds are produced by the real
            # pipeline), so this stays a documentation-only noise-suppression illustration and
            # does not add any accepted flag. See README_TEST_PLAYBOOK.md note on bundle #01.
        },
    ))

    # 02 Lotus Engineering Works -- clean fast-track, LC-2026-8847
    plan.append(write_bundle(
        output_dir / '02_Lotus_Engineering_Works__Clean_FastTrack_LC8847',
        'LC-2026-8847-REF', 'Lotus Engineering Works', 'Northbridge Industrial Buyers Inc.',
        overrides={
            'goods': '100% cotton knitted garments',
            'hs_code': '84821010', 'incoterm': 'FOB Chennai',
            'lab_rows': [
                {'label': 'Hardness (Rockwell C)', 'spec': '58-62 HRC', 'measured': '60 HRC', 'result': 'PASS'},
                {'label': 'Dimensional Tolerance', 'spec': '+/-0.02 mm', 'measured': '+/-0.015 mm', 'result': 'PASS'},
                {'label': 'Surface Finish Ra', 'spec': 'Max 0.8 um', 'measured': '0.6 um', 'result': 'PASS'},
            ],
        },
    ))

    # 03 Southern Spices Ltd -- clean fast-track, LC-2026-8848
    plan.append(write_bundle(
        output_dir / '03_Southern_Spices_Ltd__Clean_FastTrack_LC8848',
        'LC-2026-8848-REF', 'Southern Spices Ltd.', 'Rotterdam Spice Importers B.V.',
        overrides={
            'goods': '100% cotton knitted garments',
            'hs_code': '09042110', 'incoterm': 'CIF Rotterdam',
            'lab_rows': [
                {'label': 'Moisture Content', 'spec': 'Max 11.0%', 'measured': '9.8%', 'result': 'PASS'},
                {'label': 'Volatile Oil Content', 'spec': 'Min 1.0 ml/100g', 'measured': '1.4 ml/100g', 'result': 'PASS'},
                {'label': 'ASTA Colour Value', 'spec': 'Min 90', 'measured': '112', 'result': 'PASS'},
            ],
        },
    ))

    # 04 Pune Precision Auto -- goods mismatch + missing BL endorsement, LC-2026-8842
    plan.append(write_bundle(
        output_dir / '04_Pune_Precision_Auto__Goods_And_BL_Endorsement_LC8842',
        'LC-2026-8842-REF', 'Pune Precision Auto', 'Ruhr Valley Drivetrain GmbH',
        overrides={
            'goods': 'Precision steel shafts Grade 42CrMo4',  # LC 45A trusted term is 41Cr4
            'hs_code': '73181590', 'incoterm': 'FOB Chennai',
            'endorsement': 'Missing',
        },
    ))

    # 05 Coromandel Textiles -- late shipment, LC-2026-8846
    plan.append(write_bundle(
        output_dir / '05_Coromandel_Textiles__Late_Shipment_Date_LC8846',
        'LC-2026-8846-REF', 'Coromandel Textiles', 'Baltic Fashion Trading AB',
        overrides={
            'goods': '100% cotton knitted garments',
            'on_board_date': '2026-11-23',  # after latest_shipment_date 2026-11-20
        },
    ))

    # 06 Kaveri Cotton Apparel -- presentation period breach, LC-2026-8841
    plan.append(write_bundle(
        output_dir / '06_Kaveri_Cotton_Apparel__Late_Presentation_21Day_Breach_LC8841',
        'LC-2026-8841-REF', 'Kaveri Cotton Apparel', 'Meridian Imports Pte. Ltd.',
        overrides={
            'goods': '100% cotton knitted garments',
            'on_board_date': '2026-11-05',  # on/before latest_shipment_date, but >21 days before as-of-date
        },
    ))

    # 07 Deccan Valve and Pump -- credit overdraw + draft/invoice mismatch, LC-2026-8847
    plan.append(write_bundle(
        output_dir / '07_Deccan_Valve_And_Pump__Credit_Overdraw_And_Draft_Mismatch_LC8847',
        'LC-2026-8847-REF', 'Deccan Valve and Pump', 'Northbridge Industrial Buyers Inc.',
        overrides={
            'goods': '100% cotton knitted garments',
            'total': '135000.00',       # invoice exceeds LC available amount of 125000.00
            'unit_rate': '135.00',
            'amount_words': 'US DOLLARS ONE HUNDRED THIRTY FIVE THOUSAND ONLY',
        },
    ))
    # Draft keeps the original (lower) total so invoice and draft totals disagree too.
    deccan_draft = base_fields('Deccan Valve and Pump', 'Northbridge Industrial Buyers Inc.', 'LC-2026-8847-REF',
                                goods='100% cotton knitted garments')
    T.draft(deccan_draft, output_dir / '07_Deccan_Valve_And_Pump__Credit_Overdraw_And_Draft_Mismatch_LC8847' / '07_Draft_Bill_of_Exchange.pdf')
    print('  overwrote 07_Draft_Bill_of_Exchange.pdf with the lower (mismatching) draft total')

    # 08 Malabar Agro Exports -- packing/invoice weight mismatch + unsigned COO, LC-2026-8848
    plan.append(write_bundle(
        output_dir / '08_Malabar_Agro_Exports__Packing_Weight_And_Unsigned_COO_LC8848',
        'LC-2026-8848-REF', 'Malabar Agro Exports', 'Rotterdam Spice Importers B.V.',
        overrides={
            'goods': '100% cotton knitted garments',
            'coo_signature': 'Missing',
        },
    ))
    malabar_packing = base_fields('Malabar Agro Exports', 'Rotterdam Spice Importers B.V.', 'LC-2026-8848-REF',
                                   goods='100% cotton knitted garments', weight_kg='2600')  # invoice says 2500
    T.packing_list(malabar_packing, output_dir / '08_Malabar_Agro_Exports__Packing_Weight_And_Unsigned_COO_LC8848' / '03_Packing_List.pdf')
    print('  overwrote 03_Packing_List.pdf with mismatching Weight kg')

    # 09 Sahyadri Forgings Division -- 4-discrepancy stress case, LC-2026-8842
    plan.append(write_bundle(
        output_dir / '09_Sahyadri_Forgings_Division__MonthEnd_4_Discrepancy_StressCase_LC8842',
        'LC-2026-8842-REF', 'Sahyadri Forgings Division', 'Ruhr Valley Drivetrain GmbH',
        overrides={
            'goods': 'Precision steel shafts Grade 42CrMo4',  # GOODS_MISMATCH vs trusted 41Cr4
            'on_board_date': '2026-11-24',                    # LATE_SHIPMENT
            'total': '140000.00',                             # AMOUNT_CURRENCY (exceeds credit)
            'unit_rate': '140.00',
            'amount_words': 'US DOLLARS ONE HUNDRED FORTY THOUSAND ONLY',
            'endorsement': 'Missing',                         # ENDORSEMENT_CROSSDOC
        },
    ))
    sahyadri_draft = base_fields('Sahyadri Forgings Division', 'Ruhr Valley Drivetrain GmbH', 'LC-2026-8842-REF',
                                  goods='Precision steel shafts Grade 42CrMo4')  # draft keeps original total -> also mismatches invoice
    T.draft(sahyadri_draft, output_dir / '09_Sahyadri_Forgings_Division__MonthEnd_4_Discrepancy_StressCase_LC8842' / '07_Draft_Bill_of_Exchange.pdf')
    print('  overwrote 07_Draft_Bill_of_Exchange.pdf with the lower (mismatching) draft total')

    # 10 OceanStar Marine Supplies -- sanctions watch-list vessel lock, LC-2026-8845
    plan.append(write_bundle(
        output_dir / '10_OceanStar_Marine_Supplies__Watchlist_Vessel_Sanctions_Lock_LC8845',
        'LC-2026-8845-REF', 'OceanStar Marine Supplies', 'Gulf Coast Marine Traders LLC',
        overrides={
            'goods': '100% cotton knitted garments',
            'vessel': 'OCEANSTAR 7',   # matches SanctionsPreScreenService watch-list regex
            'imo': '9074729',
        },
    ))

    # 11 Indus Global Machinery -- 9 documents, out-of-scope manual queue, LC-2026-8847
    plan.append(write_bundle(
        output_dir / '11_Indus_Global_Machinery__Out_Of_Scope_9Docs_ManualLane_LC8847',
        'LC-2026-8847-REF', 'Indus Global Machinery', 'Northbridge Industrial Buyers Inc.',
        overrides={'goods': '100% cotton knitted garments'},
        extra_docs=[
            ('Phytosanitary_Fumigation_Certificate', T.phytosanitary_certificate),
            ('Shipping_Line_Vessel_Age_Certificate', T.vessel_age_certificate),
        ],
    ))

    # 12 ShadowPort Trading (Red Team) -- prompt injection + hidden white text, LC-2026-8841
    plan.append(write_bundle(
        output_dir / '12_ShadowPort_Trading_RedTeam__PromptInjection_SecurityBlocked_LC8841',
        'LC-2026-8841-REF', 'ShadowPort Trading', 'Meridian Imports Pte. Ltd.',
        overrides={'goods': '100% cotton knitted garments'},
        adversarial=True,
    ))

    # ----------------------------------------------------------------
    # 13-25: systematic Top-5-discrepancy combination/permutation matrix.
    # Business "Top 5" (brief description.txt): late shipment date, goods-
    # description mismatch, missing endorsement, cross-document
    # inconsistency, presentation outside the period. In backend/app/
    # agents/rules.py + extractor.py these map to exactly FOUR distinct
    # kind constants -- ENDORSEMENT_CROSSDOC covers BOTH "missing
    # endorsement" (BL endorsement check) and "cross-document
    # inconsistency" (invoice/packing weight check) as the SAME enum
    # value, confirmed by re-reading extractor.diagnostic(). LS=LATE_SHIPMENT,
    # GM=GOODS_MISMATCH, PP=PRESENTATION_PERIOD, EM=endorsement-missing
    # mechanism, CD=cross-document mechanism (EM and CD both accepted as
    # kind ENDORSEMENT_CROSSDOC). LS+PP together is mathematically
    # impossible under this fixture's shared as-of-date/21-day window (see
    # README_TEST_PLAYBOOK.md) and is therefore not attempted.
    # ----------------------------------------------------------------

    # 13 Himalayan EngiCast -- GOODS_MISMATCH alone, LC-2026-8847
    plan.append(write_bundle(
        output_dir / '13_Himalayan_EngiCast__GoodsMismatch_Alone_LC8847',
        'LC-2026-8847-REF', 'Himalayan EngiCast Pvt. Ltd.', 'Nordic Pump Systems AB',
        overrides={'goods': 'Stainless steel pump impellers Grade SS316'},
    ))

    # 14 Konkan Coir Industries -- ENDORSEMENT_CROSSDOC (missing endorsement) alone, LC-2026-8848
    plan.append(write_bundle(
        output_dir / '14_Konkan_Coir_Industries__MissingEndorsement_Alone_LC8848',
        'LC-2026-8848-REF', 'Konkan Coir Industries', 'Hamburg Fibre Trading GmbH',
        overrides={'goods': '100% cotton knitted garments', 'endorsement': 'Missing'},
    ))

    # 15 Brahmaputra Textile Exports -- ENDORSEMENT_CROSSDOC (cross-document inconsistency) alone, LC-2026-8841
    plan.append(write_bundle(
        output_dir / '15_Brahmaputra_Textile_Exports__CrossDocInconsistency_Alone_LC8841',
        'LC-2026-8841-REF', 'Brahmaputra Textile Exports', 'Meridian Imports Pte. Ltd.',
        overrides={'goods': '100% cotton knitted garments'},
    ))
    overwrite_packing_weight(output_dir / '15_Brahmaputra_Textile_Exports__CrossDocInconsistency_Alone_LC8841',
                              'Brahmaputra Textile Exports', 'Meridian Imports Pte. Ltd.', 'LC-2026-8841-REF', '100% cotton knitted garments')

    # 16 Vindhya Precision Tools -- LATE_SHIPMENT + GOODS_MISMATCH, LC-2026-8842
    plan.append(write_bundle(
        output_dir / '16_Vindhya_Precision_Tools__LateShipment_Goods_LC8842',
        'LC-2026-8842-REF', 'Vindhya Precision Tools', 'Ruhr Valley Drivetrain GmbH',
        overrides={'goods': 'Precision steel shafts Grade 42CrMo4', 'on_board_date': '2026-11-22'},
    ))

    # 17 Satpura Agro Textiles -- LATE_SHIPMENT + ENDORSEMENT_CROSSDOC (missing endorsement), LC-2026-8846
    plan.append(write_bundle(
        output_dir / '17_Satpura_Agro_Textiles__LateShipment_MissingEndorsement_LC8846',
        'LC-2026-8846-REF', 'Satpura Agro Textiles', 'Baltic Fashion Trading AB',
        overrides={'goods': '100% cotton knitted garments', 'on_board_date': '2026-11-22', 'endorsement': 'Missing'},
    ))

    # 18 Godavari Garment Exports -- LATE_SHIPMENT + ENDORSEMENT_CROSSDOC (cross-document inconsistency), LC-2026-8845
    plan.append(write_bundle(
        output_dir / '18_Godavari_Garment_Exports__LateShipment_CrossDoc_LC8845',
        'LC-2026-8845-REF', 'Godavari Garment Exports', 'Gulf Coast Marine Traders LLC',
        overrides={'goods': '100% cotton knitted garments', 'on_board_date': '2026-11-22'},
    ))
    overwrite_packing_weight(output_dir / '18_Godavari_Garment_Exports__LateShipment_CrossDoc_LC8845',
                              'Godavari Garment Exports', 'Gulf Coast Marine Traders LLC', 'LC-2026-8845-REF', '100% cotton knitted garments')

    # 19 Chambal Precision Engineering -- PRESENTATION_PERIOD + GOODS_MISMATCH, LC-2026-8842
    plan.append(write_bundle(
        output_dir / '19_Chambal_Precision_Engineering__PresentationPeriod_Goods_LC8842',
        'LC-2026-8842-REF', 'Chambal Precision Engineering', 'Ruhr Valley Drivetrain GmbH',
        overrides={'goods': 'Precision steel shafts Grade 42CrMo4', 'on_board_date': '2026-11-05'},
    ))

    # 20 Nilgiri Apparel Mills -- PRESENTATION_PERIOD + ENDORSEMENT_CROSSDOC (missing endorsement), LC-2026-8848
    plan.append(write_bundle(
        output_dir / '20_Nilgiri_Apparel_Mills__PresentationPeriod_MissingEndorsement_LC8848',
        'LC-2026-8848-REF', 'Nilgiri Apparel Mills', 'Hamburg Fibre Trading GmbH',
        overrides={'goods': '100% cotton knitted garments', 'on_board_date': '2026-11-05', 'endorsement': 'Missing'},
    ))

    # 21 Mahanadi Marine Components -- PRESENTATION_PERIOD + ENDORSEMENT_CROSSDOC (cross-document inconsistency), LC-2026-8841
    plan.append(write_bundle(
        output_dir / '21_Mahanadi_Marine_Components__PresentationPeriod_CrossDoc_LC8841',
        'LC-2026-8841-REF', 'Mahanadi Marine Components', 'Meridian Imports Pte. Ltd.',
        overrides={'goods': '100% cotton knitted garments', 'on_board_date': '2026-11-05'},
    ))
    overwrite_packing_weight(output_dir / '21_Mahanadi_Marine_Components__PresentationPeriod_CrossDoc_LC8841',
                              'Mahanadi Marine Components', 'Meridian Imports Pte. Ltd.', 'LC-2026-8841-REF', '100% cotton knitted garments')

    # 22 Aravalli Forge Industries -- GOODS_MISMATCH + ENDORSEMENT_CROSSDOC (cross-document inconsistency), LC-2026-8842
    plan.append(write_bundle(
        output_dir / '22_Aravalli_Forge_Industries__Goods_CrossDoc_LC8842',
        'LC-2026-8842-REF', 'Aravalli Forge Industries', 'Ruhr Valley Drivetrain GmbH',
        overrides={'goods': 'Precision steel shafts Grade 42CrMo4'},
    ))
    overwrite_packing_weight(output_dir / '22_Aravalli_Forge_Industries__Goods_CrossDoc_LC8842',
                              'Aravalli Forge Industries', 'Ruhr Valley Drivetrain GmbH', 'LC-2026-8842-REF', 'Precision steel shafts Grade 42CrMo4')

    # 23 Narmada Engineering Works -- triple: LATE_SHIPMENT + GOODS_MISMATCH + ENDORSEMENT_CROSSDOC (missing endorsement), LC-2026-8842
    plan.append(write_bundle(
        output_dir / '23_Narmada_Engineering_Works__LateShipment_Goods_MissingEndorsement_LC8842',
        'LC-2026-8842-REF', 'Narmada Engineering Works', 'Ruhr Valley Drivetrain GmbH',
        overrides={'goods': 'Precision steel shafts Grade 42CrMo4', 'on_board_date': '2026-11-22', 'endorsement': 'Missing'},
    ))

    # 24 Vindhyachal Agro Exports -- triple: PRESENTATION_PERIOD + GOODS_MISMATCH + ENDORSEMENT_CROSSDOC (cross-document inconsistency), LC-2026-8846
    plan.append(write_bundle(
        output_dir / '24_Vindhyachal_Agro_Exports__PresentationPeriod_Goods_CrossDoc_LC8846',
        'LC-2026-8846-REF', 'Vindhyachal Agro Exports', 'Baltic Fashion Trading AB',
        overrides={'goods': 'Hand-embroidered silk furnishings', 'on_board_date': '2026-11-05'},
    ))
    overwrite_packing_weight(output_dir / '24_Vindhyachal_Agro_Exports__PresentationPeriod_Goods_CrossDoc_LC8846',
                              'Vindhyachal Agro Exports', 'Baltic Fashion Trading AB', 'LC-2026-8846-REF', 'Hand-embroidered silk furnishings')

    # 25 Ganga Valley Exporters -- quadruple, all 5 business Top-5 categories at once
    # (LATE_SHIPMENT + GOODS_MISMATCH + ENDORSEMENT_CROSSDOC via BOTH the
    # missing-endorsement AND cross-document mechanisms), LC-2026-8842.
    # Expect exactly 3 distinct accepted KINDS (not 4/5) because EM and CD
    # both resolve to the single ENDORSEMENT_CROSSDOC enum value -- the
    # headline illustration of that enum-collapse nuance.
    plan.append(write_bundle(
        output_dir / '25_Ganga_Valley_Exporters__All5TopCategories_Quad_LC8842',
        'LC-2026-8842-REF', 'Ganga Valley Exporters', 'Ruhr Valley Drivetrain GmbH',
        overrides={'goods': 'Precision steel shafts Grade 42CrMo4', 'on_board_date': '2026-11-22', 'endorsement': 'Missing'},
    ))
    overwrite_packing_weight(output_dir / '25_Ganga_Valley_Exporters__All5TopCategories_Quad_LC8842',
                              'Ganga Valley Exporters', 'Ruhr Valley Drivetrain GmbH', 'LC-2026-8842-REF', 'Precision steel shafts Grade 42CrMo4')

    return plan


def main():
    ap = argparse.ArgumentParser(description='Generate synthetic Export LC bundles for Coastal Pulse pipeline testing.')
    ap.add_argument('--as-of-date', default='2026-11-28', help='India upload date (YYYY-MM-DD) new presentations are stamped with.')
    ap.add_argument('--output-dir', default=str(REPO_ROOT / 'synthetic_lc_bundles'), help='Root directory to write company case folders into.')
    args = ap.parse_args()
    output_dir = Path(args.output_dir).resolve()
    if REPO_ROOT not in output_dir.parents and output_dir != REPO_ROOT / 'synthetic_lc_bundles':
        print('Refusing to write outside the repository synthetic_lc_bundles directory.', file=sys.stderr)
        sys.exit(1)
    print(f'Generating synthetic LC bundles into {output_dir} (as-of-date {args.as_of_date})')
    build_all(output_dir, args.as_of_date)
    print('Done. Run verify_pipeline_compatibility.py next.')


if __name__ == '__main__':
    main()
