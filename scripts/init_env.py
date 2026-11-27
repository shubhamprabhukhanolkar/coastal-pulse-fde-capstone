"""Create private local configuration without printing or committing credentials."""
import os
from pathlib import Path
import secrets

root = Path(__file__).resolve().parents[1]
target = root / '.env'
if not target.exists():
    defaults = {
        'JWT_SECRET_KEY': secrets.token_hex(32),
        'GEMINI_API_KEY': os.environ.get('GEMINI_API_KEY', ''),
        'GEMINI_PRIMARY_MODEL': 'gemini-2.5-flash',
        'GOOGLE_GENAI_USE_VERTEXAI': 'false',
        'ANTHROPIC_API_KEY': os.environ.get('ANTHROPIC_API_KEY', ''),
        'CLAUDE_FALLBACK_MODEL': 'claude-haiku-4-5',
        'DATABASE_URL': 'postgresql+asyncpg://coastal:coastal_dev_pw@127.0.0.1:5432/coastal_pulse',
        'SYNC_DATABASE_URL': 'postgresql+psycopg://coastal:coastal_dev_pw@127.0.0.1:5432/coastal_pulse',
        'LOCAL_STORAGE_DIR': './local_storage',
        'USD_TO_INR_RATE': '92.99', 'CFO_TARGET_CAP_INR_PER_LC': '85.00',
        'INFRA_SIDE_COST_INR': '12.00', 'ALLOW_EXTERNAL_AI': 'false',
    }
    target.write_text(''.join(f'{k}={v}\n' for k, v in defaults.items()), encoding='utf-8')
    print('Created private .env. External AI is disabled by default.')
else:
    print('Existing private .env preserved.')
