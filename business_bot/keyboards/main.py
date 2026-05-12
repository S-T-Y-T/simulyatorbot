from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder


def dashboard_kb() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="📦 Производство", callback_data="menu:production"),
        InlineKeyboardButton(text="🛒 Закупки", callback_data="menu:procurement"),
    )
    builder.row(
        InlineKeyboardButton(text="💰 Финансы", callback_data="menu:finance"),
        InlineKeyboardButton(text="👥 HR", callback_data="menu:hr"),
    )
    builder.row(
        InlineKeyboardButton(text="🏪 Продажи", callback_data="menu:sales"),
        InlineKeyboardButton(text="📊 Отчёт", callback_data="menu:report"),
    )
    builder.row(
        InlineKeyboardButton(text="▶️ Следующий ход", callback_data="action:next_turn"),
    )
    return builder.as_markup()


def back_kb() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(InlineKeyboardButton(text="◀️ Назад", callback_data="menu:dashboard"))
    return builder.as_markup()


def production_kb(running: bool) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    if running:
        builder.row(InlineKeyboardButton(text="⏹ Остановить", callback_data="prod:stop"))
    else:
        builder.row(
            InlineKeyboardButton(text="▶️ 1 цикл", callback_data="prod:start:1"),
            InlineKeyboardButton(text="▶️ 3 цикла", callback_data="prod:start:3"),
            InlineKeyboardButton(text="▶️ 5 циклов", callback_data="prod:start:5"),
        )
    builder.row(InlineKeyboardButton(text="◀️ Назад", callback_data="menu:dashboard"))
    return builder.as_markup()


def procurement_kb() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for key, qty in [("cheap", 50), ("cheap", 100), ("medium", 50), ("medium", 100), ("premium", 30), ("premium", 50)]:
        supplier_names = {"cheap": "💸 Дешёвый", "medium": "⚖️ Средний", "premium": "💎 Премиум"}
        builder.button(
            text=f"{supplier_names[key]} ×{qty}",
            callback_data=f"buy:{key}:{qty}",
        )
    builder.adjust(2)
    builder.row(InlineKeyboardButton(text="◀️ Назад", callback_data="menu:dashboard"))
    return builder.as_markup()


def hr_kb() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="➕ Нанять рабочего", callback_data="hr:hire_worker"),
        InlineKeyboardButton(text="➕ Нанять менеджера", callback_data="hr:hire_manager"),
    )
    builder.row(
        InlineKeyboardButton(text="➖ Уволить рабочего", callback_data="hr:fire_worker"),
        InlineKeyboardButton(text="➖ Уволить менеджера", callback_data="hr:fire_manager"),
    )
    builder.row(InlineKeyboardButton(text="◀️ Назад", callback_data="menu:dashboard"))
    return builder.as_markup()


def sales_kb() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="🛒 Рынок", callback_data="sales:channel:market"),
        InlineKeyboardButton(text="🏢 B2B", callback_data="sales:channel:b2b"),
        InlineKeyboardButton(text="⭐ Премиум", callback_data="sales:channel:premium"),
    )
    builder.row(InlineKeyboardButton(text="💲 Изменить цену", callback_data="sales:set_price"))
    builder.row(InlineKeyboardButton(text="◀️ Назад", callback_data="menu:dashboard"))
    return builder.as_markup()


def confirm_kb(action: str) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="✅ Подтвердить", callback_data=f"confirm:{action}"),
        InlineKeyboardButton(text="❌ Отмена", callback_data="menu:dashboard"),
    )
    return builder.as_markup()
