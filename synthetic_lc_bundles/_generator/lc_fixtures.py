"""Exact trusted-snapshot constants copied from backend/app/seed.py.

seed.snapshot(exporter, goods, amount) always returns the same hardcoded
currency/date/amount/endorsement fields regardless of exporter -- only
`exporter` and `goods_description` vary per fixture (and only LC-2026-8842
uses the non-default "bad" goods string). Reproduced here read-only, never
imported from the backend package, so this file has zero coupling to
anything that could write to the real database.
"""

BASE_SNAPSHOT = {
    'currency': 'USD',
    'available_amount': '125000.00',
    'latest_shipment_date': '2026-11-20',
    'expiry_date': '2026-12-20',
    'presentation_period_days': 21,
    'bl_endorsement_required': True,
    'country': 'IN',
}

DEFAULT_GOODS = '100% cotton knitted garments'
BAD_GOODS_8842 = 'Precision steel shafts Grade 41Cr4'

SOURCE_LCS = {
    '8841': {'exporter': 'Tiruppur Knitwear Exports', 'goods': DEFAULT_GOODS},
    '8842': {'exporter': 'Pune Precision Auto', 'goods': BAD_GOODS_8842},
    '8845': {'exporter': 'OceanStar Marine', 'goods': DEFAULT_GOODS},
    '8846': {'exporter': 'Coromandel Textiles', 'goods': DEFAULT_GOODS},
    '8847': {'exporter': 'Lotus Engineering', 'goods': DEFAULT_GOODS},
    '8848': {'exporter': 'Southern Spices Ltd.', 'goods': DEFAULT_GOODS},
}


def trusted_snapshot(lc_suffix, as_of_date):
    """Reproduce exactly what POST /presentations/upload copies for a new
    presentation against this source LC: the source snapshot plus
    presentation_date overwritten with today's India date (see
    backend/app/main.py lines ~117-119)."""
    fx = SOURCE_LCS[lc_suffix]
    snap = dict(BASE_SNAPSHOT)
    snap.update({
        'source': 'LOCAL_TRADE_PLATFORM_READ_API_SIMULATOR',
        'exporter': fx['exporter'],
        'goods_description': fx['goods'],
        'presentation_date': as_of_date,
        'read_api_source_lc_id': f'LC-2026-{lc_suffix}',
        'ai_mode': 'DIAGNOSTIC',
    })
    return snap
