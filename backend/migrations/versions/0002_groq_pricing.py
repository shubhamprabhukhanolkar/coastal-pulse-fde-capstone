"""Seed Gemini 3.5 Flash-Lite and Groq GPT-OSS pricing without rewriting historical rates."""
from alembic import op
import sqlalchemy as sa
from decimal import Decimal
revision = '0002'
down_revision = '0001'

def upgrade():
    for model, inp, out, cache, source in [
        ('gemini-3.5-flash-lite', '.30', '2.50', '.03', 'https://aistudio.google.com/docs/models/gemini-3.5-flash-lite'),
        ('openai/gpt-oss-120b', '.15', '.60', '.075', 'https://console.groq.com/docs/model/openai/gpt-oss-120b'),
    ]:
        op.execute(sa.text('INSERT INTO model_pricing_rates (model_id, input_per_million, output_per_million, cache_per_million, source) VALUES (:model,:inp,:out,:cache,:source) ON CONFLICT (model_id) DO NOTHING').bindparams(model=model,inp=Decimal(inp),out=Decimal(out),cache=Decimal(cache),source=source))

def downgrade():
    # Rates may be referenced by immutable audit history; preserve them on rollback.
    pass
