from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.schemas.campaign import CampaignCreate, CampaignListItem, CampaignRead, CampaignUpdate
from app.services import campaigns as svc

router = APIRouter(prefix="/campaigns", tags=["campaigns"])


@router.post("", response_model=CampaignRead, status_code=status.HTTP_201_CREATED)
def create_campaign(payload: CampaignCreate, db: Session = Depends(get_db)):
    return svc.create_campaign(db, payload)


@router.get("", response_model=list[CampaignListItem])
def list_campaigns(
    needs_sync: Optional[bool] = Query(default=None),
    db: Session = Depends(get_db),
):
    return svc.list_campaigns(db, needs_sync=needs_sync)


@router.get("/{campaign_id}", response_model=CampaignRead)
def get_campaign(campaign_id: UUID, db: Session = Depends(get_db)):
    obj = svc.get_campaign(db, campaign_id)
    if not obj:
        raise HTTPException(status_code=404, detail="Campaign not found")
    return obj


@router.put("/{campaign_id}", response_model=CampaignRead)
def update_campaign(campaign_id: UUID, payload: CampaignUpdate, db: Session = Depends(get_db)):
    obj = svc.get_campaign(db, campaign_id)
    if not obj:
        raise HTTPException(status_code=404, detail="Campaign not found")
    return svc.update_campaign(db, obj, payload)


@router.delete("/{campaign_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_campaign(campaign_id: UUID, db: Session = Depends(get_db)):
    obj = svc.get_campaign(db, campaign_id)
    if not obj:
        raise HTTPException(status_code=404, detail="Campaign not found")
    svc.delete_campaign(db, obj)
    return None
