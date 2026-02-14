from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, time, timezone
from decimal import Decimal
from typing import Optional

import pytest

from app.models.campaign import CampaignStatus
from app.rules import build_engine


@dataclass
class ScheduleSlot:
    day_of_week: int
    start_time: time
    end_time: time


@dataclass
class CampaignStub:
    is_managed: bool = True
    schedule_enabled: bool = False
    schedules: list[ScheduleSlot] = field(default_factory=list)

    stock_days_left: int = 10
    stock_days_min: Optional[int] = None

    spend_today: Decimal = Decimal("0.00")
    budget_limit: Optional[Decimal] = None

    target_status: CampaignStatus = CampaignStatus.active


def dt_utc(year=2026, month=1, day=5, hour=12, minute=0, second=0) -> datetime:
    # 2026-01-05 is Monday
    return datetime(year, month, day, hour, minute, second, tzinfo=timezone.utc)


def test_rule_1_managed_disabled_stops_and_does_not_change_target():
    engine = build_engine()
    c = CampaignStub(is_managed=False, target_status=CampaignStatus.paused)
    out = engine.evaluate(c, dt_utc())
    assert out.triggered_rule == "managed_disabled"
    assert out.target_status == CampaignStatus.paused  # не меняем


def test_rule_2_schedule_outside_slots_pauses():
    engine = build_engine()
    c = CampaignStub(
        schedule_enabled=True,
        schedules=[ScheduleSlot(day_of_week=0, start_time=time(10, 0), end_time=time(11, 0))],
    )
    out = engine.evaluate(c, dt_utc(hour=12))
    assert out.triggered_rule == "schedule"
    assert out.target_status == CampaignStatus.paused


def test_rule_2_schedule_inside_slot_does_not_trigger_and_falls_through_to_default_active():
    engine = build_engine()
    c = CampaignStub(
        schedule_enabled=True,
        schedules=[ScheduleSlot(day_of_week=0, start_time=time(10, 0), end_time=time(13, 0))],
        stock_days_min=5,
        stock_days_left=10,
        budget_limit=Decimal("100.00"),
        spend_today=Decimal("1.00"),
    )
    out = engine.evaluate(c, dt_utc(hour=12))
    assert out.triggered_rule == "default_active"
    assert out.target_status == CampaignStatus.active


def test_schedule_boundary_start_inclusive():
    engine = build_engine()
    c = CampaignStub(
        schedule_enabled=True,
        schedules=[ScheduleSlot(day_of_week=0, start_time=time(10, 0), end_time=time(11, 0))],
    )
    out = engine.evaluate(c, dt_utc(hour=10, minute=0))
    # в точке start слот активен -> schedule НЕ должен сработать
    assert out.triggered_rule == "default_active"


def test_schedule_boundary_end_exclusive():
    engine = build_engine()
    c = CampaignStub(
        schedule_enabled=True,
        schedules=[ScheduleSlot(day_of_week=0, start_time=time(10, 0), end_time=time(11, 0))],
    )
    out = engine.evaluate(c, dt_utc(hour=11, minute=0))
    # в точке end слот уже НЕ активен -> schedule должен сработать
    assert out.triggered_rule == "schedule"
    assert out.target_status == CampaignStatus.paused


def test_rule_3_low_stock_pauses():
    engine = build_engine()
    c = CampaignStub(stock_days_min=5, stock_days_left=3)
    out = engine.evaluate(c, dt_utc())
    assert out.triggered_rule == "low_stock"
    assert out.target_status == CampaignStatus.paused


def test_rule_4_budget_exceeded_pauses_on_equal():
    engine = build_engine()
    c = CampaignStub(budget_limit=Decimal("100.00"), spend_today=Decimal("100.00"))
    out = engine.evaluate(c, dt_utc())
    assert out.triggered_rule == "budget_exceeded"
    assert out.target_status == CampaignStatus.paused
