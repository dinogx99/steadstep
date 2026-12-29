"""phase3_ai_accountability

Revision ID: 20260304_0002
Revises: 20260304_0001
Create Date: 2026-03-04 00:30:00.000000
"""

from collections.abc import Sequence

from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision: str = "20260304_0002"
down_revision: str | None = "20260304_0001"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "behavior_profiles",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("computed_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("streak_goal_days", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("streak_habit_days", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("inactivity_days", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("avg_completion_hour_local", sa.Float(), nullable=True),
        sa.Column("low_energy_window", sa.JSON(), nullable=False),
        sa.Column("flags", sa.JSON(), nullable=False),
        sa.Column("risk_level", sa.Integer(), nullable=False, server_default="0"),
        sa.UniqueConstraint("user_id", name="uq_behavior_profiles_user_id"),
    )
    op.create_index("ix_behavior_profiles_user_id", "behavior_profiles", ["user_id"], unique=True)
    op.create_index("ix_behavior_profiles_computed_at", "behavior_profiles", ["computed_at"])

    op.create_table(
        "memory_notes",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("kind", sa.String(length=32), nullable=False),
        sa.Column("content", sa.Text(), nullable=False),
        sa.Column("lang", sa.String(length=2), nullable=False, server_default="en"),
        sa.Column("tags", sa.JSON(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint(
            "kind IN ('fact', 'preference', 'risk', 'safety', 'goal_context')",
            name="ck_memory_notes_kind",
        ),
        sa.CheckConstraint("lang IN ('en', 'ar')", name="ck_memory_notes_lang"),
    )
    op.create_index("ix_memory_notes_user_id", "memory_notes", ["user_id"])
    op.create_index("ix_memory_notes_created_at", "memory_notes", ["created_at"])
    op.create_index("ix_memory_notes_kind", "memory_notes", ["kind"])

    op.create_table(
        "ai_interventions",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("type", sa.String(length=24), nullable=False),
        sa.Column("pattern", sa.String(length=32), nullable=True),
        sa.Column("tone", sa.String(length=16), nullable=False),
        sa.Column("priority", sa.Integer(), nullable=False),
        sa.Column("title", sa.String(length=180), nullable=False),
        sa.Column("message", sa.Text(), nullable=False),
        sa.Column("channel", sa.String(length=16), nullable=False),
        sa.Column("decided_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("scheduled_for", sa.DateTime(timezone=True), nullable=False),
        sa.Column("metadata", sa.JSON(), nullable=False),
        sa.CheckConstraint("type IN ('checkin', 'nudge', 'escalation', 'safety')", name="ck_ai_interventions_type"),
        sa.CheckConstraint(
            "pattern IS NULL OR pattern IN ('perfectionism', 'burnout', 'distraction', 'fear_of_failure', 'low_energy')",
            name="ck_ai_interventions_pattern",
        ),
        sa.CheckConstraint("tone IN ('supportive', 'strict', 'calm', 'humorous')", name="ck_ai_interventions_tone"),
        sa.CheckConstraint("channel IN ('push', 'email', 'inapp')", name="ck_ai_interventions_channel"),
    )
    op.create_index("ix_ai_interventions_user_id", "ai_interventions", ["user_id"])
    op.create_index("ix_ai_interventions_decided_at", "ai_interventions", ["decided_at"])
    op.create_index("ix_ai_interventions_scheduled_for", "ai_interventions", ["scheduled_for"])

    op.create_table(
        "notification_attempts",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "intervention_id",
            sa.Integer(),
            sa.ForeignKey("ai_interventions.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("channel", sa.String(length=16), nullable=False),
        sa.Column("status", sa.String(length=16), nullable=False),
        sa.Column("provider_message_id", sa.String(length=255), nullable=True),
        sa.Column("error", sa.Text(), nullable=True),
        sa.Column("attempted_at", sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint("channel IN ('push', 'email', 'inapp')", name="ck_notification_attempts_channel"),
        sa.CheckConstraint("status IN ('queued', 'sent', 'failed')", name="ck_notification_attempts_status"),
    )
    op.create_index("ix_notification_attempts_intervention_id", "notification_attempts", ["intervention_id"])
    op.create_index("ix_notification_attempts_attempted_at", "notification_attempts", ["attempted_at"])


def downgrade() -> None:
    op.drop_index("ix_notification_attempts_attempted_at", table_name="notification_attempts")
    op.drop_index("ix_notification_attempts_intervention_id", table_name="notification_attempts")
    op.drop_table("notification_attempts")

    op.drop_index("ix_ai_interventions_scheduled_for", table_name="ai_interventions")
    op.drop_index("ix_ai_interventions_decided_at", table_name="ai_interventions")
    op.drop_index("ix_ai_interventions_user_id", table_name="ai_interventions")
    op.drop_table("ai_interventions")

    op.drop_index("ix_memory_notes_kind", table_name="memory_notes")
    op.drop_index("ix_memory_notes_created_at", table_name="memory_notes")
    op.drop_index("ix_memory_notes_user_id", table_name="memory_notes")
    op.drop_table("memory_notes")

    op.drop_index("ix_behavior_profiles_computed_at", table_name="behavior_profiles")
    op.drop_index("ix_behavior_profiles_user_id", table_name="behavior_profiles")
    op.drop_table("behavior_profiles")
