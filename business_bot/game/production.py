import math
from .models import Player, RAW_PER_PRODUCT


def get_production_capacity(player: Player) -> int:
    """Max products per cycle given current workers and raw materials."""
    manager_bonus = 1.20 if player.managers > 0 else 1.0
    base = player.workers * manager_bonus
    capacity_by_workers = math.floor(base)
    capacity_by_raw = player.raw_materials // RAW_PER_PRODUCT
    return min(capacity_by_workers, capacity_by_raw)


def start_production(player: Player, cycles: int) -> tuple[bool, str]:
    capacity = get_production_capacity(player)
    if capacity == 0:
        if player.workers == 0:
            return False, "Нет рабочих для производства. Наймите сотрудников в разделе HR."
        return False, f"Недостаточно сырья. Нужно минимум {RAW_PER_PRODUCT} ед. сырья."
    if cycles <= 0:
        return False, "Укажите количество циклов больше 0."
    player.production_running = True
    player.production_cycles_left = cycles
    return True, f"Производство запущено на {cycles} цикл(ов). Мощность: {capacity} ед./цикл."


def run_production_cycle(player: Player) -> tuple[int, int, str]:
    """Execute one production cycle. Returns (produced, wasted, message)."""
    if not player.production_running or player.production_cycles_left <= 0:
        return 0, 0, ""

    capacity = get_production_capacity(player)
    if capacity == 0:
        player.production_running = False
        player.production_cycles_left = 0
        return 0, 0, "Производство остановлено: нет сырья или рабочих."

    import random
    defect_rate = 1.0 - player.raw_material_quality
    produced_raw = capacity
    wasted = sum(1 for _ in range(produced_raw) if random.random() < defect_rate)
    produced = produced_raw - wasted

    raw_used = produced_raw * RAW_PER_PRODUCT
    player.raw_materials -= raw_used
    player.products += produced
    player.production_cycles_left -= 1

    if player.production_cycles_left <= 0:
        player.production_running = False

    msg = f"Произведено: {produced} ед."
    if wasted > 0:
        msg += f", брак: {wasted} ед."
    return produced, wasted, msg
