from datetime import time
from uuid import UUID

from pydantic import BaseModel, Field

from app.schemas.common import ORMBase, IdMixin


class ScheduleCreate(BaseModel):
    day_of_week: int = Field(ge=0, le=6)
    start_time: time
    end_time: time


class ScheduleRead(ORMBase, IdMixin):
    campaign_id: UUID
    day_of_week: int
    start_time: time
    end_time: time
