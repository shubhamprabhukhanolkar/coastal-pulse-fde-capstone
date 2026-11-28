import json
import re
from .intake import field
from .rules import make_flag
from ..services.llm_router import LLMGatewayRouter, ExtractionResult
from ..services.prompt_registry import TIER1, PromptRegistry
from .evidence import goods_relation

class ExtractorCrossDocAgent:
    def diagnostic(self, snapshot, docs):
        """Strict structured synthetic-document checks; not a substitute for semantic AI review."""
        by = {d.doc_type: d for d in docs}
        flags, gaps = [], []
        invoice, bl, coo, packing = [by.get(t) for t in ('Commercial Invoice', 'Bill of Lading', 'Certificate of Origin', 'Packing List')]
        goods = field(invoice, 'Goods') if invoice else None
        if not goods: gaps.append('Invoice goods field absent')
        elif goods_relation(goods[0], snapshot['goods_description']) == 'DIFFERENCE':
            flags.append(make_flag(invoice, 'Goods', 'GOODS_MISMATCH', 'Invoice goods differ from LC field 45A', 'UCP 600 Art. 18(c)', snapshot['goods_description'], 'LOCAL_STRUCTURED_DIAGNOSTIC'))
        elif goods_relation(goods[0], snapshot['goods_description']) == 'UNCERTAIN':
            gaps.append('Goods wording requires semantic verification; local comparison is uncertain')
        for doc, key, required, title in [(bl, 'Endorsement', snapshot.get('bl_endorsement_required', True), 'Required B/L endorsement is absent'),
                                           (coo, 'Signature', True, 'COO signature requires verification')]:
            value = field(doc, key) if doc else None
            if not value: gaps.append(f'{key} field absent; human verification required')
            elif required and value[0].casefold() in ('missing', 'none', 'not signed', 'unsigned', 'absent'):
                flags.append(make_flag(doc, key, 'ENDORSEMENT_CROSSDOC', title, 'UCP 600 Art. 14(d) / 20', f'{key} required', 'LOCAL_STRUCTURED_DIAGNOSTIC'))
            elif required and value[0].casefold() not in ('signed', 'endorsed', 'carrier signed; order endorsed'):
                gaps.append(f'Unrecognized {key}; human verification required')
        for key in ('Weight kg', 'Units'):
            iv, pv = field(invoice, key) if invoice else None, field(packing, key) if packing else None
            if not iv or not pv: gaps.append(f'{key} cross-document evidence missing')
            elif iv[0] != pv[0]: flags.append(make_flag(packing, key, 'ENDORSEMENT_CROSSDOC', f'Packing list and invoice {key.lower()} differ', 'UCP 600 Art. 14(d)', f'Invoice {key}: {iv[0]}', 'LOCAL_STRUCTURED_DIAGNOSTIC'))
        return flags, gaps

    async def run(self, db, lc, docs, force_fallback=False, diagnostic_only=False):
        registry = PromptRegistry()
        version = await registry.active(db)
        if diagnostic_only:
            flags, gaps = self.diagnostic(lc.snapshot, docs)
            return flags, gaps, {'mode': 'DIAGNOSTIC', 'provider': 'LOCAL',
                'reason': 'Synthetic demo replay; no remote request made'}, version.version
        context = '\n'.join(p['sandbox'] for d in docs for p in d.pages)
        result, meta = await LLMGatewayRouter().call(db, lc=lc, centre_id=lc.centre_id, action='cross_document_precheck',
            system=TIER1 + '\n' + version.content, prompt='Trusted LC Read API snapshot: ' + json.dumps(lc.snapshot) + '\n' + context,
            schema=ExtractionResult, force_fallback=force_fallback)
        local_flags, local_gaps = self.diagnostic(lc.snapshot, docs)
        if result:
            flags = result['findings']
            for f in flags: f['source'] = 'TEXT_LLM'
            expected = {'GOODS_MISMATCH', 'ENDORSEMENT_CROSSDOC'}
            gaps = result['gaps'] + ([] if expected.issubset(result['checked_types']) else ['Model did not verify both semantic check categories'])
            # Independent structured checks prevent a model from omitting known exact-field contradictions.
            flags += local_flags
            return flags, gaps, meta, version.version
        return local_flags, local_gaps, meta, version.version
