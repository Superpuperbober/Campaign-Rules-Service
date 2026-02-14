from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Optional, Protocol

from app.models.campaign import Campaign, CampaignStatus


@dataclass(frozen=True)
class RuleOutcome:
    target_status: CampaignStatus
    triggered_rule: str
    rule_details: str
    stop_processing: bool = False  # для правила is_managed=false


class Rule(Protocol):
    name: str

    def evaluate(self, campaign: Campaign, now: datetime) -> Optional[RuleOutcome]:
        ...
