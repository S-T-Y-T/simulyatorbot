from .models import Player, SUPPLIERS


def get_supplier_info(supplier_key: str) -> dict:
    return SUPPLIERS.get(supplier_key, SUPPLIERS["medium"])


def buy_materials(player: Player, supplier_key: str, quantity: int) -> tuple[bool, str, float]:
    """Returns (success, message, total_cost)."""
    if supplier_key not in SUPPLIERS:
        return False, "Неизвестный поставщик.", 0

    supplier = SUPPLIERS[supplier_key]
    total_cost = supplier["price"] * quantity

    if quantity <= 0:
        return False, "Укажите количество больше 0.", 0
    if player.balance < total_cost:
        needed = total_cost - player.balance
        return False, (
            f"Недостаточно средств. Нужно ещё ${needed:,.0f}.\n"
            f"Ваш баланс: ${player.balance:,.0f}"
        ), 0

    player.balance -= total_cost
    player.raw_materials += quantity
    player.raw_material_quality = supplier["quality"]

    return True, (
        f"Куплено {quantity} ед. сырья у «{supplier['name']}»\n"
        f"Цена: ${supplier['price']}/ед. | Качество: {int(supplier['quality']*100)}%\n"
        f"Итого: -${total_cost:,.0f}"
    ), total_cost
