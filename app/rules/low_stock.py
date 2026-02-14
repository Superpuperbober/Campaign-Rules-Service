from datetime import datetime
from typing import Optional

from app.models.campaign import Campaign, CampaignStatus
from app.rules.base import RuleOutcome


class LowStockRule:
    name = "low_stock"

    def evaluate(self, campaign: Campaign, now: datetime) -> Optional[RuleOutcome]:
        if campaign.stock_days_min is None:
            return None
        if campaign.stock_days_left < campaign.stock_days_min:
            return RuleOutcome(
                target_status=CampaignStatus.paused,
                triggered_rule=self.name,
                rule_details=f"Low stock: stock_days_left={campaign.stock_days_left} < stock_days_min={campaign.stock_days_min}",
            )
        return None
