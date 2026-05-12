import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from aiogram import Router, F
from aiogram.types import CallbackQuery

import database as db
from game.procurement import buy_materials
from game.models import SUPPLIERS
from keyboards.main import procurement_kb

router = Router()


def _procurement_text(player, extra: str = "") -> str:
    lines = []
    for key, s in SUPPLIERS.items():
        lines.append(
            f"  {s['emoji']} {s['name']}: ${s['price']}/ед., качество {int(s['quality']*100)}%"
        )
    text = (
        f"🛒 <b>Закупки сырья</b>\n"
        f"{'─'*28}\n"
        f"💰 Баланс: <b>${player.balance:,.0f}</b>\n"
        f"🧱 Сырьё на складе: <b>{player.raw_materials} ед.</b>\n\n"
        f"<b>Поставщики:</b>\n"
        + "\n".join(lines)
    )
    if extra:
        text += f"\n\n{extra}"
    return text


@router.callback_query(F.data == "menu:procurement")
async def show_procurement(callback: CallbackQuery):
    player = await db.get_player(callback.from_user.id)
    if not player:
        await callback.answer("Сначала /start")
        return
    await callback.message.edit_text(
        _procurement_text(player), parse_mode="HTML", reply_markup=procurement_kb()
    )
    await callback.answer()


@router.callback_query(F.data.startswith("buy:"))
async def do_buy(callback: CallbackQuery):
    player = await db.get_player(callback.from_user.id)
    if not player:
        await callback.answer("Сначала /start")
        return

    parts = callback.data.split(":")
    supplier_key = parts[1]
    quantity = int(parts[2])

    ok, msg, cost = buy_materials(player, supplier_key, quantity)
    if ok:
        await db.save_player(player)
        await db.add_transaction(
            player.user_id, "expense", -cost,
            f"Закупка {quantity} ед. сырья ({supplier_key})", player.current_turn,
        )

    await callback.message.edit_text(
        _procurement_text(player, msg), parse_mode="HTML", reply_markup=procurement_kb()
    )
    await callback.answer()
