from typing import Optional
from uuid import UUID

from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.models.schedule import CampaignSchedule
from app.schemas.schedule import ScheduleCreate


def add_schedule_slot(db: Session, campaign_id: UUID, data: ScheduleCreate) -> CampaignSchedule:
    obj = CampaignSchedule(campaign_id=campaign_id, **data.model_dump())
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj


def list_schedule_slots(db: Session, campaign_id: UUID) -> list[CampaignSchedule]:
    stmt = (
        select(CampaignSchedule)
        .where(CampaignSchedule.campaign_id == campaign_id)
        .order_by(CampaignSchedule.day_of_week.asc(), CampaignSchedule.start_time.asc())
    )
    return list(db.execute(stmt).scalars().all())


def delete_schedule_slot(db: Session, campaign_id: UUID, slot_id: UUID) -> bool:
    stmt = delete(CampaignSchedule).where(
        CampaignSchedule.campaign_id == campaign_id,
        CampaignSchedule.id == slot_id,
    )
    res = db.execute(stmt)
    db.commit()
    return res.rowcount > 0


def delete_all_schedule_slots(db: Session, campaign_id: UUID) -> int:
    stmt = delete(CampaignSchedule).where(CampaignSchedule.campaign_id == campaign_id)
    res = db.execute(stmt)
    db.commit()
    return int(res.rowcount or 0)
