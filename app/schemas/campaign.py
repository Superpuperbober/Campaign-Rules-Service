from decimal import Decimal
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, Field

from app.models.campaign import CampaignStatus
from app.schemas.common import ORMBase, IdMixin, TimestampsMixin


class CampaignCreate(BaseModel):
    name: str = Field(min_length=1, max_length=255)

    is_managed: bool = True
    current_status: CampaignStatus = CampaignStatus.active
    target_status: CampaignStatus = CampaignStatus.active

    schedule_enabled: bool = False

    stock_days_left: int = 0
    stock_days_min: Optional[int] = None

    spend_today: Decimal = Decimal("0.00")
    budget_limit: Optional[Decimal] = None


class CampaignUpdate(BaseModel):
    name: Optional[str] = Field(default=None, min_length=1, max_length=255)

    is_managed: Optional[bool] = None
    current_status: Optional[CampaignStatus] = None
    target_status: Optional[CampaignStatus] = None

    schedule_enabled: Optional[bool] = None

    stock_days_left: Optional[int] = None
    stock_days_min: Optional[int] = None

    spend_today: Optional[Decimal] = None
    budget_limit: Optional[Decimal] = None


class CampaignRead(ORMBase, IdMixin, TimestampsMixin):
    name: str

    is_managed: bool
    current_status: CampaignStatus
    target_status: CampaignStatus

    schedule_enabled: bool

    stock_days_left: int
    stock_days_min: Optional[int]

    spend_today: Decimal
    budget_limit: Optional[Decimal]


class CampaignListItem(ORMBase):
    id: UUID
    name: str
    is_managed: bool
    current_status: CampaignStatus
    target_status: CampaignStatus
