"""Set up customer instruments, the bench register and the job journal."""

import sqlalchemy as sa
from alembic import op

revision = "0001_register"
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "staff",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("login", sa.String(40), nullable=False, unique=True),
        sa.Column("display_name", sa.String(100), nullable=False),
        sa.Column("role", sa.String(20), nullable=False),
        sa.Column("token_digest", sa.String(64), unique=True),
        sa.CheckConstraint("role in ('desk', 'technician', 'supervisor')", name="staff_role"),
    )
    op.create_table(
        "customers",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("code", sa.String(16), nullable=False, unique=True),
        sa.Column("name", sa.String(120), nullable=False),
    )
    op.create_table(
        "instruments",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("customer_id", sa.Integer, sa.ForeignKey("customers.id"), nullable=False),
        sa.Column("asset_tag", sa.String(40), nullable=False),
        sa.Column("serial_number", sa.String(60), nullable=False),
        sa.Column("description", sa.String(140), nullable=False),
        sa.Column("unit", sa.String(16), nullable=False),
        sa.Column("tolerance", sa.Numeric(12, 4), nullable=False),
        sa.Column("interval_months", sa.Integer, nullable=False),
        sa.UniqueConstraint("customer_id", "asset_tag", name="uq_instrument_customer_tag"),
        sa.CheckConstraint("tolerance > 0", name="positive_tolerance"),
        sa.CheckConstraint("interval_months between 1 and 60", name="valid_service_interval"),
    )
    op.create_table(
        "jobs",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("instrument_id", sa.Integer, sa.ForeignKey("instruments.id"), nullable=False),
        sa.Column("state", sa.String(24), nullable=False),
        sa.Column("received_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("received_by_id", sa.Integer, sa.ForeignKey("staff.id"), nullable=False),
        sa.Column("assigned_to_id", sa.Integer, sa.ForeignKey("staff.id")),
        sa.Column("customer_ref", sa.String(60)),
        sa.Column("intake_note", sa.String(500), nullable=False),
        sa.Column("unit", sa.String(16), nullable=False),
        sa.Column("tolerance", sa.Numeric(12, 4), nullable=False),
        sa.Column("completed_at", sa.DateTime(timezone=True)),
        sa.Column("outcome", sa.String(8)),
        sa.Column("paper_reference", sa.String(60)),
        sa.CheckConstraint(
            "state in ('received','on_bench','closed','cancelled')", name="job_state"
        ),
        sa.CheckConstraint("outcome in ('pass','fail')", name="job_outcome"),
    )
    op.create_index(
        "ix_jobs_instrument_open",
        "jobs",
        ["instrument_id"],
        unique=True,
        postgresql_where=sa.text("state IN ('received', 'on_bench')"),
    )
    op.create_table(
        "job_events",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("job_id", sa.Integer, sa.ForeignKey("jobs.id"), nullable=False),
        sa.Column("occurred_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("state", sa.String(24), nullable=False),
        sa.Column("actor_id", sa.Integer, sa.ForeignKey("staff.id"), nullable=False),
        sa.Column("note", sa.String(500)),
    )
    op.create_index("ix_job_events_job_id", "job_events", ["job_id"])


def downgrade():
    op.drop_table("job_events")
    op.drop_table("jobs")
    op.drop_table("instruments")
    op.drop_table("customers")
    op.drop_table("staff")
