"""Local synthetic evidence catalog. Expected outcomes never drive intake decisions."""
import json
import re
import hashlib
from datetime import date
from pathlib import Path

from fastapi import HTTPException

from ..config import ROOT
from ..agents.intake import MAX_BYTES

BUNDLE_ROOT = ROOT / 'synthetic_lc_bundles'


def bundle_revision(staged):
    digest = hashlib.sha256()
    for name, data in sorted(staged):
        digest.update(name.encode() + b'\0' + hashlib.sha256(data).digest())
    return digest.hexdigest()


def primary_bundle(source_lc_id):
    """The first standard scenario for a source LC is its realistic seed bundle."""
    item = next((b for b in catalog()['bundles']
                 if b['source_lc_id'] == source_lc_id and b['file_count'] == 7), None)
    return load_bundle(item['id']) if item else None


def build_snapshot(bundle, as_of, source):
    snapshot = dict(source.snapshot)
    snapshot.pop('primary_realistic_bundle', None)
    snapshot.pop('synthetic_source_revision', None)
    snapshot.pop('source_refresh', None)
    snapshot.update({
        'read_api_source_lc_id': source.id, 'presentation_date': as_of,
        'exporter': bundle['organization'],
        'synthetic_demo': {'bundle_id': bundle['id'], 'as_of_date': as_of, 'organization': bundle['organization']},
    })
    return snapshot


def catalog():
    if not (BUNDLE_ROOT / 'manifest.json').is_file():
        return {'as_of_date': None, 'bundles': []}
    try:
        manifest = json.loads((BUNDLE_ROOT / 'manifest.json').read_text(encoding='utf-8'))
        as_of = date.fromisoformat(manifest['generated_as_of_date']).isoformat()
        bundles = []
        for item in manifest['bundles']:
            folder = item['folder']
            match = re.fullmatch(r'(\d{2})_([A-Za-z0-9_]+)__([A-Za-z0-9_]+)_LC\d+', folder)
            if not match:
                raise ValueError('Invalid bundle folder')
            directory = (BUNDLE_ROOT / folder).resolve()
            if not directory.is_relative_to(BUNDLE_ROOT.resolve()):
                raise ValueError('Bundle outside catalog')
            files = sorted(directory.glob('*.pdf'))
            if not files or len(files) != item['file_count']:
                raise ValueError('Bundle files missing')
            if any(not path.resolve().is_relative_to(directory) for path in files):
                raise ValueError('PDF outside bundle')
            bundles.append({
                'id': folder, 'number': match[1],
                'organization': match[2].replace('_', ' '),
                'scenario': match[3].replace('_', ' '),
                'source_lc_id': item['source_lc_id_to_select_in_queue_upload'],
                'files': [p.name for p in files], 'file_count': len(files),
            })
        return {'as_of_date': as_of, 'bundles': bundles}
    except (OSError, ValueError, KeyError, TypeError):
        raise HTTPException(503, 'Synthetic bundle catalog is incomplete or invalid') from None


def load_bundle(bundle_id):
    data = catalog()
    bundle = next((b for b in data['bundles'] if b['id'] == bundle_id), None)
    if bundle is None:
        raise HTTPException(404, 'Synthetic bundle not found')
    staged, total = [], 0
    for name in bundle['files']:
        with (BUNDLE_ROOT / bundle_id / name).open('rb') as handle:
            content = handle.read(MAX_BYTES + 1)
        total += len(content)
        if total > MAX_BYTES:
            raise HTTPException(413, 'Combined bundle exceeds 20 MB gateway limit')
        staged.append((name, content))
    return bundle, data['as_of_date'], staged
