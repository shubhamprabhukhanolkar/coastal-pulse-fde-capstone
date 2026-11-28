import json
from .evidence import KEYS, REQUIRED, scan_fields, validate_fields, attach_fields
from ..services.llm_router import LLMGatewayRouter, FieldExtractionResult
from ..services.prompt_registry import TIER1


class CitedFieldExtractionAgent:
    async def run(self, db, lc, docs, ai_demo=False, force_fallback=False, emit=None):
        if not ai_demo:
            fields = scan_fields(docs)
            attach_fields(docs, fields)
            return fields, [], {'mode': 'DIAGNOSTIC', 'provider': 'LOCAL', 'attempts': 0}
        context = '\n'.join(p['sandbox'] for d in docs for p in d.pages)
        rejected = []
        meta = {'mode': 'DIAGNOSTIC', 'provider': 'LOCAL'}
        for attempt in range(2):
            result, meta = await LLMGatewayRouter().call(db, lc=lc, centre_id=lc.centre_id, action='synthetic_fields',
                system=TIER1 + '\nExtract source-linked fields from this synthetic PDF bundle. Return raw source values, not normalized or inferred values. '
                'Use only the provided field keys. Every quote must fit one indexed source line. Capture parties, vessels, ports and the required fields. '
                'Do not call gaps for optional fields absent from documents. Do not guess. Document names must be exact.',
                prompt=json.dumps({'allowed_keys': KEYS, 'required_by_document_type': REQUIRED,
                    'documents': [{'name': d.name, 'type': d.doc_type} for d in docs], 'previous_validation_errors': rejected}) + '\n' + context,
                schema=FieldExtractionResult, force_fallback=force_fallback, max_output_tokens=8192)
            if not result:
                return scan_fields(docs), ['AI field extraction unavailable; local fields shown for manual review'], {**meta, 'attempts': attempt + 1}
            fields, rejected = validate_fields(result['fields'], docs)
            rejected += result.get('gaps', [])
            if emit:
                await emit({'agent': 'CitedFieldExtractionAgent', 'message': f"Attempt {attempt + 1}: {len(fields)} source-verified fields; {len(rejected)} unresolved items", 'status': 'RETRY' if rejected and attempt == 0 else 'DONE' if not rejected else 'BLOCKED'})
            if not rejected:
                model_count = len(fields)
                seen = {(f['doc_name'], f['key']) for f in fields}
                fields += [f for f in scan_fields(docs) if (f['doc_name'], f['key']) not in seen]
                attach_fields(docs, fields)
                return fields, [], {**meta, 'attempts': attempt + 1, 'model_fields': model_count, 'local_supplement_fields': len(fields) - model_count}
        attach_fields(docs, fields)
        return fields, rejected, {**meta, 'attempts': 2}
