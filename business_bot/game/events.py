import random
from typing import Tuple, Optional
from .models import Player


EVENTS = {
    "positive": [
        {
            "id": "contract",
            "description": "Выгодный контракт! Получаете бонус +5,000$",
            "effect": "money_bonus",
            "value": 5000,
        },
        {
            "id": "supplier_discount",
            "description": "Поставщик предлагает скидку! Следующая закупка -20%",
            "effect": "rep_bonus",
            "value": 5,
        },
        {
            "id": "rep_boost",
            "description": "Положительный отзыв в СМИ! Репутация +10",
            "effect": "rep_bonus",
            "value": 10,
        },
        {
            "id": "free_materials",
            "description": "Пробная партия сырья от нового поставщика! +30 ед. сырья",
            "effect": "materials_bonus",
            "value": 30,
        },
    ],
    "negative": [
        {
            "id": "equipment_failure",
            "description": "Поломка оборудования! Производство остановлено на 1 ход. Ремонт: -2,000$",
            "effect": "production_stop",
            "value": 2000,
        },
        {
            "id": "client_complaint",
            "description": "Жалоба клиента! Репутация -8",
            "effect": "rep_penalty",
            "value": 8,
        },
        {
            "id": "price_increase",
            "description": "Рост цен на сырьё! Следующая закупка дороже на 20%",
            "effect": "money_penalty",
            "value": 1500,
        },
        {
            "id": "theft",
            "description": "Кража на складе! Потеряно 15 единиц продукции",
            "effect": "products_penalty",
            "value": 15,
        },
    ],
    "neutral": [
        {
            "id": "inspection",
            "description": "Плановая проверка прошла без нарушений. Ничего не изменилось.",
            "effect": "none",
            "value": 0,
        },
        {
            "id": "partnership_offer",
            "description": "Поступило предложение о партнёрстве. Изучаете документы...",
            "effect": "none",
            "value": 0,
        },
        {
            "id": "market_research",
            "description": "Маркетинговое исследование: ваш продукт набирает популярность.",
            "effect": "rep_bonus",
            "value": 2,
        },
    ],
}

EVENT_CHANCE = 0.20


def maybe_trigger_event(player: Player) -> Optional[Tuple[str, str, str]]:
    """Returns (event_type, description, effect_summary) or None."""
    if random.random() > EVENT_CHANCE:
        return None

    weights = [0.35, 0.40, 0.25]
    event_type = random.choices(["positive", "negative", "neutral"], weights=weights)[0]
    event = random.choice(EVENTS[event_type])

    effect_summary = _apply_effect(player, event)
    return event_type, event["description"], effect_summary


def _apply_effect(player: Player, event: dict) -> str:
    effect = event["effect"]
    value = event["value"]

    if effect == "money_bonus":
        player.balance += value
        return f"+${value:,.0f} к балансу"
    elif effect == "rep_bonus":
        player.reputation = min(100, player.reputation + value)
        return f"+{value} к репутации"
    elif effect == "materials_bonus":
        player.raw_materials += value
        return f"+{value} ед. сырья"
    elif effect == "production_stop":
        player.balance -= value
        player.production_running = False
        player.production_cycles_left = 0
        return f"-${value:,.0f}, производство остановлено"
    elif effect == "rep_penalty":
        player.reputation = max(0, player.reputation - value)
        return f"-{value} к репутации"
    elif effect == "money_penalty":
        player.balance -= value
        return f"-${value:,.0f} к балансу"
    elif effect == "products_penalty":
        lost = min(player.products, value)
        player.products -= lost
        return f"-{lost} ед. продукции"
    return "без эффекта"
