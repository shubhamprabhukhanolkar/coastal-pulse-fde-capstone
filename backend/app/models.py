from datetime import datetime, timezone
from uuid import uuid4
from decimal import Decimal
from sqlalchemy import String, Integer, Boolean, DateTime, Numeric, ForeignKey, CheckConstraint, Text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column
from .db import Base

def uid(): return str(uuid4())
def now(): return datetime.now(timezone.utc)

class User(Base):
    __tablename__ = 'users'
    id: Mapped[str] = mapped_column(String, primary_key=True)
    name: Mapped[str]
    role: Mapped[str]
    centre_id: Mapped[int]
    cdcs: Mapped[bool] = mapped_column(default=False)

class Entitlement(Base):
    __tablename__ = 'centre_entitlements'
    id: Mapped[str] = mapped_column(default=uid, primary_key=True)
    user_id: Mapped[str] = mapped_column(ForeignKey('users.id'))
    centre_id: Mapped[int]
    manifest_date: Mapped[str]
    signature: Mapped[str]

class Presentation(Base):
    __tablename__ = 'lc_presentations'
    id: Mapped[str] = mapped_column(primary_key=True)
    exporter: Mapped[str]
    centre_id: Mapped[int] = mapped_column(default=1)
    channel: Mapped[str] = mapped_column(default='DIGITAL_PORTAL')
    currency: Mapped[str] = mapped_column(default='USD')
    amount: Mapped[Decimal] = mapped_column(Numeric(18, 2))
    triage_lane: Mapped[str] = mapped_column(default='PRECHECK_PENDING')
    snapshot: Mapped[dict] = mapped_column(JSONB)
    trace: Mapped[list] = mapped_column(JSONB, default=list)
    legacy_2023_autocheck_muted: Mapped[bool] = mapped_column(default=True)
    ai_spend_inr: Mapped[Decimal] = mapped_column(Numeric(18, 6), default=0)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)
    review_started_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    review_heartbeat_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    review_user_id: Mapped[str | None] = mapped_column(ForeignKey('users.id'))
    active_review_seconds: Mapped[int] = mapped_column(default=0)
    attested: Mapped[bool] = mapped_column(default=False)
    blind_qa: Mapped[bool] = mapped_column(default=False)

class Document(Base):
    __tablename__ = 'lc_documents'
    id: Mapped[str] = mapped_column(default=uid, primary_key=True)
    lc_id: Mapped[str] = mapped_column(ForeignKey('lc_presentations.id'), index=True)
    name: Mapped[str]
    doc_type: Mapped[str]
    path: Mapped[str]
    sha256: Mapped[str]
    pages: Mapped[list] = mapped_column(JSONB)
    size_bytes: Mapped[int]

class Finding(Base):
    __tablename__ = 'discrepancy_findings'
    id: Mapped[str] = mapped_column(default=uid, primary_key=True)
    lc_id: Mapped[str] = mapped_column(ForeignKey('lc_presentations.id'), index=True)
    kind: Mapped[str]
    title: Mapped[str]
    article: Mapped[str]
    doc_name: Mapped[str]
    page_number: Mapped[int]
    line_number: Mapped[int]
    verbatim_quote: Mapped[str] = mapped_column(Text)
    lc_clause: Mapped[str] = mapped_column(Text)
    source: Mapped[str]
    status: Mapped[str] = mapped_column(default='PENDING')
    dismissal_reason: Mapped[str | None]
    reviewer_id: Mapped[str | None] = mapped_column(ForeignKey('users.id'))

class Interception(Base):
    __tablename__ = 'critique_interceptions'
    id: Mapped[str] = mapped_column(default=uid, primary_key=True)
    lc_id: Mapped[str | None] = mapped_column(ForeignKey('lc_presentations.id'))
    reason: Mapped[str]
    raw: Mapped[dict] = mapped_column(JSONB)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)

class Sanctions(Base):
    __tablename__ = 'sanctions_screenings'
    __table_args__ = (CheckConstraint('auto_cleared = FALSE', name='no_auto_clear'),)
    id: Mapped[str] = mapped_column(default=uid, primary_key=True)
    lc_id: Mapped[str] = mapped_column(ForeignKey('lc_presentations.id'), index=True)
    reference_id: Mapped[str]
    potential_hit: Mapped[bool]
    auto_cleared: Mapped[bool] = mapped_column(default=False)
    entities: Mapped[list] = mapped_column(JSONB)
    provider: Mapped[str] = mapped_column(default='LOCAL_FINCRIME_SIMULATOR')

class PromptVersion(Base):
    __tablename__ = 'prompt_versions'
    id: Mapped[str] = mapped_column(default=uid, primary_key=True)
    version: Mapped[str] = mapped_column(unique=True)
    content: Mapped[str] = mapped_column(Text)
    active: Mapped[bool] = mapped_column(default=False)
    benchmark: Mapped[dict] = mapped_column(JSONB, default=dict)
    parent_version: Mapped[str | None]
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)

class ResponseLens(Base):
    __tablename__ = 'response_lenses'
    id: Mapped[str] = mapped_column(primary_key=True)
    label: Mapped[str]
    instruction: Mapped[str] = mapped_column(Text)

class CostEntry(Base):
    __tablename__ = 'ai_cost_ledger'
    id: Mapped[str] = mapped_column(default=uid, primary_key=True)
    lc_id: Mapped[str | None] = mapped_column(ForeignKey('lc_presentations.id'), index=True)
    centre_id: Mapped[int] = mapped_column(default=1)
    action: Mapped[str]
    provider: Mapped[str]
    is_fallback: Mapped[bool]
    model_id: Mapped[str]
    input_tokens: Mapped[int]
    output_tokens: Mapped[int]
    thinking_tokens: Mapped[int]
    cached_tokens: Mapped[int]
    cost_usd: Mapped[Decimal] = mapped_column(Numeric(18, 9))
    cost_inr: Mapped[Decimal] = mapped_column(Numeric(18, 6))
    latency_ms: Mapped[int]
    status: Mapped[str] = mapped_column(default='SUCCESS')
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)

class ModelPricing(Base):
    __tablename__ = 'model_pricing_rates'
    model_id: Mapped[str] = mapped_column(primary_key=True)
    input_per_million: Mapped[Decimal] = mapped_column(Numeric(12, 4))
    output_per_million: Mapped[Decimal] = mapped_column(Numeric(12, 4))
    cache_per_million: Mapped[Decimal] = mapped_column(Numeric(12, 4))
    source: Mapped[str] = mapped_column(default='CAPSTONE_FIXED_SCENARIO')

class WormRecord(Base):
    __tablename__ = 'worm_audit_records'
    id: Mapped[str] = mapped_column(default=uid, primary_key=True)
    lc_id: Mapped[str] = mapped_column(ForeignKey('lc_presentations.id'), index=True)
    centre_id: Mapped[int]
    event: Mapped[str]
    payload: Mapped[dict] = mapped_column(JSONB)
    signature: Mapped[str]
    retain_until: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)
