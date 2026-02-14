from datetime import datetime
from typing import Optional

from app.models.campaign import Campaign, CampaignStatus
from app.rules.base import RuleOutcome


class BudgetExceededRule:
    name = "budget_exceeded"

    def evaluate(self, campaign: Campaign, now: datetime) -> Optional[RuleOutcome]:
        if campaign.budget_limit is None:
            return None
        if campaign.spend_today >= campaign.budget_limit:
            return RuleOutcome(
                target_status=CampaignStatus.paused,
                triggered_rule=self.name,
                rule_details=f"Budget exceeded: spend_today={campaign.spend_today} >= budget_limit={campaign.budget_limit}",
            )
        return None
