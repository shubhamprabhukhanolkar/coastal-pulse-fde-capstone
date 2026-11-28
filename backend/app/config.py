from pathlib import Path
from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field, AliasChoices
from typing import Literal

ROOT = Path(__file__).resolve().parents[2]

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=ROOT / '.env', extra='ignore')
    jwt_secret_key: str
    database_url: str = 'postgresql+asyncpg://coastal:coastal_dev_pw@localhost:5432/coastal_pulse'
    sync_database_url: str = 'postgresql+psycopg://coastal:coastal_dev_pw@localhost:5432/coastal_pulse'
    local_storage_dir: str = './local_storage'
    gemini_api_key: str = ''
    groq_api_key: str = ''
    primary_provider: Literal['gemini_api'] = 'gemini_api'
    gemini_primary_model: str = Field(default='gemini-3.5-flash-lite', validation_alias=AliasChoices('GEMINI_MODEL_NAME', 'GEMINI_PRIMARY_MODEL'))
    groq_model: str = 'openai/gpt-oss-120b'
    google_genai_use_vertexai: bool = False
    allow_external_ai: bool = False
    portal_assistant_live: bool = False
    synthetic_precheck_live: bool = False
    usd_to_inr_rate: float = 92.99
    cfo_target_cap_inr_per_lc: float = 85
    infra_side_cost_inr: float = 12
    static_dir: str = ''

    @property
    def storage(self) -> Path:
        p = Path(self.local_storage_dir)
        return p if p.is_absolute() else ROOT / 'backend' / p

@lru_cache
def settings() -> Settings:
    return Settings()
