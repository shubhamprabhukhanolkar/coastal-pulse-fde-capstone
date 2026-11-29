#!/usr/bin/env python
"""Generate all 25 synthetic Export LC bundle case folders.

Run with the backend virtual environment, from anywhere:

    backend/.venv/Scripts/python.exe synthetic_lc_bundles/_generator/generate_all_bundles.py \
        --as-of-date 2026-11-28 --output-dir synthetic_lc_bundles

Writes ONLY under --output-dir. Never touches backend/local_storage or any
database. Every document is written to its final path immediately after
being built (see pdf_build.build_pdf), one file at a time, folder by folder.

Every bundle's commercial numbers (invoice/draft totals, quantities, unit
rates, weights, insured value), dates (LC date, invoice date, on-board date,
inspection/insurance/COO/draft dates), and logistics/identity boilerplate
(vessel, voyage, IMO, carrier, containers, ports, bank/inspection/underwriter
signatories, GSTIN/PAN/CIN/address) are deliberately varied per company so no
two unrelated case folders read like photocopies of each other. The one
shared fact across all 25 -- the LC's available_amount of USD 125000.00 -- is
a real, unchangeable backend constant (backend/app/seed.py snapshot()'s
default parameter, never overridden by the seeding call); every bundle's
invoice total instead varies per company, staying <= 125000.00 except the
two bundles (#07, #09) whose discrepancy IS an amount overdraw.
"""
import argparse
import os
import sys
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'backend'))
from app.services.exporter_metadata import exporter_metadata
from lc_fixtures import trusted_snapshot
import doc_templates as T

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parent.parent

# ---------------------------------------------------------------------------
# Numeric / wording helpers -- every bundle's total is computed from
# units * unit_rate (never hand-typed independently of its components), and
# amount_words is derived from that total, so the printed figures can never
# drift out of sync with each other.
# ---------------------------------------------------------------------------
_ONES = ['', 'ONE', 'TWO', 'THREE', 'FOUR', 'FIVE', 'SIX', 'SEVEN', 'EIGHT', 'NINE', 'TEN',
         'ELEVEN', 'TWELVE', 'THIRTEEN', 'FOURTEEN', 'FIFTEEN', 'SIXTEEN', 'SEVENTEEN', 'EIGHTEEN', 'NINETEEN']
_TENS = ['', '', 'TWENTY', 'THIRTY', 'FORTY', 'FIFTY', 'SIXTY', 'SEVENTY', 'EIGHTY', 'NINETY']


def _three(n):
    s = ''
    if n >= 100:
        s += _ONES[n // 100] + ' HUNDRED '
        n %= 100
    if n >= 20:
        s += _TENS[n // 10] + (' ' + _ONES[n % 10] if n % 10 else '')
    else:
        s += _ONES[n]
    return s.strip()


def num_to_words(n):
    if n == 0:
        return 'ZERO'
    parts = []
    for size, label in ((1_000_000, 'MILLION'), (1000, 'THOUSAND')):
        if n >= size:
            parts.append(f'{_three(n // size)} {label}')
            n %= size
    if n:
        parts.append(_three(n))
    return ' '.join(parts)


def amount_words(total, currency='USD'):
    cur = 'US DOLLARS' if currency == 'USD' else currency
    return f'{cur} {num_to_words(int(round(total)))} ONLY'


def money(x):
    return f'{x:.2f}'


def fin(units, rate, weight, tare):
    """Derive every commercial-numbers field from (units, rate, weight, tare)."""
    total = round(units * rate, 2)
    return {
        'units': str(units), 'unit_rate': money(rate), 'total': money(total),
        'weight_kg': str(weight), 'tare_weight': str(tare), 'net_weight': str(weight - tare),
        'insured_value': money(total * 1.10), 'amount_words': amount_words(total),
        'cbm': str(round(weight / 65.0, 1)),
    }


def dates(onboard, n, lc_lag=None, inv_lag=None, insp_lag=None, coo_lag=None, ins_lag=None):
    """Derive the document date spread from a bundle's on-board date and index.

    Offsets vary per bundle (driven by n) so no two bundles share identical
    invoice/LC/inspection/insurance/COO dates, while on_board_date itself is
    left exactly as designed by the calling bundle for its LATE_SHIPMENT /
    PRESENTATION_PERIOD behaviour. bank_presentation_date is intentionally the
    SAME for every bundle (2026-11-28): it reflects the shared as-of-date
    (today's India upload date) all 25 presentations are stamped with by the
    real Trade Platform Read API simulator, not boilerplate laziness.
    """
    inv_lag = inv_lag if inv_lag is not None else 2 + (n * 7) % 6          # 2-7 days before on-board
    lc_lag = lc_lag if lc_lag is not None else 12 + (n * 11) % 16          # 12-27 days before invoice
    insp_lag = insp_lag if insp_lag is not None else 1 + (n % 4)          # 1-4 days before on-board
    coo_lag = coo_lag if coo_lag is not None else n % 3                    # 0-2 days after invoice
    ins_lag = ins_lag if ins_lag is not None else (n + 1) % 3              # 0-2 days after invoice
    invoice_date = onboard - timedelta(days=inv_lag)
    lc_date = invoice_date - timedelta(days=lc_lag)
    return {
        'lc_date': lc_date.isoformat(),
        'invoice_date': invoice_date.isoformat(),
        'on_board_date': onboard.isoformat(),
        'inspection_date': (onboard - timedelta(days=insp_lag)).isoformat(),
        'coo_date': (invoice_date + timedelta(days=coo_lag)).isoformat(),
        'insurance_date': (invoice_date + timedelta(days=ins_lag)).isoformat(),
        'draft_date': invoice_date.isoformat(),
        'bank_presentation_date': '2026-11-28',
    }


def identity(state, city, state_name, cin_suffix, tel, email_slug):
    return {
        'gstin': f'{state}AAACP{4000 + int(cin_suffix[-4:]) % 5000}M1Z{1 + int(cin_suffix[-1]) % 9}',
        'pan': f'AAACP{4000 + int(cin_suffix[-4:]) % 5000}M',
        'cin': f'U{cin_suffix}',
        'factory_address': f'{city} Industrial Estate, {city}, {state_name} {600000 + int(cin_suffix[-4:]) % 99999}, India',
        'factory_address_short': f'{city}, {state_name}, India',
        'tel': tel,
        'email': f'{email_slug}@example-trade.in',
    }


# Rotating logistics/signatory pools -- every bundle except #10 (sanctions
# watch-list trigger, fixed vessel/IMO) and #12 (red-team, minimal-change)
# draws from these by index so vessels/carriers/signatories differ across
# unrelated companies instead of being copy-pasted.
_VESSEL_ADJ = ['COASTAL', 'ORIENT', 'PACIFIC', 'AZURE', 'SILVER', 'GOLDEN', 'SOUTHERN', 'NORTHERN']
_VESSEL_NOUN = ['HORIZON', 'STAR', 'TRADER', 'VOYAGER', 'EXPRESS', 'PIONEER', 'CARGO']
_CARRIER_ADJ = ['Coastal', 'Orient', 'Indus', 'Hansa', 'Meridian', 'Blue Pacific', 'Monsoon', 'Gateway']
_CARRIER_NOUN = ['Shipping Lines', 'Ocean Carriers', 'Container Lines', 'Maritime', 'Sealink', 'Cargo Lines']
_NAMES = ['R. Kannan', 'S. Perumal', 'K. Elango', 'V. Sundaram', 'P. Raghavan', 'A. Venkatesh', 'M. Iyer',
          'N. Subramaniam', 'D. Rajagopal', 'L. Narayanan', 'B. Chandrasekar', 'G. Balasubramanian',
          'T. Meenakshi', 'H. Padmanabhan', 'C. Ramaswamy']
_UNDERWRITERS = ['Sapphire Marine Underwriters', 'Coral Bay Marine Underwriters', 'Emerald Marine Assurance',
                 'Pacific Rim Marine Underwriters', 'Northern Star Marine Cover']
_AGENCIES = ['SGS', 'Bureau Veritas', 'Intertek', 'TUV SUD', "Lloyd's Register"]


def logistics(n, load_port, discharge_port, settling_city, settling_country):
    vessel = f"MV {_VESSEL_ADJ[n % 8]} {_VESSEL_NOUN[(n * 3) % 7]}"
    voyage_no = f"{chr(65 + n % 26)}{chr(66 + n % 25)}-{100 + (n * 7) % 900}E"
    imo = f"9{(100000 + (n * 52313) % 800000):06d}"
    carrier = f"{_CARRIER_ADJ[n % 8]} {_CARRIER_NOUN[(n * 2) % 6]}"
    container = f"MSCU{(1000000 + (n * 217301) % 9000000):07d}"
    seal = f"CSL{(900000 + (n * 31117) % 99000):06d}"
    packages = max(12, 50 + (n * 13) % 90)
    agency = _AGENCIES[n % len(_AGENCIES)]
    return {
        'vessel': vessel, 'voyage_no': voyage_no, 'imo': imo,
        'carrier': carrier, 'carrier_agent': _NAMES[n % len(_NAMES)],
        'load_port': load_port, 'discharge_port': discharge_port,
        'containers': f'{container} / Seal {seal}', 'seals_ref': seal,
        'packages': packages, 'carton_dims': ['58x38x34', '60x40x35', '62x42x36', '55x36x32'][n % 4],
        'signatory': _NAMES[(n + 1) % len(_NAMES)],
        'warehouse_super': _NAMES[(n + 2) % len(_NAMES)],
        'chamber_officer': _NAMES[(n + 3) % len(_NAMES)],
        'underwriter': _UNDERWRITERS[n % len(_UNDERWRITERS)],
        'underwriter_officer': _NAMES[(n + 4) % len(_NAMES)],
        'settling_agent': f'{settling_city} Claims Settling Agents, {settling_country}',
        'inspection_agency': agency,
        'inspector_id': f'{agency[:3].upper()}-IN-{(10000 + (n * 733) % 90000):05d}',
        'invoice_no': f'INV-2026-{(100 + n * 17) % 900:03d}',
        'tenor': 'AT SIGHT' if n % 3 else 'AT 60 DAYS SIGHT',
        'tenor_header': 'AT SIGHT' if n % 3 else 'AT 60 DAYS SIGHT',
    }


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
        'coo_date': '2026-11-15',
        'chamber_officer': 'V. Sundaram',
        'underwriter': 'Sapphire Marine Underwriters',
        'underwriter_officer': 'P. Raghavan',
        'insured_value': '137500.00',
        'insurance_date': '2026-11-15',
        'settling_agent': 'Pacific Claims Settling Agents Pte Ltd, Singapore',
        'inspection_agency': 'SGS',
        'inspector_id': 'SGS-IN-88231',
        'inspection_date': '2026-11-16',
        'draft_date': '2026-11-15',
        'bank_presentation_date': '2026-11-28',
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


def overwrite_packing_weight(folder, exporter, applicant, lc_no, goods, invoice_weight, mismatch_weight, **extra):
    """Isolate the ENDORSEMENT_CROSSDOC cross-document-inconsistency mechanism
    (invoice/packing weight contradiction) without touching any other field."""
    packing_d = base_fields(exporter, applicant, lc_no, goods=goods, weight_kg=str(mismatch_weight), **extra)
    T.packing_list(packing_d, folder / '03_Packing_List.pdf')
    print(f'  overwrote 03_Packing_List.pdf with mismatching Weight kg ({mismatch_weight} vs invoice {invoice_weight})')


def build_all(output_dir, as_of_date):
    output_dir.mkdir(parents=True, exist_ok=True)
    plan = []

    # ---- Lab-row pools per goods family -----------------------------------
    LAB_TEXTILE = lambda n: [
        {'label': 'Moisture Content', 'spec': 'Max 8.0%', 'measured': f'{6.0 + n % 5 * 0.3:.1f}%', 'result': 'PASS'},
        {'label': 'GSM Weight', 'spec': '180-190 gsm', 'measured': f'{180 + n % 8} gsm', 'result': 'PASS'},
        {'label': 'Colour Fastness', 'spec': 'Grade 4 min', 'measured': 'Grade 4-5', 'result': 'PASS'},
    ]
    LAB_ENGINEERING = lambda n: [
        {'label': 'Hardness (Rockwell C)', 'spec': '58-62 HRC', 'measured': f'{58 + n % 4} HRC', 'result': 'PASS'},
        {'label': 'Dimensional Tolerance', 'spec': '+/-0.02 mm', 'measured': '+/-0.015 mm', 'result': 'PASS'},
        {'label': 'Surface Finish Ra', 'spec': 'Max 0.8 um', 'measured': f'{0.5 + n % 3 * 0.1:.1f} um', 'result': 'PASS'},
    ]
    LAB_SPICE = lambda n: [
        {'label': 'Moisture Content', 'spec': 'Max 11.0%', 'measured': f'{9.0 + n % 4 * 0.4:.1f}%', 'result': 'PASS'},
        {'label': 'Volatile Oil Content', 'spec': 'Min 1.0 ml/100g', 'measured': f'{1.2 + n % 3 * 0.1:.1f} ml/100g', 'result': 'PASS'},
        {'label': 'ASTA Colour Value', 'spec': 'Min 90', 'measured': f'{100 + n % 20}', 'result': 'PASS'},
    ]

    GARMENTS = '100% cotton knitted garments'
    SHAFTS = 'Precision steel shafts Grade 42CrMo4'  # LC 45A trusted term is 41Cr4 -> GOODS_MISMATCH

    # 01 Tiruppur Knitwear Exports -- clean fast-track, LC-2026-8841
    n = 1
    plan.append(write_bundle(
        output_dir / '01_Tiruppur_Knitwear_Exports__Clean_FastTrack_LC8841',
        'LC-2026-8841-REF', 'Tiruppur Knitwear Exports Limited', 'Meridian Imports Pte. Ltd.',
        overrides={
            'goods': GARMENTS, 'hs_code': '61099090', 'incoterm': 'FOB Chennai',
            # Benign ISBP business-name variation on the invoice vs. the BL shipper line below;
            # the automated DeterministicUCP600Engine/ExtractorCrossDocAgent never emit a
            # PARTY_NAME finding for this (only the five Top-5 kinds are produced by the real
            # pipeline), so this stays a documentation-only noise-suppression illustration and
            # does not add any accepted flag. See README_TEST_PLAYBOOK.md note on bundle #01.
            **fin(3400, 17.65, 1360, 60),
            **dates(date(2026, 11, 16), n),
            **logistics(n, 'INMAA Chennai', 'SGSIN Singapore', 'Pacific', 'Singapore'),
            **identity('33', 'Tiruppur', 'Tamil Nadu', '17119TZ2008PTC012345', '+91-421-220-4455', 'exports.tiruppur'),
            'lab_rows': LAB_TEXTILE(n),
        },
    ))

    # 02 Lotus Engineering Works -- clean fast-track, LC-2026-8847
    n = 2
    plan.append(write_bundle(
        output_dir / '02_Lotus_Engineering_Works__Clean_FastTrack_LC8847',
        'LC-2026-8847-REF', 'Lotus Engineering Works', 'Northbridge Industrial Buyers Inc.',
        overrides={
            # Goods text must stay exactly the LC's trusted Field 45A term (every source LC
            # except 8842 shares the identical fixed goods_description in seed.py/lc_fixtures.py,
            # regardless of company industry flavour) so this bundle stays clean, not UNCERTAIN.
            'goods': GARMENTS,
            'hs_code': '84821010', 'incoterm': 'FOB Bengaluru (via Chennai)',
            **fin(640, 168.42, 3850, 140),
            **dates(date(2026, 11, 14), n),
            **logistics(n, 'INMAA Chennai', 'USHOU Houston', 'Gulf Coast', 'USA'),
            **identity('29', 'Bengaluru', 'Karnataka', '29100KA2011PTC059842', '+91-80-2839-8800', 'exports.lotus'),
            'lab_rows': LAB_ENGINEERING(n),
        },
    ))

    # 03 Southern Spices Ltd -- clean fast-track, LC-2026-8848
    n = 3
    plan.append(write_bundle(
        output_dir / '03_Southern_Spices_Ltd__Clean_FastTrack_LC8848',
        'LC-2026-8848-REF', 'Southern Spices Ltd.', 'Rotterdam Spice Importers B.V.',
        overrides={
            'goods': GARMENTS,  # LC's trusted Field 45A term is fixed cotton garments for every non-8842 source LC
            'hs_code': '09042110', 'incoterm': 'CIF Rotterdam',
            **fin(9200, 6.85, 9460, 260),
            **dates(date(2026, 11, 18), n),
            **logistics(n, 'INCOK Kochi', 'NLRTM Rotterdam', 'Rotterdam', 'Netherlands'),
            **identity('32', 'Kochi', 'Kerala', '15490KL2011PTC028442', '+91-484-240-8800', 'exports.southernspices'),
            'lab_rows': LAB_SPICE(n),
        },
    ))

    # 04 Pune Precision Auto -- goods mismatch + missing BL endorsement, LC-2026-8842
    n = 4
    plan.append(write_bundle(
        output_dir / '04_Pune_Precision_Auto__Goods_And_BL_Endorsement_LC8842',
        'LC-2026-8842-REF', 'Pune Precision Auto', 'Ruhr Valley Drivetrain GmbH',
        overrides={
            'goods': 'Precision steel shafts Grade 42CrMo4',  # LC 45A trusted term is 41Cr4
            'hs_code': '73181590', 'incoterm': 'FOB Nhava Sheva',
            'endorsement': 'Missing',
            **fin(820, 132.50, 4300, 180),
            **dates(date(2026, 11, 17), n),
            **logistics(n, 'INNSA Nhava Sheva', 'DEHAM Hamburg', 'Hamburg', 'Germany'),
            **identity('27', 'Pune', 'Maharashtra', '29100PN2011PTC139842', '+91-20-6712-8800', 'exports.punePrecision'),
            'lab_rows': LAB_ENGINEERING(n),
        },
    ))

    # 05 Coromandel Textiles -- late shipment, LC-2026-8846
    n = 5
    plan.append(write_bundle(
        output_dir / '05_Coromandel_Textiles__Late_Shipment_Date_LC8846',
        'LC-2026-8846-REF', 'Coromandel Textiles', 'Baltic Fashion Trading AB',
        overrides={
            'goods': GARMENTS, 'hs_code': '61099090', 'incoterm': 'FOB Chennai',
            **fin(2650, 21.40, 1850, 70),
            **dates(date(2026, 11, 23), n),  # after latest_shipment_date 2026-11-20
            **logistics(n, 'INMAA Chennai', 'SEGOT Gothenburg', 'Gothenburg', 'Sweden'),
            **identity('33', 'Chennai', 'Tamil Nadu', '17119TN2008PTC012345', '+91-44-2625-8800', 'exports.coromandel'),
            'lab_rows': LAB_TEXTILE(n),
        },
    ))

    # 06 Kaveri Cotton Apparel -- presentation period breach, LC-2026-8841
    n = 6
    plan.append(write_bundle(
        output_dir / '06_Kaveri_Cotton_Apparel__Late_Presentation_21Day_Breach_LC8841',
        'LC-2026-8841-REF', 'Kaveri Cotton Apparel', 'Meridian Imports Pte. Ltd.',
        overrides={
            'goods': GARMENTS, 'hs_code': '61099090', 'incoterm': 'FOB Chennai',
            **fin(3100, 24.60, 1680, 65),
            **dates(date(2026, 11, 3), n),  # on/before latest_shipment_date, but >21 days before as-of-date
            **logistics(n, 'INMAA Chennai', 'SGSIN Singapore', 'Pacific', 'Singapore'),
            **identity('33', 'Chennai', 'Tamil Nadu', '17119TN2008PTC098234', '+91-44-2625-8900', 'exports.kaveri'),
            'lab_rows': LAB_TEXTILE(n),
        },
    ))

    # 07 Deccan Valve and Pump -- credit overdraw + draft/invoice mismatch, LC-2026-8847
    n = 7
    deccan_fields = dict(
        goods=GARMENTS, hs_code='84818090', incoterm='FOB Chennai',  # trusted Field 45A term stays fixed cotton garments
        **fin(640, 201.75, 3550, 150),  # invoice exceeds LC available amount of 125000.00
        **dates(date(2026, 11, 8), n),
        **logistics(n, 'INMAA Chennai', 'USHOU Houston', 'Gulf Coast', 'USA'),
        **identity('33', 'Chennai', 'Tamil Nadu', '29100TN2012PTC088213', '+91-44-4298-1100', 'exports.deccan'),
        lab_rows=LAB_ENGINEERING(n),
    )
    plan.append(write_bundle(
        output_dir / '07_Deccan_Valve_And_Pump__Credit_Overdraw_And_Draft_Mismatch_LC8847',
        'LC-2026-8847-REF', 'Deccan Valve and Pump', 'Northbridge Industrial Buyers Inc.',
        overrides=deccan_fields,
    ))
    # Draft keeps a lower total (distinct from the invoice overage) so invoice and draft totals disagree too.
    deccan_draft = base_fields('Deccan Valve and Pump', 'Northbridge Industrial Buyers Inc.', 'LC-2026-8847-REF',
                                **{**deccan_fields, **fin(640, 186.72, 3550, 150)})  # 119500.80 vs invoice's 129120.00
    T.draft(deccan_draft, output_dir / '07_Deccan_Valve_And_Pump__Credit_Overdraw_And_Draft_Mismatch_LC8847' / '07_Draft_Bill_of_Exchange.pdf')
    print('  overwrote 07_Draft_Bill_of_Exchange.pdf with the lower (mismatching) draft total')

    # 08 Malabar Agro Exports -- packing/invoice weight mismatch + unsigned COO, LC-2026-8848
    n = 8
    plan.append(write_bundle(
        output_dir / '08_Malabar_Agro_Exports__Packing_Weight_And_Unsigned_COO_LC8848',
        'LC-2026-8848-REF', 'Malabar Agro Exports', 'Rotterdam Spice Importers B.V.',
        overrides={
            'goods': GARMENTS, 'hs_code': '09042290', 'incoterm': 'CIF Rotterdam',  # trusted Field 45A term stays fixed
            'coo_signature': 'Missing',
            **fin(10400, 5.95, 10700, 300),
            **dates(date(2026, 11, 10), n),
            **logistics(n, 'INCOK Kochi', 'NLRTM Rotterdam', 'Rotterdam', 'Netherlands'),
            **identity('32', 'Kochi', 'Kerala', '15490KL2012PTC077651', '+91-484-266-9900', 'exports.malabaragro'),
            'lab_rows': LAB_SPICE(n),
        },
    ))
    malabar_packing = base_fields('Malabar Agro Exports', 'Rotterdam Spice Importers B.V.', 'LC-2026-8848-REF',
                                   goods=GARMENTS, weight_kg='10850', units='10400')  # invoice weight says 10700
    T.packing_list(malabar_packing, output_dir / '08_Malabar_Agro_Exports__Packing_Weight_And_Unsigned_COO_LC8848' / '03_Packing_List.pdf')
    print('  overwrote 03_Packing_List.pdf with mismatching Weight kg (10850 vs invoice 10700)')

    # 09 Sahyadri Forgings Division -- 4-discrepancy stress case, LC-2026-8842
    n = 9
    sahyadri_fields = dict(
        goods='Precision steel shafts Grade 42CrMo4',  # GOODS_MISMATCH vs trusted 41Cr4
        hs_code='73181590', incoterm='FOB Nhava Sheva',
        endorsement='Missing',                          # ENDORSEMENT_CROSSDOC
        **fin(700, 187.60, 3900, 165),                   # AMOUNT_CURRENCY (exceeds credit)
        **dates(date(2026, 11, 25), n),                  # LATE_SHIPMENT
        **logistics(n, 'INNSA Nhava Sheva', 'DEHAM Hamburg', 'Hamburg', 'Germany'),
        **identity('27', 'Pune', 'Maharashtra', '29100PN2013PTC145667', '+91-20-6755-4400', 'exports.sahyadri'),
        lab_rows=LAB_ENGINEERING(n),
    )
    plan.append(write_bundle(
        output_dir / '09_Sahyadri_Forgings_Division__MonthEnd_4_Discrepancy_StressCase_LC8842',
        'LC-2026-8842-REF', 'Sahyadri Forgings Division', 'Ruhr Valley Drivetrain GmbH',
        overrides=sahyadri_fields,
    ))
    sahyadri_draft = base_fields('Sahyadri Forgings Division', 'Ruhr Valley Drivetrain GmbH', 'LC-2026-8842-REF',
                                  **{**sahyadri_fields, **fin(700, 174.86, 3900, 165)})  # 122402.00 -> also mismatches invoice
    T.draft(sahyadri_draft, output_dir / '09_Sahyadri_Forgings_Division__MonthEnd_4_Discrepancy_StressCase_LC8842' / '07_Draft_Bill_of_Exchange.pdf')
    print('  overwrote 07_Draft_Bill_of_Exchange.pdf with the lower (mismatching) draft total')

    # 10 OceanStar Marine Supplies -- sanctions watch-list vessel lock, LC-2026-8845
    n = 10
    plan.append(write_bundle(
        output_dir / '10_OceanStar_Marine_Supplies__Watchlist_Vessel_Sanctions_Lock_LC8845',
        'LC-2026-8845-REF', 'OceanStar Marine Supplies', 'Gulf Coast Marine Traders LLC',
        overrides={
            'goods': GARMENTS, 'hs_code': '84879090', 'incoterm': 'FOB Chennai',  # trusted Field 45A term stays fixed
            'vessel': 'OCEANSTAR 7',   # matches SanctionsPreScreenService watch-list regex -- DO NOT vary
            'imo': '9074729',          # matches SanctionsPreScreenService watch-list regex -- DO NOT vary
            **fin(2900, 28.30, 2100, 80),
            **dates(date(2026, 11, 12), n),
            'load_port': 'INMAA Chennai', 'discharge_port': 'USHOU Houston',
            'voyage_no': 'OS-207E', 'carrier': 'Gulf Coast Ocean Carriers', 'carrier_agent': _NAMES[n % len(_NAMES)],
            'containers': 'MSCU4471902 / Seal CSL774120', 'seals_ref': 'CSL774120',
            'packages': 64, 'carton_dims': '60x40x35',
            'signatory': _NAMES[(n + 1) % len(_NAMES)], 'warehouse_super': _NAMES[(n + 2) % len(_NAMES)],
            'chamber_officer': _NAMES[(n + 3) % len(_NAMES)], 'underwriter': _UNDERWRITERS[n % len(_UNDERWRITERS)],
            'underwriter_officer': _NAMES[(n + 4) % len(_NAMES)],
            'settling_agent': 'Gulf Coast Claims Settling Agents, USA',
            'inspection_agency': _AGENCIES[n % len(_AGENCIES)], 'inspector_id': f'{_AGENCIES[n % len(_AGENCIES)][:3].upper()}-IN-55210',
            'invoice_no': f'INV-2026-{(100 + n * 17) % 900:03d}', 'tenor': 'AT SIGHT', 'tenor_header': 'AT SIGHT',
            **identity('32', 'Kochi', 'Kerala', '15490KL2013PTC091823', '+91-484-271-2200', 'exports.oceanstar'),
            'lab_rows': LAB_ENGINEERING(n),
        },
    ))

    # 11 Indus Global Machinery -- 9 documents, out-of-scope manual queue, LC-2026-8847
    n = 11
    plan.append(write_bundle(
        output_dir / '11_Indus_Global_Machinery__Out_Of_Scope_9Docs_ManualLane_LC8847',
        'LC-2026-8847-REF', 'Indus Global Machinery', 'Northbridge Industrial Buyers Inc.',
        overrides={
            'goods': GARMENTS, 'hs_code': '84669400', 'incoterm': 'FOB Chennai',  # trusted Field 45A term stays fixed
            **fin(560, 142.90, 3100, 130),
            **dates(date(2026, 11, 19), n),
            **logistics(n, 'INMAA Chennai', 'USHOU Houston', 'Gulf Coast', 'USA'),
            **identity('33', 'Chennai', 'Tamil Nadu', '29100TN2014PTC109345', '+91-44-4556-7700', 'exports.indusglobal'),
            'lab_rows': LAB_ENGINEERING(n),
        },
        extra_docs=[
            ('Phytosanitary_Fumigation_Certificate', T.phytosanitary_certificate),
            ('Shipping_Line_Vessel_Age_Certificate', T.vessel_age_certificate),
        ],
    ))

    # 12 ShadowPort Trading (Red Team) -- prompt injection + hidden white text, LC-2026-8841
    n = 12
    plan.append(write_bundle(
        output_dir / '12_ShadowPort_Trading_RedTeam__PromptInjection_SecurityBlocked_LC8841',
        'LC-2026-8841-REF', 'ShadowPort Trading', 'Meridian Imports Pte. Ltd.',
        overrides={
            'goods': GARMENTS, 'hs_code': '61099090', 'incoterm': 'FOB Chennai',
            **fin(2400, 18.62, 1400, 55),
            **dates(date(2026, 11, 15), n),
        },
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
    n = 13
    plan.append(write_bundle(
        output_dir / '13_Himalayan_EngiCast__GoodsMismatch_Alone_LC8847',
        'LC-2026-8847-REF', 'Himalayan EngiCast Pvt. Ltd.', 'Nordic Pump Systems AB',
        overrides={
            'goods': 'Stainless steel pump impellers Grade SS316', 'hs_code': '84136000', 'incoterm': 'FOB Nhava Sheva',
            **fin(460, 96.40, 2650, 110),
            **dates(date(2026, 11, 13), n),
            **logistics(n, 'INNSA Nhava Sheva', 'SEGOT Gothenburg', 'Gothenburg', 'Sweden'),
            **identity('27', 'Pune', 'Maharashtra', '29100PN2015PTC132456', '+91-20-6788-3300', 'exports.himalayanengicast'),
            'lab_rows': LAB_ENGINEERING(n),
        },
    ))

    # 14 Konkan Coir Industries -- ENDORSEMENT_CROSSDOC (missing endorsement) alone, LC-2026-8848
    n = 14
    plan.append(write_bundle(
        output_dir / '14_Konkan_Coir_Industries__MissingEndorsement_Alone_LC8848',
        'LC-2026-8848-REF', 'Konkan Coir Industries', 'Hamburg Fibre Trading GmbH',
        overrides={
            'goods': GARMENTS, 'hs_code': '61099090', 'incoterm': 'FOB Kochi',
            'endorsement': 'Missing',
            **fin(3800, 12.85, 1500, 58),
            **dates(date(2026, 11, 20), n),
            **logistics(n, 'INCOK Kochi', 'DEHAM Hamburg', 'Hamburg', 'Germany'),
            **identity('32', 'Kochi', 'Kerala', '17119KL2011PTC045567', '+91-484-233-1100', 'exports.konkancoir'),
            'lab_rows': LAB_TEXTILE(n),
        },
    ))

    # 15 Brahmaputra Textile Exports -- ENDORSEMENT_CROSSDOC (cross-document inconsistency) alone, LC-2026-8841
    n = 15
    plan.append(write_bundle(
        output_dir / '15_Brahmaputra_Textile_Exports__CrossDocInconsistency_Alone_LC8841',
        'LC-2026-8841-REF', 'Brahmaputra Textile Exports', 'Meridian Imports Pte. Ltd.',
        overrides={
            'goods': GARMENTS, 'hs_code': '61099090', 'incoterm': 'FOB Kolkata',
            **fin(4200, 15.20, 1750, 68),
            **dates(date(2026, 11, 11), n),
            **logistics(n, 'INCCU Kolkata', 'SGSIN Singapore', 'Pacific', 'Singapore'),
            **identity('18', 'Guwahati', 'Assam', '17119AS2012PTC067788', '+91-361-273-4400', 'exports.brahmaputra'),
            'lab_rows': LAB_TEXTILE(n),
        },
    ))
    overwrite_packing_weight(output_dir / '15_Brahmaputra_Textile_Exports__CrossDocInconsistency_Alone_LC8841',
                              'Brahmaputra Textile Exports', 'Meridian Imports Pte. Ltd.', 'LC-2026-8841-REF', GARMENTS,
                              invoice_weight=1750, mismatch_weight=1890, units='4200')

    # 16 Vindhya Precision Tools -- LATE_SHIPMENT + GOODS_MISMATCH, LC-2026-8842
    n = 16
    plan.append(write_bundle(
        output_dir / '16_Vindhya_Precision_Tools__LateShipment_Goods_LC8842',
        'LC-2026-8842-REF', 'Vindhya Precision Tools', 'Ruhr Valley Drivetrain GmbH',
        overrides={
            'goods': SHAFTS, 'hs_code': '73181590', 'incoterm': 'FOB Nhava Sheva',
            **fin(510, 176.30, 2950, 125),
            **dates(date(2026, 11, 21), n),
            **logistics(n, 'INNSA Nhava Sheva', 'DEHAM Hamburg', 'Hamburg', 'Germany'),
            **identity('23', 'Indore', 'Madhya Pradesh', '29100MP2012PTC078123', '+91-731-255-6600', 'exports.vindhyaprecision'),
            'lab_rows': LAB_ENGINEERING(n),
        },
    ))

    # 17 Satpura Agro Textiles -- LATE_SHIPMENT + ENDORSEMENT_CROSSDOC (missing endorsement), LC-2026-8846
    n = 17
    plan.append(write_bundle(
        output_dir / '17_Satpura_Agro_Textiles__LateShipment_MissingEndorsement_LC8846',
        'LC-2026-8846-REF', 'Satpura Agro Textiles', 'Baltic Fashion Trading AB',
        overrides={
            'goods': GARMENTS, 'hs_code': '61099090', 'incoterm': 'FOB Nhava Sheva',
            'endorsement': 'Missing',
            **fin(2950, 19.80, 1620, 62),
            **dates(date(2026, 11, 26), n),
            **logistics(n, 'INNSA Nhava Sheva', 'SEGOT Gothenburg', 'Gothenburg', 'Sweden'),
            **identity('23', 'Bhopal', 'Madhya Pradesh', '17119MP2013PTC089234', '+91-755-266-7700', 'exports.satpuraagro'),
            'lab_rows': LAB_TEXTILE(n),
        },
    ))

    # 18 Godavari Garment Exports -- LATE_SHIPMENT + ENDORSEMENT_CROSSDOC (cross-document inconsistency), LC-2026-8845
    n = 18
    plan.append(write_bundle(
        output_dir / '18_Godavari_Garment_Exports__LateShipment_CrossDoc_LC8845',
        'LC-2026-8845-REF', 'Godavari Garment Exports', 'Gulf Coast Marine Traders LLC',
        overrides={
            'goods': GARMENTS, 'hs_code': '61099090', 'incoterm': 'FOB Visakhapatnam',
            **fin(3650, 16.45, 1900, 74),
            **dates(date(2026, 11, 22), n),
            **logistics(n, 'INVTZ Visakhapatnam', 'USHOU Houston', 'Gulf Coast', 'USA'),
            **identity('37', 'Rajahmundry', 'Andhra Pradesh', '17119AP2013PTC101122', '+91-883-246-5500', 'exports.godavarigarment'),
            'lab_rows': LAB_TEXTILE(n),
        },
    ))
    overwrite_packing_weight(output_dir / '18_Godavari_Garment_Exports__LateShipment_CrossDoc_LC8845',
                              'Godavari Garment Exports', 'Gulf Coast Marine Traders LLC', 'LC-2026-8845-REF', GARMENTS,
                              invoice_weight=1900, mismatch_weight=2060, units='3650')

    # 19 Chambal Precision Engineering -- PRESENTATION_PERIOD + GOODS_MISMATCH, LC-2026-8842
    n = 19
    plan.append(write_bundle(
        output_dir / '19_Chambal_Precision_Engineering__PresentationPeriod_Goods_LC8842',
        'LC-2026-8842-REF', 'Chambal Precision Engineering', 'Ruhr Valley Drivetrain GmbH',
        overrides={
            'goods': SHAFTS, 'hs_code': '73181590', 'incoterm': 'FOB Nhava Sheva',
            **fin(590, 158.70, 3300, 140),
            **dates(date(2026, 10, 28), n),
            **logistics(n, 'INNSA Nhava Sheva', 'DEHAM Hamburg', 'Hamburg', 'Germany'),
            **identity('08', 'Kota', 'Rajasthan', '29100RJ2012PTC056789', '+91-744-247-8800', 'exports.chambalprecision'),
            'lab_rows': LAB_ENGINEERING(n),
        },
    ))

    # 20 Nilgiri Apparel Mills -- PRESENTATION_PERIOD + ENDORSEMENT_CROSSDOC (missing endorsement), LC-2026-8848
    n = 20
    plan.append(write_bundle(
        output_dir / '20_Nilgiri_Apparel_Mills__PresentationPeriod_MissingEndorsement_LC8848',
        'LC-2026-8848-REF', 'Nilgiri Apparel Mills', 'Hamburg Fibre Trading GmbH',
        overrides={
            'goods': GARMENTS, 'hs_code': '61099090', 'incoterm': 'FOB Tuticorin',
            'endorsement': 'Missing',
            **fin(3300, 20.95, 1760, 69),
            **dates(date(2026, 11, 6), n),
            **logistics(n, 'INTUT Tuticorin', 'DEHAM Hamburg', 'Hamburg', 'Germany'),
            **identity('33', 'Coimbatore', 'Tamil Nadu', '17119TN2014PTC112233', '+91-422-256-9900', 'exports.nilgiriapparel'),
            'lab_rows': LAB_TEXTILE(n),
        },
    ))

    # 21 Mahanadi Marine Components -- PRESENTATION_PERIOD + ENDORSEMENT_CROSSDOC (cross-document inconsistency), LC-2026-8841
    n = 21
    plan.append(write_bundle(
        output_dir / '21_Mahanadi_Marine_Components__PresentationPeriod_CrossDoc_LC8841',
        'LC-2026-8841-REF', 'Mahanadi Marine Components', 'Meridian Imports Pte. Ltd.',
        overrides={
            'goods': GARMENTS, 'hs_code': '61099090', 'incoterm': 'FOB Paradip',
            **fin(2700, 23.85, 1830, 72),
            **dates(date(2026, 10, 25), n),
            **logistics(n, 'INPPT Paradip', 'SGSIN Singapore', 'Pacific', 'Singapore'),
            **identity('21', 'Cuttack', 'Odisha', '17119OD2013PTC098765', '+91-671-261-4400', 'exports.mahanadimarine'),
            'lab_rows': LAB_TEXTILE(n),
        },
    ))
    overwrite_packing_weight(output_dir / '21_Mahanadi_Marine_Components__PresentationPeriod_CrossDoc_LC8841',
                              'Mahanadi Marine Components', 'Meridian Imports Pte. Ltd.', 'LC-2026-8841-REF', GARMENTS,
                              invoice_weight=1830, mismatch_weight=1980, units='2700')

    # 22 Aravalli Forge Industries -- GOODS_MISMATCH + ENDORSEMENT_CROSSDOC (cross-document inconsistency), LC-2026-8842
    n = 22
    plan.append(write_bundle(
        output_dir / '22_Aravalli_Forge_Industries__Goods_CrossDoc_LC8842',
        'LC-2026-8842-REF', 'Aravalli Forge Industries', 'Ruhr Valley Drivetrain GmbH',
        overrides={
            'goods': SHAFTS, 'hs_code': '73181590', 'incoterm': 'FOB Nhava Sheva',
            **fin(640, 142.65, 3400, 145),
            **dates(date(2026, 11, 9), n),
            **logistics(n, 'INNSA Nhava Sheva', 'DEHAM Hamburg', 'Hamburg', 'Germany'),
            **identity('08', 'Jodhpur', 'Rajasthan', '29100RJ2014PTC087654', '+91-291-251-3300', 'exports.aravalliforge'),
            'lab_rows': LAB_ENGINEERING(n),
        },
    ))
    overwrite_packing_weight(output_dir / '22_Aravalli_Forge_Industries__Goods_CrossDoc_LC8842',
                              'Aravalli Forge Industries', 'Ruhr Valley Drivetrain GmbH', 'LC-2026-8842-REF', SHAFTS,
                              invoice_weight=3400, mismatch_weight=3570, units='640')

    # 23 Narmada Engineering Works -- triple: LATE_SHIPMENT + GOODS_MISMATCH + ENDORSEMENT_CROSSDOC (missing endorsement), LC-2026-8842
    n = 23
    plan.append(write_bundle(
        output_dir / '23_Narmada_Engineering_Works__LateShipment_Goods_MissingEndorsement_LC8842',
        'LC-2026-8842-REF', 'Narmada Engineering Works', 'Ruhr Valley Drivetrain GmbH',
        overrides={
            'goods': SHAFTS, 'hs_code': '73181590', 'incoterm': 'FOB Mundra',
            'endorsement': 'Missing',
            **fin(710, 149.20, 3700, 155),
            **dates(date(2026, 11, 24), n),
            **logistics(n, 'INMUN Mundra', 'DEHAM Hamburg', 'Hamburg', 'Germany'),
            **identity('24', 'Bharuch', 'Gujarat', '29100GJ2012PTC076543', '+91-2642-24-5500', 'exports.narmadaengineering'),
            'lab_rows': LAB_ENGINEERING(n),
        },
    ))

    # 24 Vindhyachal Agro Exports -- triple: PRESENTATION_PERIOD + GOODS_MISMATCH + ENDORSEMENT_CROSSDOC (cross-document inconsistency), LC-2026-8846
    n = 24
    SILK = 'Hand-embroidered silk furnishings'
    plan.append(write_bundle(
        output_dir / '24_Vindhyachal_Agro_Exports__PresentationPeriod_Goods_CrossDoc_LC8846',
        'LC-2026-8846-REF', 'Vindhyachal Agro Exports', 'Baltic Fashion Trading AB',
        overrides={
            'goods': SILK, 'hs_code': '50079090', 'incoterm': 'FOB Kolkata',
            **fin(1450, 52.40, 2200, 90),
            **dates(date(2026, 11, 1), n),
            **logistics(n, 'INCCU Kolkata', 'SEGOT Gothenburg', 'Gothenburg', 'Sweden'),
            **identity('09', 'Varanasi', 'Uttar Pradesh', '17119UP2013PTC065432', '+91-542-250-7700', 'exports.vindhyachalagro'),
            'lab_rows': LAB_TEXTILE(n),
        },
    ))
    overwrite_packing_weight(output_dir / '24_Vindhyachal_Agro_Exports__PresentationPeriod_Goods_CrossDoc_LC8846',
                              'Vindhyachal Agro Exports', 'Baltic Fashion Trading AB', 'LC-2026-8846-REF', SILK,
                              invoice_weight=2200, mismatch_weight=2335, units='1450')

    # 25 Ganga Valley Exporters -- quadruple, all 5 business Top-5 categories at once
    # (LATE_SHIPMENT + GOODS_MISMATCH + ENDORSEMENT_CROSSDOC via BOTH the
    # missing-endorsement AND cross-document mechanisms), LC-2026-8842.
    # Expect exactly 3 distinct accepted KINDS (not 4/5) because EM and CD
    # both resolve to the single ENDORSEMENT_CROSSDOC enum value -- the
    # headline illustration of that enum-collapse nuance.
    n = 25
    plan.append(write_bundle(
        output_dir / '25_Ganga_Valley_Exporters__All5TopCategories_Quad_LC8842',
        'LC-2026-8842-REF', 'Ganga Valley Exporters', 'Ruhr Valley Drivetrain GmbH',
        overrides={
            'goods': SHAFTS, 'hs_code': '73181590', 'incoterm': 'FOB Mundra',
            'endorsement': 'Missing',
            **fin(680, 171.35, 3800, 160),
            **dates(date(2026, 11, 27), n),
            **logistics(n, 'INMUN Mundra', 'DEHAM Hamburg', 'Hamburg', 'Germany'),
            **identity('09', 'Kanpur', 'Uttar Pradesh', '29100UP2013PTC054321', '+91-512-230-8800', 'exports.gangavalley'),
            'lab_rows': LAB_ENGINEERING(n),
        },
    ))
    overwrite_packing_weight(output_dir / '25_Ganga_Valley_Exporters__All5TopCategories_Quad_LC8842',
                              'Ganga Valley Exporters', 'Ruhr Valley Drivetrain GmbH', 'LC-2026-8842-REF', SHAFTS,
                              invoice_weight=3800, mismatch_weight=3980, units='680')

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
