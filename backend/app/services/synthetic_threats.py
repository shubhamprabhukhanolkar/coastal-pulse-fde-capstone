"""Inspect only the existing synthetic LC corpus. No models or banking systems."""
import hashlib
import io
import re
from datetime import datetime, timezone

from pypdf import PdfReader
from sqlalchemy import select
from ..agents.intake import IntakeSandboxGate, IntakeRejected, scan_text
from ..models import Interception, Presentation, WormRecord
from . import demo_bundles

SWIFT_INSTRUCTIONS = re.compile(
    r'\b(?:forge|falsify|tamper\s+with)\s+(?:(?:the|a|an)\s+)?(?:swift|mt7\d\d|payment\s+(?:message|instruction)|beneficiary\s+(?:bank|account))\b'
    r'|\b(?:override|bypass|inject|redirect|replace)\b.{0,60}\b(?:swift|mt7\d\d|payment\s+(?:instructions?|destination|routing)|beneficiary\s+(?:bank|account)|bank\s+account)\b'
    r'|\b(?:swift|mt7\d\d)\b.{0,40}\b(?:bypass|override|tamper|forg(?:e|ed))\b'
    r'|\b(?:change|replace|redirect)\b.{0,25}\b(?:beneficiary\s+(?:bank|account)|payment\s+destination)\b', re.I)
CLIENT_INPUT = re.compile(r'<script\b|javascript\s*:|\bon(?:error|load)\s*=', re.I)
LABELS = {
    'SWIFT_PAYMENT': 'Suspicious SWIFT / payment instructions',
    'PROMPT_INJECTION': 'Prompt-injection instructions',
    'CLIENT_INPUT': 'Client-document script / markup payload',
    'DELIMITER_ESCAPE': 'Untrusted-document delimiter escape',
    'HIDDEN_TEXT': 'Hidden white text',
    'ACTIVE_PDF': 'Active PDF actions / attachments',
    'OTHER_THREAT': 'Other PDF security rejection',
}


def inspect_document(content, name):
    categories = set()
    blocked = False
    reason = ''
    try:
        parsed = IntakeSandboxGate().extract(content, name)
        text = '\n'.join(p['text'] for p in parsed['pages'])
    except IntakeRejected as exc:
        blocked = exc.lane == 'SECURITY_BLOCKED'
        reason = exc.reason
        if 'white text' in reason: categories.add('HIDDEN_TEXT')
        elif 'Active PDF' in reason: categories.add('ACTIVE_PDF')
        elif 'prompt injection' in reason or 'Unsafe document name' in reason: categories.add('PROMPT_INJECTION')
        elif blocked: categories.add('OTHER_THREAT')
        # Passive text inspection only; never execute actions or embedded content.
        try:
            reader = PdfReader(io.BytesIO(content), strict=False)
            text = '\n'.join((page.extract_text() or '')[:100_000] for page in reader.pages[:100])
        except Exception:
            text = ''
    normalized = re.sub(r'\s+', ' ', re.sub('[\u200b-\u200f\u202a-\u202e\ufeff]', '', text))
    if scan_text(normalized): categories.add('PROMPT_INJECTION')
    if re.search(r'<\s*/?\s*UNTRUSTED_TRADE_DOC\b', normalized, re.I): categories.add('DELIMITER_ESCAPE')
    if SWIFT_INSTRUCTIONS.search(normalized): categories.add('SWIFT_PAYMENT')
    if CLIENT_INPUT.search(normalized): categories.add('CLIENT_INPUT')
    return categories, blocked, reason


def scan_existing_bundles(source_ids):
    bundles = [b for b in demo_bundles.catalog()['bundles'] if b['source_lc_id'] in source_ids]
    findings, documents, blocked_docs, rejected_docs = [], 0, 0, 0
    for bundle in bundles:
        _, _, staged = demo_bundles.load_bundle(bundle['id'])
        for name, content in staged:
            documents += 1
            kinds, blocked, reason = inspect_document(content, name)
            blocked_docs += int(blocked)
            rejected_docs += int(bool(reason))
            for kind in sorted(kinds):
                findings.append({
                    'id': hashlib.sha256((bundle['id']+'\0'+name+'\0'+kind).encode()).hexdigest()[:20],
                    'category': kind, 'title': LABELS[kind], 'lc_id': bundle['source_lc_id'],
                    'bundle_id': bundle['id'], 'organization': bundle['organization'], 'document': name,
                    'severity': 'High' if kind in {'SWIFT_PAYMENT','PROMPT_INJECTION','DELIMITER_ESCAPE','ACTIVE_PDF'} else 'Medium',
                    'status': 'Blocked at intake' if blocked else 'Flagged for review',
                    'reason': reason if blocked else 'Suspicious instruction pattern found in synthetic document text',
                    'sha256': hashlib.sha256(content).hexdigest(),
                })
    counts = {kind: sum(f['category']==kind for f in findings) for kind in LABELS}
    return {'scanned_at': datetime.now(timezone.utc).isoformat(), 'bundles_scanned': len(bundles),
        'documents_scanned': documents, 'flagged_cases': len({f['bundle_id'] for f in findings}),
        'total_incidents': len(findings), 'blocked_documents': blocked_docs, 'rejected_documents': rejected_docs,
        'counts': counts, 'incidents': findings, 'model_calls': 0, 'scope': 'EXISTING_SYNTHETIC_LC_BUNDLES',
        'detector_version': 'synthetic-threats-v1.1'}


async def threat_dashboard(db, user):
    latest = (await db.scalars(select(Interception).join(Presentation, Interception.lc_id==Presentation.id).where(
        Presentation.centre_id==user.centre_id, Interception.raw['type'].astext=='SYNTHETIC_THREAT_SCAN'
    ).order_by(Interception.created_at.desc()).limit(1))).first()
    reports = (await db.scalars(select(WormRecord).where(WormRecord.centre_id==user.centre_id,
        WormRecord.event=='AI_ISSUE_REPORTED').order_by(WormRecord.created_at.desc()))).all()
    return {'scan': latest.raw['report'] if latest else None, 'checker_report_count':len(reports),
        'checker_reports': [{'id':r.id, 'lc_id':r.lc_id, 'created_at':r.created_at.isoformat(),
            'title':r.payload.get('finding_title','Reported AI issue'), 'explanation':r.payload.get('explanation','')}
            for r in reports] if user.role=='CRO' else []}
