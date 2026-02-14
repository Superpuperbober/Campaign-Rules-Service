from __future__ import annotations

from datetime import datetime, timezone
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.models.campaign import Campaign
from app.models.evaluation_log import RuleEvaluationLog
from app.rules import build_engine
from app.schemas.evaluation import EvaluationResult


def evaluate_one(db: Session, campaign_id: UUID, dry_run: bool = False) -> EvaluationResult:
    stmt = (
        select(Campaign)
        .where(Campaign.id == campaign_id)
        .options(selectinload(Campaign.schedules))
    )
    campaign = db.execute(stmt).scalars().first()
    if not campaign:
        raise KeyError("Campaign not found")

    now = datetime.now(timezone.utc)
    engine = build_engine()
    outcome = engine.evaluate(campaign, now)

    # если is_managed=false — outcome.target_status уже будет campaign.target_status
    if not dry_run and not outcome.stop_processing:
        campaign.target_status = outcome.target_status
        campaign.updated_at = datetime.utcnow()
        db.add(campaign)

    if not dry_run:
        log = RuleEvaluationLog(
            campaign_id=campaign.id,
            evaluated_at=datetime.utcnow(),
            triggered_rule=outcome.triggered_rule,
            rule_details=outcome.rule_details,
            target_status=outcome.target_status.value,
        )
        db.add(log)

    if not dry_run:
        db.commit()
    else:
        db.rollback()

    return EvaluationResult(
        target_status=outcome.target_status,
        triggered_rule=outcome.triggered_rule,
        rule_details=outcome.rule_details,
    )


def evaluate_all(db: Session, dry_run: bool = False) -> list[tuple[UUID, EvaluationResult]]:
    # считаем только managed=true
    stmt = select(Campaign.id).where(Campaign.is_managed.is_(True))
    ids = list(db.execute(stmt).scalars().all())

    results: list[tuple[UUID, EvaluationResult]] = []
    for cid in ids:
        res = evaluate_one(db, cid, dry_run=dry_run)
        results.append((cid, res))

    return results


def get_history(db: Session, campaign_id: UUID, limit: int = 100) -> list[RuleEvaluationLog]:
    stmt = (
        select(RuleEvaluationLog)
        .where(RuleEvaluationLog.campaign_id == campaign_id)
        .order_by(RuleEvaluationLog.evaluated_at.desc())
        .limit(limit)
    )
    return list(db.execute(stmt).scalars().all())
