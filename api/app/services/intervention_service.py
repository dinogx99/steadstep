from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from fastapi import HTTPException, status
from sqlalchemy import desc, select
from sqlalchemy.orm import Session

from ai_policy import decide_policy, detect_self_harm
from app.models.ai_intervention import AiIntervention
from app.models.daily_log import DailyLog
from app.models.memory_note import MemoryNote
from app.models.user import User
from app.services.behavior_service import compute_and_upsert_behavior_profile, get_behavior_profile
from app.services.composer_service import ComposerService


def create_intervention_for_user(
    db: Session,
    *,
    user_id: int,
    channel: str = "inapp",
    trigger: str = "manual",
) -> AiIntervention:
    user = db.get(User, user_id)
    if not user or not user.is_active:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

    behavior = compute_and_upsert_behavior_profile(db, user)

    note_texts = list(
        db.scalars(
            select(DailyLog.note)
            .where(DailyLog.user_id == user_id, DailyLog.note.is_not(None))
            .order_by(desc(DailyLog.created_at))
            .limit(20)
        ).all()
    )
    safety = detect_self_harm([text for text in note_texts if text], now_utc=datetime.now(timezone.utc))

    preferred_tone = user.settings.preferred_tone if user.settings else "supportive"
    decision = decide_policy(
        signals=behavior.signals,
        patterns=behavior.patterns,
        safety=safety,
        preferred_tone=preferred_tone,  # type: ignore[arg-type]
        now_utc=datetime.now(timezone.utc),
    )

    locale = user.settings.locale if user.settings else "en"
    composer = ComposerService()
    localized_message, bilingual_bundle = composer.compose(
        decision=decision,
        user_locale=locale,
        user_name=user.full_name,
    )

    intervention = AiIntervention(
        user_id=user_id,
        type=decision.intervention_type,
        pattern=decision.pattern,
        tone=decision.tone,
        priority=decision.priority,
        title=localized_message.title,
        message=localized_message.message,
        channel=channel,
        decided_at=decision.decided_at,
        scheduled_for=decision.next_checkin_at,
        metadata_json=_build_metadata(
            trigger=trigger,
            decision=decision.model_dump(mode="json"),
            signals=behavior.signals.model_dump(mode="json"),
            patterns=behavior.patterns.model_dump(mode="json"),
            safety=safety.model_dump(mode="json"),
            messages=bilingual_bundle.model_dump(mode="json"),
        ),
    )
    db.add(intervention)

    if behavior.patterns.dominant_pattern:
        db.add(
            MemoryNote(
                user_id=user_id,
                kind="risk",
                content=f"Detected accountability pattern: {behavior.patterns.dominant_pattern}",
                lang="en",
                tags={"pattern": behavior.patterns.dominant_pattern},
                created_at=datetime.now(timezone.utc),
            )
        )
    if safety.is_triggered:
        db.add(
            MemoryNote(
                user_id=user_id,
                kind="safety",
                content="Self-harm language detected. Strict tone disabled for 72h.",
                lang="en",
                tags={"matched_terms": safety.matched_terms},
                created_at=datetime.now(timezone.utc),
            )
        )

    db.commit()
    db.refresh(intervention)
    return intervention


def list_recent_interventions(db: Session, *, user_id: int, limit: int = 30) -> list[AiIntervention]:
    query = (
        select(AiIntervention)
        .where(AiIntervention.user_id == user_id)
        .order_by(AiIntervention.decided_at.desc())
        .limit(limit)
    )
    return list(db.scalars(query).all())


def get_or_compute_behavior_profile(db: Session, *, user_id: int):
    profile = get_behavior_profile(db, user_id)
    if profile:
        return profile

    user = db.get(User, user_id)
    if not user or not user.is_active:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

    behavior = compute_and_upsert_behavior_profile(db, user)
    db.commit()
    db.refresh(behavior.profile)
    return behavior.profile


def _build_metadata(
    *,
    trigger: str,
    decision: dict[str, Any],
    signals: dict[str, Any],
    patterns: dict[str, Any],
    safety: dict[str, Any],
    messages: dict[str, Any],
) -> dict[str, Any]:
    return {
        "trigger": trigger,
        "decision": decision,
        "signals": signals,
        "patterns": patterns,
        "safety": safety,
        "messages": messages,
    }
