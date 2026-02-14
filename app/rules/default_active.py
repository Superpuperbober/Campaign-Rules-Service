from datetime import datetime
from typing import Optional

from app.models.campaign import Campaign, CampaignStatus
from app.rules.base import RuleOutcome


class DefaultActiveRule:
    name = "default_active"

    def evaluate(self, campaign: Campaign, now: datetime) -> Optional[RuleOutcome]:
        return RuleOutcome(
            target_status=CampaignStatus.active,
            triggered_rule=self.name,
            rule_details="All checks passed; set target_status=active",
        )
