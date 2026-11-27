from pathlib import Path
import re

def test_no_frontend_ai_leak():
    root=Path(__file__).resolve().parents[2]/'frontend'
    forbidden=['@google/genai','@anthropic-ai/sdk','GEMINI_API_KEY','ANTHROPIC_API_KEY','generativelanguage.googleapis.com','api.anthropic.com','JWT_SECRET_KEY']
    sources=list((root/'src').rglob('*.ts'))+list((root/'src').rglob('*.tsx'))+[root/'package.json']
    for source in sources:
        text=source.read_text(encoding='utf-8')
        for value in forbidden: assert value not in text,f'{value} leaked into {source}'
        assert not re.search(r'>\s*(Comply|AI Approved)\s*<',text,re.I)
