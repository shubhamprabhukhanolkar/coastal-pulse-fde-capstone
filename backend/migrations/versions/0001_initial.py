"""Initial local schema, append-only 8-year audit and sanctions guard."""
from alembic import op
from app.db import Base
from app import models
revision = '0001'
down_revision = None

def upgrade():
    Base.metadata.create_all(op.get_bind())
    op.execute("""CREATE FUNCTION reject_worm_mutation() RETURNS trigger LANGUAGE plpgsql AS $$
    BEGIN RAISE EXCEPTION '8-Year WORM Audit Archive is immutable'; END; $$""")
    op.execute('CREATE TRIGGER worm_immutable BEFORE UPDATE OR DELETE ON worm_audit_records FOR EACH ROW EXECUTE FUNCTION reject_worm_mutation()')
    op.execute('CREATE TRIGGER worm_no_truncate BEFORE TRUNCATE ON worm_audit_records FOR EACH STATEMENT EXECUTE FUNCTION reject_worm_mutation()')

def downgrade():
    raise RuntimeError('Audit retention prohibits destructive schema downgrade')
