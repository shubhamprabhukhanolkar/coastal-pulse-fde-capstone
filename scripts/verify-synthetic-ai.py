"""Explicit localhost smoke test using server-owned synthetic PDFs and configured models."""
import argparse
import json
from pathlib import Path
import httpx

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--case', default='04')
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    with httpx.Client(base_url='http://127.0.0.1:8000/api/v1', timeout=480) as client:
        login = client.post('/auth/login', json={'persona': 'checker'})
        login.raise_for_status()
        client.headers['Authorization'] = 'Bearer ' + login.json()['access_token']
        catalog = client.get('/demo-bundles').json()
        bundle = next(b for b in catalog['bundles'] if b['number'] == args.case)
        print('Analyzing synthetic case ' + args.case, flush=True)
        events = []
        with client.stream('POST', '/demo-bundles/analyze', json={'bundle_id': bundle['id']}) as response:
            response.raise_for_status()
            for line in response.iter_lines():
                if not line.startswith('data: '): continue
                event = json.loads(line[6:])
                events.append(event)
                print(event.get('agent', event.get('event')) + ': ' + event.get('message', event.get('lane', '')), flush=True)
        done = events[-1]
        if done.get('event') != 'complete': raise RuntimeError('Synthetic workflow failed')
        detail = client.get('/presentations/' + done['lc_id']).json()
        summary = {'case': args.case, 'lc_id': done['lc_id'], 'lane': done['lane'],
            'mode': detail['snapshot']['ai_mode'], 'field_extraction': detail['snapshot'].get('field_extraction'),
            'semantic_analysis': detail['snapshot'].get('semantic_analysis'),
            'fields': len(detail['evidence']['fields']), 'findings': [f['kind'] for f in detail['findings']],
            'gaps': detail['snapshot'].get('evidence_gaps'), 'events': events}
        target = root / '.runtime' / ('synthetic-ai-proof-' + args.case + '.json')
        target.write_text(json.dumps(summary, indent=2), encoding='utf-8')
        print(json.dumps({k: v for k, v in summary.items() if k != 'events'}), flush=True)
        if summary['mode'] != 'LIVE' or summary['gaps']: raise RuntimeError('AI run needs investigation; see local proof file')

if __name__ == '__main__': main()
