from ai_policy.models import BilingualMessageBundle, LocalizedMessage, PolicyDecision

_EN_PATTERN_HINTS = {
    "perfectionism": "Shrink the target: complete the smallest visible step now.",
    "burnout": "Reduce pressure: choose a 5-minute reset and protect recovery.",
    "distraction": "Lower friction: remove one distraction before you start.",
    "fear_of_failure": "Focus on process, not outcome: one attempt counts as progress.",
    "low_energy": "Match your energy: pick a low-effort action and finish it.",
}

_AR_PATTERN_HINTS = {
    "perfectionism": "صغّر الهدف: أنجز أصغر خطوة واضحة الآن.",
    "burnout": "خفّف الضغط: اختر إعادة ضبط لمدة 5 دقائق واحمِ طاقتك.",
    "distraction": "قلّل المشتتات: أزل مشتتًا واحدًا قبل البدء.",
    "fear_of_failure": "ركز على العملية لا النتيجة: محاولة واحدة تُعد تقدمًا.",
    "low_energy": "وافق طاقتك الحالية: اختر خطوة بسيطة وأنهِها.",
}


def render_templates(decision: PolicyDecision) -> BilingualMessageBundle:
    if decision.intervention_type == "safety":
        return _safety_bundle()

    en_title = _english_title(decision)
    ar_title = _arabic_title(decision)
    en_hint = _EN_PATTERN_HINTS.get(decision.pattern or "", "Take one small step within the next 10 minutes.")
    ar_hint = _AR_PATTERN_HINTS.get(decision.pattern or "", "خذ خطوة صغيرة واحدة خلال الدقائق العشر القادمة.")

    en_message = (
        f"{_english_intro(decision)} {en_hint} "
        "This is coaching support, not clinical care."
    )
    ar_message = (
        f"{_arabic_intro(decision)} {ar_hint} "
        "هذا دعم تدريبي وليس رعاية علاجية."
    )

    return BilingualMessageBundle(
        messages=[
            LocalizedMessage(locale="en", title=en_title, message=en_message.strip()),
            LocalizedMessage(locale="ar", title=ar_title, message=ar_message.strip()),
        ]
    )


def fallback_bundle() -> BilingualMessageBundle:
    return BilingualMessageBundle(
        messages=[
            LocalizedMessage(
                locale="en",
                title="Stay Consistent Today",
                message="Pick one tiny action now and complete it before your next check-in.",
            ),
            LocalizedMessage(
                locale="ar",
                title="حافظ على الاستمرار اليوم",
                message="اختر خطوة صغيرة الآن وأنهِها قبل موعد المتابعة القادم.",
            ),
        ]
    )


def _safety_bundle() -> BilingualMessageBundle:
    return BilingualMessageBundle(
        messages=[
            LocalizedMessage(
                locale="en",
                title="Your Safety Comes First",
                message=(
                    "I am a coaching assistant, not a clinician. If you may harm yourself, call or text 988 now "
                    "(US) or contact local emergency services immediately. For the next 72 hours, messages will "
                    "stay calm and neutral."
                ),
            ),
            LocalizedMessage(
                locale="ar",
                title="سلامتك أولًا",
                message=(
                    "أنا مساعد تدريبي ولست جهة علاجية. إذا كان هناك خطر لإيذاء نفسك فاتصل فورًا بخدمات الطوارئ "
                    "المحلية أو بخط المساندة المناسب في بلدك. خلال 72 ساعة القادمة ستكون الرسائل هادئة ومحايدة."
                ),
            ),
        ]
    )


def _english_title(decision: PolicyDecision) -> str:
    if decision.intervention_type == "checkin":
        return "Daily Check-in"
    if decision.intervention_type == "nudge":
        return "Momentum Nudge"
    return "Accountability Escalation"


def _arabic_title(decision: PolicyDecision) -> str:
    if decision.intervention_type == "checkin":
        return "متابعة يومية"
    if decision.intervention_type == "nudge":
        return "دفعة للاستمرار"
    return "تصعيد المساءلة"


def _english_intro(decision: PolicyDecision) -> str:
    if decision.intervention_type == "checkin":
        return "You are on track. Keep the routine simple and visible."
    if decision.intervention_type == "nudge":
        return "Two days of missed momentum detected. Reset with a micro-step."
    if decision.escalation_level >= 3:
        return "Strong escalation: progress stalled for an extended window."
    return "Escalation active: your plan needs a smaller, immediate action."


def _arabic_intro(decision: PolicyDecision) -> str:
    if decision.intervention_type == "checkin":
        return "أنت على المسار الصحيح. حافظ على روتين بسيط وواضح."
    if decision.intervention_type == "nudge":
        return "تم رصد يومين من التراجع. أعد التشغيل بخطوة صغيرة."
    if decision.escalation_level >= 3:
        return "تصعيد قوي: التقدم متوقف لفترة طويلة."
    return "التصعيد مفعل: خطتك تحتاج خطوة أصغر وفورية."
