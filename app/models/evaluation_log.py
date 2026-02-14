from datetime import datetime
from uuid import uuid4, UUID

from sqlalchemy import DateTime, ForeignKey, String, Text
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


class RuleEvaluationLog(Base):
    __tablename__ = "rule_evaluation_logs"

    id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, default=uuid4)

    campaign_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("campaigns.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    evaluated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=datetime.utcnow)

    triggered_rule: Mapped[str] = mapped_column(String(64), nullable=False)
    rule_details: Mapped[str] = mapped_column(Text, nullable=False)

    # Для истории удобно хранить результат вычисления:
    target_status: Mapped[str] = mapped_column(String(16), nullable=False)
