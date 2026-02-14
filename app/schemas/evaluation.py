from datetime import datetime
from uuid import UUID

from pydantic import BaseModel

from app.models.campaign import CampaignStatus
from app.schemas.common import ORMBase, IdMixin


class EvaluationResult(BaseModel):
    target_status: CampaignStatus
    triggered_rule: str
    rule_details: str


class EvaluationLogRead(ORMBase, IdMixin):
    campaign_id: UUID
    evaluated_at: datetime
    triggered_rule: str
    rule_details: str
    target_status: str
