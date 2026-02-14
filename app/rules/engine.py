from __future__ import annotations

from datetime import datetime

from app.models.campaign import Campaign, CampaignStatus
from app.rules.base import Rule, RuleOutcome


class RulesEngine:
    def __init__(self, rules: list[Rule]):
        self._rules = rules

    def evaluate(self, campaign: Campaign, now: datetime) -> RuleOutcome:
        for rule in self._rules:
            outcome = rule.evaluate(campaign, now)
            if outcome is None:
                continue
            if outcome.stop_processing:
                # управление выключено: ничего не меняем
                return RuleOutcome(
                    target_status=campaign.target_status,
                    triggered_rule=outcome.triggered_rule,
                    rule_details=outcome.rule_details,
                    stop_processing=True,
                )
            return outcome

        # fallback (на случай, если список правил пуст)
        return RuleOutcome(
            target_status=CampaignStatus.active,
            triggered_rule="default",
            rule_details="No rule matched; default to active",
        )
