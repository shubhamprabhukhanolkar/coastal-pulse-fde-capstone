from pathlib import Path
from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict

ROOT = Path(__file__).resolve().parents[2]

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=ROOT / '.env', extra='ignore')
    jwt_secret_key: str
    database_url: str = 'postgresql+asyncpg://coastal:coastal_dev_pw@localhost:5432/coastal_pulse'
    sync_database_url: str = 'postgresql+psycopg://coastal:coastal_dev_pw@localhost:5432/coastal_pulse'
    local_storage_dir: str = './local_storage'
    gemini_api_key: str = ''
    anthropic_api_key: str = ''
    gemini_primary_model: str = 'gemini-2.5-flash'
    claude_fallback_model: str = 'claude-haiku-4-5'
    google_genai_use_vertexai: bool = False
    allow_external_ai: bool = False
    usd_to_inr_rate: float = 92.99
    cfo_target_cap_inr_per_lc: float = 85
    infra_side_cost_inr: float = 12

    @property
    def storage(self) -> Path:
        p = Path(self.local_storage_dir)
        return p if p.is_absolute() else ROOT / 'backend' / p

@lru_cache
def settings() -> Settings:
    return Settings()
