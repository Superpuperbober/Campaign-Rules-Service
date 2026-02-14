from datetime import datetime
from typing import Optional

from app.models.campaign import Campaign
from app.rules.base import RuleOutcome


class ManagedDisabledRule:
    name = "managed_disabled"

    def evaluate(self, campaign: Campaign, now: datetime) -> Optional[RuleOutcome]:
        if campaign.is_managed:
            return None
        return RuleOutcome(
            target_status=campaign.target_status,  # не меняем
            triggered_rule=self.name,
            rule_details="Campaign is not managed: rules are not applied; target_status not changed",
            stop_processing=True,
        )
