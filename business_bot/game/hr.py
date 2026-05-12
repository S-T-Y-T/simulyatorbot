from .models import Player, HIRE_COSTS, MAX_EMPLOYEES, FIXED_COSTS


def total_employees(player: Player) -> int:
    return player.workers + player.managers


def hire_worker(player: Player) -> tuple[bool, str]:
    if total_employees(player) >= MAX_EMPLOYEES:
        return False, f"Достигнут лимит сотрудников ({MAX_EMPLOYEES})."
    cost = HIRE_COSTS["worker"]["one_time"]
    if player.balance < cost:
        return False, f"Недостаточно средств. Нужно ${cost:,} (единовременно)."
    player.balance -= cost
    player.workers += 1
    salary = HIRE_COSTS["worker"]["salary"]
    return True, (
        f"✅ Нанят рабочий!\n"
        f"Единовременно: -${cost:,}\n"
        f"Зарплата каждый ход: ${salary:,}"
    )


def hire_manager(player: Player) -> tuple[bool, str]:
    if total_employees(player) >= MAX_EMPLOYEES:
        return False, f"Достигнут лимит сотрудников ({MAX_EMPLOYEES})."
    cost = HIRE_COSTS["manager"]["one_time"]
    if player.balance < cost:
        return False, f"Недостаточно средств. Нужно ${cost:,} (единовременно)."
    player.balance -= cost
    player.managers += 1
    salary = HIRE_COSTS["manager"]["salary"]
    return True, (
        f"✅ Нанят менеджер!\n"
        f"Единовременно: -${cost:,}\n"
        f"Зарплата каждый ход: ${salary:,}\n"
        f"Бонус: +20% к скорости производства"
    )


def fire_worker(player: Player) -> tuple[bool, str]:
    if player.workers <= 0:
        return False, "Нет рабочих для увольнения."
    severance = FIXED_COSTS["salary_worker"]
    player.balance -= severance
    player.workers -= 1
    return True, f"Рабочий уволен. Выходное пособие: -${severance:,}"


def fire_manager(player: Player) -> tuple[bool, str]:
    if player.managers <= 0:
        return False, "Нет менеджеров для увольнения."
    severance = FIXED_COSTS["salary_manager"]
    player.balance -= severance
    player.managers -= 1
    return True, f"Менеджер уволен. Выходное пособие: -${severance:,}"
