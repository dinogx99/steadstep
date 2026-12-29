from ai_policy.models import BilingualMessageBundle, LocalizedMessage, PolicyDecision
from ai_policy.templates import render_templates


class ComposerService:
    def compose(
        self,
        *,
        decision: PolicyDecision,
        user_locale: str,
        user_name: str | None = None,
    ) -> tuple[LocalizedMessage, BilingualMessageBundle]:
        bundle = render_templates(decision)
        selected = bundle.for_locale("ar" if user_locale == "ar" else "en")
        return selected, bundle
