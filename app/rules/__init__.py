from app.rules.budget_exceeded import BudgetExceededRule
from app.rules.default_active import DefaultActiveRule
from app.rules.engine import RulesEngine
from app.rules.low_stock import LowStockRule
from app.rules.managed_disabled import ManagedDisabledRule
from app.rules.schedule_rule import ScheduleRule


def build_engine() -> RulesEngine:
    # порядок важен: приоритет сверху вниз
    rules = [
        ManagedDisabledRule(),
        ScheduleRule(),
        LowStockRule(),
        BudgetExceededRule(),
        DefaultActiveRule(),
    ]
    return RulesEngine(rules)
