from datetime import date

from sqlalchemy import CheckConstraint, Date, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, TimestampMixin


class DailyLog(Base, TimestampMixin):
    __tablename__ = "daily_logs"
    __table_args__ = (
        CheckConstraint("status IN ('done', 'missed', 'partial')", name="ck_daily_logs_status"),
        CheckConstraint(
            "(goal_id IS NOT NULL AND habit_id IS NULL) OR (goal_id IS NULL AND habit_id IS NOT NULL)",
            name="ck_daily_logs_exactly_one_target",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    goal_id: Mapped[int | None] = mapped_column(ForeignKey("goals.id", ondelete="SET NULL"), nullable=True, index=True)
    habit_id: Mapped[int | None] = mapped_column(
        ForeignKey("habits.id", ondelete="SET NULL"), nullable=True, index=True
    )
    log_date: Mapped[date] = mapped_column(Date, nullable=False, index=True)
    status: Mapped[str] = mapped_column(String(16), nullable=False, default="done")
    note: Mapped[str | None] = mapped_column(Text, nullable=True)
    value_int: Mapped[int | None] = mapped_column(Integer, nullable=True)

    user: Mapped["User"] = relationship("User", back_populates="daily_logs")
    goal: Mapped["Goal | None"] = relationship("Goal", back_populates="daily_logs")
    habit: Mapped["Habit | None"] = relationship("Habit", back_populates="daily_logs")
