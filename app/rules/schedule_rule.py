from datetime import datetime
from typing import Optional

from app.models.campaign import Campaign, CampaignStatus
from app.rules.base import RuleOutcome


class ScheduleRule:
    name = "schedule"

    def evaluate(self, campaign: Campaign, now: datetime) -> Optional[RuleOutcome]:
        if not campaign.schedule_enabled:
            return None

        # schedules backref из модели: campaign.schedules
        schedules = list(getattr(campaign, "schedules", []) or [])

        dow = now.weekday()  # 0..6, Monday=0
        current_time = now.time()

        todays = [s for s in schedules if s.day_of_week == dow]
        if not todays:
            return RuleOutcome(
                target_status=CampaignStatus.paused,
                triggered_rule=self.name,
                rule_details="Schedule enabled but no slots for today; outside active slots",
            )

        # окно: start <= t < end
        for slot in todays:
            if slot.start_time <= current_time < slot.end_time:
                return None

        return RuleOutcome(
            target_status=CampaignStatus.paused,
            triggered_rule=self.name,
            rule_details="Current time is outside active schedule slots",
        )
