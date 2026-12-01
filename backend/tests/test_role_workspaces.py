import pytest
from sqlalchemy import select, func
from app.models import Presentation, Finding, WormRecord
from app.services.audit import sign
from app.db import Session
from app.services.portal_assistant import records, next_action, route_allowed
from app.main import app
import httpx

@pytest.mark.parametrize('role',['CHECKER','CFO','CISO','CRO'])
def test_assistant_actions_never_link_to_hidden_routes(role):
    from types import SimpleNamespace
    for record in records():
        for lc in (None,SimpleNamespace(id='LC-2026-8842')):
            action=next_action(record,lc,role)
            assert not action or route_allowed(role,action['path'])

async def test_seeded_risk_and_assignment_separation():
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app),base_url='http://test') as client:
        tokens={}
        for role in ['checker','cro','cfo','ciso']:
            login=await client.post('/api/v1/auth/login',json={'persona':role})
            tokens[role]={'Authorization':'Bearer '+login.json()['access_token']}
        cro=(await client.get('/api/v1/exec/cro',headers=tokens['cro'])).json()
        assert cro['dismissal_rate'] is not None and 0<cro['dismissal_rate']<.12
        assert cro['attested_reviews']>=2 and cro['blind_qa_cases']>=1
        for role in ['cro','cfo','ciso']:
            assert (await client.post('/api/v1/presentations/LC-2026-8842/assign',headers=tokens[role],json={'checker_id':'demo-meera'})).status_code==403
        assert (await client.get('/api/v1/agents',headers=tokens['checker'])).status_code==403
        for role in ['cfo','ciso']:
            assert (await client.get('/api/v1/presentations/LC-2026-8842',headers=tokens[role])).status_code==403
            assert (await client.post('/api/v1/chat',headers=tokens[role],json={'context':'workbench','lc_id':'LC-2026-8842','message':'Explain goods evidence'})).status_code==403
        rows=(await client.get('/api/v1/presentations',headers=tokens['checker'])).json()
        async with Session() as db:
            assert len(rows)==await db.scalar(select(func.count()).select_from(Presentation).where(Presentation.centre_id==1,Presentation.channel!='EXECUTIVE_DEMO'))
            history=(await db.scalars(select(WormRecord).where(WormRecord.lc_id.like('LC-HIST-%')))).all()
            assert history and all(sign(r.payload)==r.signature for r in history)


async def test_primary_seed_uses_exact_realistic_bundle_pdfs():
    import hashlib
    from pathlib import Path
    from app.models import Document
    from app.services.demo_bundles import primary_bundle
    from app.services.demo_history import upgrade_primary_documents
    async with Session() as db:
        for suffix in ('8841', '8842', '8845', '8846', '8847', '8848'):
            identifier = 'LC-2026-' + suffix
            bundle, _, staged = primary_bundle(identifier)
            lc = await db.get(Presentation, identifier)
            assert lc.snapshot['primary_realistic_bundle'] == bundle['id']
            docs = (await db.scalars(select(Document).where(Document.lc_id == identifier))).all()
            expected = dict(staged)
            assert len(docs) == 7
            for doc in docs:
                assert Path(doc.path).read_bytes() == expected[doc.name]
                assert doc.sha256 == hashlib.sha256(expected[doc.name]).hexdigest()
        assert await upgrade_primary_documents(db) == []
