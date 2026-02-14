from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.schemas.schedule import ScheduleCreate, ScheduleRead
from app.services import campaigns as campaigns_svc
from app.services import schedules as schedules_svc

router = APIRouter(prefix="/campaigns/{campaign_id}/schedule", tags=["schedules"])


@router.get("", response_model=list[ScheduleRead])
def list_slots(campaign_id: UUID, db: Session = Depends(get_db)):
    # проверим, что кампания существует
    if not campaigns_svc.get_campaign(db, campaign_id):
        raise HTTPException(status_code=404, detail="Campaign not found")
    return schedules_svc.list_schedule_slots(db, campaign_id)


@router.post("", response_model=ScheduleRead, status_code=status.HTTP_201_CREATED)
def add_slot(campaign_id: UUID, payload: ScheduleCreate, db: Session = Depends(get_db)):
    if not campaigns_svc.get_campaign(db, campaign_id):
        raise HTTPException(status_code=404, detail="Campaign not found")
    return schedules_svc.add_schedule_slot(db, campaign_id, payload)


@router.delete("/{slot_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_slot(campaign_id: UUID, slot_id: UUID, db: Session = Depends(get_db)):
    if not campaigns_svc.get_campaign(db, campaign_id):
        raise HTTPException(status_code=404, detail="Campaign not found")
    ok = schedules_svc.delete_schedule_slot(db, campaign_id, slot_id)
    if not ok:
        raise HTTPException(status_code=404, detail="Schedule slot not found")
    return None


@router.delete("", status_code=status.HTTP_200_OK)
def delete_all_slots(campaign_id: UUID, db: Session = Depends(get_db)):
    if not campaigns_svc.get_campaign(db, campaign_id):
        raise HTTPException(status_code=404, detail="Campaign not found")
    deleted = schedules_svc.delete_all_schedule_slots(db, campaign_id)
    return {"deleted": deleted}
