"""Introduce electronic measurements and separate completion from certificate issue."""

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision = "0002_release"
down_revision = "0001_register"
branch_labels = None
depends_on = None


def upgrade():
    op.drop_constraint("job_state", "jobs", type_="check")
    op.create_check_constraint(
        "job_state",
        "jobs",
        "state in ('received','on_bench','awaiting_review','closed','cancelled')",
    )
    op.drop_index("ix_jobs_instrument_open", table_name="jobs")
    op.create_index(
        "ix_jobs_instrument_open",
        "jobs",
        ["instrument_id"],
        unique=True,
        postgresql_where=sa.text("state IN ('received', 'on_bench', 'awaiting_review')"),
    )
    op.add_column("instruments", sa.Column("next_due_on", sa.Date))
    op.create_table(
        "readings",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("job_id", sa.Integer, sa.ForeignKey("jobs.id"), nullable=False),
        sa.Column("position", sa.Integer, nullable=False),
        sa.Column("label", sa.String(60), nullable=False),
        sa.Column("nominal", sa.Numeric(12, 4), nullable=False),
        sa.Column("observed", sa.Numeric(12, 4), nullable=False),
        sa.UniqueConstraint("job_id", "position", name="uq_reading_position"),
    )
    op.create_table(
        "certificates",
        sa.Column("job_id", sa.Integer, sa.ForeignKey("jobs.id"), primary_key=True),
        sa.Column("number", sa.String(40), nullable=False, unique=True),
        sa.Column("released_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("released_by_id", sa.Integer, sa.ForeignKey("staff.id"), nullable=False),
        sa.Column("document", postgresql.JSONB, nullable=False),
    )


def downgrade():
    connection = op.get_bind()
    if connection.execute(
        sa.text(
            "SELECT EXISTS (SELECT 1 FROM jobs WHERE state = 'awaiting_review') "
            "OR EXISTS (SELECT 1 FROM certificates) OR EXISTS (SELECT 1 FROM readings)"
        )
    ).scalar():
        raise RuntimeError(
            "This downgrade would discard quality records. Restore a pre-upgrade backup instead."
        )
    op.drop_table("certificates")
    op.drop_table("readings")
    op.drop_column("instruments", "next_due_on")
    op.drop_index("ix_jobs_instrument_open", table_name="jobs")
    op.create_index(
        "ix_jobs_instrument_open",
        "jobs",
        ["instrument_id"],
        unique=True,
        postgresql_where=sa.text("state IN ('received', 'on_bench')"),
    )
    op.drop_constraint("job_state", "jobs", type_="check")
    op.create_check_constraint(
        "job_state", "jobs", "state in ('received','on_bench','closed','cancelled')"
    )
