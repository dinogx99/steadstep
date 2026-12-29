from datetime import datetime
from typing import Any

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, Integer, JSON, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class AiIntervention(Base):
    __tablename__ = "ai_interventions"
    __table_args__ = (
        CheckConstraint("type IN ('checkin', 'nudge', 'escalation', 'safety')", name="ck_ai_interventions_type"),
        CheckConstraint(
            "pattern IS NULL OR pattern IN ('perfectionism', 'burnout', 'distraction', 'fear_of_failure', 'low_energy')",
            name="ck_ai_interventions_pattern",
        ),
        CheckConstraint("tone IN ('supportive', 'strict', 'calm', 'humorous')", name="ck_ai_interventions_tone"),
        CheckConstraint("channel IN ('push', 'email', 'inapp')", name="ck_ai_interventions_channel"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    type: Mapped[str] = mapped_column(String(24), nullable=False)
    pattern: Mapped[str | None] = mapped_column(String(32), nullable=True)
    tone: Mapped[str] = mapped_column(String(16), nullable=False)
    priority: Mapped[int] = mapped_column(Integer, nullable=False, default=20)
    title: Mapped[str] = mapped_column(String(180), nullable=False)
    message: Mapped[str] = mapped_column(Text, nullable=False)
    channel: Mapped[str] = mapped_column(String(16), nullable=False, default="inapp")
    decided_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    scheduled_for: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    metadata_json: Mapped[dict[str, Any]] = mapped_column("metadata", JSON, nullable=False, default=dict)

    user: Mapped["User"] = relationship("User", back_populates="ai_interventions")
    attempts: Mapped[list["NotificationAttempt"]] = relationship(
        "NotificationAttempt",
        back_populates="intervention",
        cascade="all, delete-orphan",
    )


class NotificationAttempt(Base):
    __tablename__ = "notification_attempts"
    __table_args__ = (
        CheckConstraint("channel IN ('push', 'email', 'inapp')", name="ck_notification_attempts_channel"),
        CheckConstraint("status IN ('queued', 'sent', 'failed')", name="ck_notification_attempts_status"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    intervention_id: Mapped[int] = mapped_column(
        ForeignKey("ai_interventions.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    channel: Mapped[str] = mapped_column(String(16), nullable=False)
    status: Mapped[str] = mapped_column(String(16), nullable=False)
    provider_message_id: Mapped[str | None] = mapped_column(String(255), nullable=True)
    error: Mapped[str | None] = mapped_column(Text, nullable=True)
    attempted_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)

    intervention: Mapped["AiIntervention"] = relationship("AiIntervention", back_populates="attempts")
