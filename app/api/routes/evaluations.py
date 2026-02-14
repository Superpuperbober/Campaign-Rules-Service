from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.schemas.evaluation import EvaluationLogRead, EvaluationResult
from app.services import evaluations as svc

router = APIRouter(tags=["evaluations"])


@router.post("/campaigns/{campaign_id}/evaluate", response_model=EvaluationResult)
def evaluate_campaign(
    campaign_id: UUID,
    dry_run: bool = Query(default=False),
    db: Session = Depends(get_db),
):
    try:
        return svc.evaluate_one(db, campaign_id, dry_run=dry_run)
    except KeyError:
        raise HTTPException(status_code=404, detail="Campaign not found")


@router.post("/campaigns/evaluate-all")
def evaluate_all(
    dry_run: bool = Query(default=False),
    db: Session = Depends(get_db),
):
    results = svc.evaluate_all(db, dry_run=dry_run)
    return [
        {
            "campaign_id": str(cid),
            "result": r.model_dump(),
        }
        for cid, r in results
    ]


@router.get("/campaigns/{campaign_id}/history", response_model=list[EvaluationLogRead])
def campaign_history(
    campaign_id: UUID,
    limit: Optional[int] = Query(default=100, ge=1, le=500),
    db: Session = Depends(get_db),
):
    return svc.get_history(db, campaign_id, limit=limit or 100)
