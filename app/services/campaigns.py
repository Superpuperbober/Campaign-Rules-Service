from datetime import datetime
from typing import Optional
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.campaign import Campaign
from app.schemas.campaign import CampaignCreate, CampaignUpdate


def create_campaign(db: Session, data: CampaignCreate) -> Campaign:
    obj = Campaign(**data.model_dump())
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj


def get_campaign(db: Session, campaign_id: UUID) -> Optional[Campaign]:
    return db.get(Campaign, campaign_id)


def list_campaigns(db: Session, needs_sync: Optional[bool] = None) -> list[Campaign]:
    stmt = select(Campaign).order_by(Campaign.created_at.desc())
    if needs_sync is True:
        stmt = stmt.where(Campaign.current_status != Campaign.target_status)
    res = db.execute(stmt).scalars().all()
    return list(res)


def update_campaign(db: Session, obj: Campaign, data: CampaignUpdate) -> Campaign:
    patch = data.model_dump(exclude_unset=True)
    for k, v in patch.items():
        setattr(obj, k, v)
    obj.updated_at = datetime.utcnow()

    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj


def delete_campaign(db: Session, obj: Campaign) -> None:
    db.delete(obj)
    db.commit()
