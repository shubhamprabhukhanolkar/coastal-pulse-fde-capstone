import hashlib
import hmac
import json
from datetime import datetime, timezone
from pathlib import Path
from sqlalchemy import select
from ..config import settings
from ..models import WormRecord, Document, Finding, Sanctions, Interception, CostEntry, uid

def canonical(payload):
    return json.dumps(payload, sort_keys=True, separators=(',', ':'), default=str, ensure_ascii=False)

def sign(payload):
    return hmac.new(settings().jwt_secret_key.encode(), canonical(payload).encode(), hashlib.sha256).hexdigest()

async def archive(db, lc, event, extra=None):
    async def rows(model):
        return (await db.scalars(select(model).where(model.lc_id == lc.id))).all()
    docs, flags, screens, saves, costs = [await rows(m) for m in (Document, Finding, Sanctions, Interception, CostEntry)]
    payload = {
        'lc_id': lc.id, 'centre_id': lc.centre_id, 'event': event,
        'pdf_sha256': {d.name: d.sha256 for d in docs}, 'lc_read_api_snapshot': lc.snapshot,
        'rule_version': 'ucp600-top5-v1.0', 'model_prompt_version': lc.snapshot.get('prompt_version', '1.4.1'),
        'raw_and_critiqued_quotes': [serialize(f) for f in flags], 'critique_interceptions': [serialize(s) for s in saves],
        'model_calls': [serialize(c) for c in costs], 'sanctions_reference_ids': [s.reference_id for s in screens],
        'triage_lane': lc.triage_lane, 'review_duration_seconds': lc.active_review_seconds,
        'cdcs_attestation': lc.attested, 'reviewer_id': lc.review_user_id, 'blind_qa': lc.blind_qa,
        'timestamp': datetime.now(timezone.utc).isoformat(), **(extra or {})}
    record = WormRecord(id=uid(), lc_id=lc.id, centre_id=lc.centre_id, event=event, payload=payload,
                        signature=sign(payload), retain_until=datetime.now(timezone.utc).replace(year=datetime.now(timezone.utc).year + 8))
    db.add(record)
    await db.flush()
    # DB is the authoritative append-only store. Mirrors are reconciled after commit.
    return record

def mirror(record):
    path = settings().storage / 'worm_archive'
    path.mkdir(parents=True, exist_ok=True)
    target = path / f'{record.id}.json'
    data = canonical({'id': record.id, 'payload': record.payload, 'signature': record.signature, 'retain_until': record.retain_until})
    if not target.exists():
        with target.open('x', encoding='utf-8') as f: f.write(data)

def serialize(obj):
    return {c.name: (str(getattr(obj, c.name)) if isinstance(getattr(obj, c.name), (datetime, __import__('decimal').Decimal)) else getattr(obj, c.name)) for c in obj.__table__.columns}
