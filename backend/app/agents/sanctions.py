import re
from uuid import uuid4
from .intake import field

class SanctionsPreScreenService:
    """Unmodified local Financial Crime simulator, never a sanctions clearance service."""
    async def screen(self, docs, snapshot):
        entities = [{'type': 'exporter', 'value': snapshot['exporter']}]
        for doc in docs:
            for page in doc.pages:
                for line in page['lines']:
                    if re.match(r'(Exporter|Applicant|Consignee|Notify party|Carrier|Vessel|IMO|Port|Load port|Discharge port|Beneficiary):', line, re.I):
                        kind, value = line.split(':', 1)
                        entities.append({'type': kind, 'value': value.strip()})
        # Explicit synthetic watch-list, not random hits on real customers.
        potential = any(re.search(r'OCEANSTAR\s+7|IMO\s*9074729|SYNTHETIC\s+BLOCKED', e['value'], re.I) for e in entities)
        return {'reference_id': f'FC-SIM-{uuid4().hex[:12].upper()}', 'potential_hit': potential,
                'auto_cleared': False, 'entities': entities}
