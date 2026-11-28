"""Use an isolated PostgreSQL database, never mutate the interactive pilot database."""
import os
import asyncio
import subprocess
from pathlib import Path
import sys
from datetime import datetime, timezone
import pytest
import psycopg
from psycopg import sql
from dotenv import dotenv_values
from sqlalchemy.engine import make_url

root=Path(__file__).resolve().parents[2]
env=dotenv_values(root/'.env')
original=os.environ.get('SYNC_DATABASE_URL') or env.get('SYNC_DATABASE_URL') or 'postgresql+psycopg://coastal:coastal_dev_pw@127.0.0.1:5432/coastal_pulse'
url=make_url(original)
test_name='coastal_pulse_test'
os.environ['DATABASE_URL']=url.set(drivername='postgresql+asyncpg',database=test_name).render_as_string(hide_password=False)
os.environ['SYNC_DATABASE_URL']=url.set(database=test_name).render_as_string(hide_password=False)
os.environ['LOCAL_STORAGE_DIR']=str(root/'backend/local_storage/tests')
os.environ['ALLOW_EXTERNAL_AI']='false'
os.environ['PORTAL_ASSISTANT_LIVE']='false'
os.environ['SYNTHETIC_PRECHECK_LIVE']='false'
os.environ['GEMINI_API_KEY']=''
os.environ['GROQ_API_KEY']=''
os.environ.setdefault('JWT_SECRET_KEY','coastal-test-key-64-characters-01234567890123456789012345678901234')

@pytest.fixture(autouse=True)
def stable_intake_date(monkeypatch):
    # Keep fixed November-2026 synthetic PDFs valid when this regression runs in later years.
    import app.main
    class FixedDateTime(datetime):
        @classmethod
        def now(cls, tz=None):
            value = datetime(2026, 11, 28, 8, tzinfo=timezone.utc)
            return value.astimezone(tz) if tz else value.replace(tzinfo=None)
    monkeypatch.setattr(app.main, 'datetime', FixedDateTime)

@pytest.fixture(scope='session',autouse=True)
def database():
    admin=url.set(drivername='postgresql',database='postgres').render_as_string(hide_password=False)
    with psycopg.connect(admin,autocommit=True,connect_timeout=5) as conn:
        if not conn.execute('SELECT 1 FROM pg_database WHERE datname=%s',(test_name,)).fetchone():
            conn.execute(sql.SQL('CREATE DATABASE {}').format(sql.Identifier(test_name)))
    subprocess.run([sys.executable,'-m','alembic','upgrade','head'],cwd=root/'backend',check=True,capture_output=True)
    from app.seed import seed
    from app.db import engine
    async def setup():
        await seed()
        await engine.dispose()
    asyncio.run(setup())

@pytest.fixture(autouse=True)
async def clear_pool():
    yield
    from app.db import engine
    await engine.dispose()
