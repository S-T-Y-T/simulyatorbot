import math
from .models import Player, SALES_CHANNELS


def set_price(player: Player, price: float) -> tuple[bool, str]:
    if price <= 0:
        return False, "Цена должна быть больше 0."
    player.product_price = price
    return True, f"Цена продукта установлена: ${price:,.2f}"


def set_channel(player: Player, channel: str) -> tuple[bool, str]:
    if channel not in SALES_CHANNELS:
        return False, "Неизвестный канал продаж."
    ch = SALES_CHANNELS[channel]
    if ch["rep_required"] > player.reputation:
        return False, (
            f"Для канала «{ch['name']}» нужна репутация {ch['rep_required']}+.\n"
            f"Ваша репутация: {player.reputation}/100"
        )
    player.sales_channel = channel
    return True, f"Канал продаж: {ch['emoji']} {ch['name']}"


def run_sales(player: Player) -> tuple[int, float, str]:
    """Execute sales for this turn. Returns (units_sold, revenue, message)."""
    if player.products <= 0:
        return 0, 0.0, "Нет продукции для продажи."

    ch = SALES_CHANNELS.get(player.sales_channel, SALES_CHANNELS["market"])

    rep_factor = player.reputation / 100
    price_factor = max(0.2, 1.5 - (player.product_price / 100))
    demand = math.floor(ch["base_demand"] * rep_factor * price_factor)
    demand = max(1, demand)

    units_sold = min(player.products, demand)
    revenue = units_sold * player.product_price
    player.products -= units_sold
    player.balance += revenue

    rep_delta = 1 if units_sold > 0 else 0
    player.reputation = min(100, player.reputation + rep_delta)

    msg = (
        f"Продано: {units_sold} ед. × ${player.product_price:,.2f}\n"
        f"Выручка: +${revenue:,.2f}\n"
        f"Канал: {ch['emoji']} {ch['name']}"
    )
    return units_sold, revenue, msg
