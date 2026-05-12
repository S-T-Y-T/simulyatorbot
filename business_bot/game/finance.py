from .models import Player, FIXED_COSTS


def calculate_fixed_costs(player: Player) -> dict:
    rent = FIXED_COSTS["rent"]
    worker_salary = FIXED_COSTS["salary_worker"] * player.workers
    manager_salary = FIXED_COSTS["salary_manager"] * player.managers
    total = rent + worker_salary + manager_salary
    return {
        "rent": rent,
        "worker_salary": worker_salary,
        "manager_salary": manager_salary,
        "total": total,
    }


def deduct_fixed_costs(player: Player) -> tuple[dict, bool]:
    """Deduct fixed costs. Returns (costs_dict, bankrupt)."""
    costs = calculate_fixed_costs(player)
    player.balance -= costs["total"]
    bankrupt = player.balance < 0
    return costs, bankrupt


def format_pnl(transactions: list, current_turn: int) -> str:
    income = sum(t["amount"] for t in transactions if t["type"] == "income" and t["amount"] > 0)
    expenses = sum(abs(t["amount"]) for t in transactions if t["type"] == "expense")
    profit = income - expenses
    sign = "+" if profit >= 0 else ""
    return (
        f"📊 <b>P&L — ход {current_turn}</b>\n\n"
        f"💚 Доходы:   ${income:>10,.0f}\n"
        f"❤️ Расходы:  ${expenses:>10,.0f}\n"
        f"{'─'*28}\n"
        f"{'📈' if profit >= 0 else '📉'} Прибыль: {sign}${profit:>9,.0f}"
    )
