"""Record service levels and requested return dates for the desk queue."""

import sqlalchemy as sa
from alembic import op

revision = "0003_queue"
down_revision = "0002_release"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column(
        "jobs", sa.Column("priority", sa.String(12), server_default="standard", nullable=False)
    )
    op.add_column("jobs", sa.Column("target_on", sa.Date))
    op.create_check_constraint("job_priority", "jobs", "priority in ('standard', 'expedite')")
    op.create_index("ix_instruments_next_due", "instruments", ["next_due_on"])


def downgrade():
    op.drop_index("ix_instruments_next_due", table_name="instruments")
    op.drop_constraint("job_priority", "jobs", type_="check")
    op.drop_column("jobs", "target_on")
    op.drop_column("jobs", "priority")
