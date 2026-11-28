import re
from uuid import uuid4
from .intake import field
from .evidence import scan_fields

class SanctionsPreScreenService:
    """Unmodified local Financial Crime simulator, never a sanctions clearance service."""
    async def screen(self, docs, snapshot):
        entities = [{'type': 'exporter', 'value': snapshot['exporter']}]
        fields = scan_fields(docs)
        for doc in docs: fields += getattr(doc, 'extracted_fields', [])
        entity_keys = {'Exporter', 'Applicant', 'Consignee', 'Notify party', 'Beneficiary', 'Drawee', 'Drawer', 'Issuing bank', 'Carrier', 'Vessel', 'IMO', 'Port', 'Load port', 'Discharge port', 'Transshipment port'}
        seen = set()
        for item in fields:
            identity = (item['key'], item['value'], item['doc_name'])
            if item['key'] in entity_keys and identity not in seen:
                seen.add(identity)
                entities.append({'type': item['key'], 'value': item['value'], 'doc_name': item['doc_name'],
                    'page_number': item['page_number'], 'line_number': item['line_number'], 'verbatim_quote': item['verbatim_quote']})
        # Explicit synthetic watch-list, not random hits on real customers.
        potential = any(re.search(r'OCEANSTAR\s+7|IMO\s*9074729|SYNTHETIC\s+BLOCKED', e['value'], re.I)
            or e['type'].casefold() == 'imo' and re.search(r'\b9074729\b', e['value']) for e in entities)
        return {'reference_id': f'FC-SIM-{uuid4().hex[:12].upper()}', 'potential_hit': potential,
                'auto_cleared': False, 'entities': entities}
