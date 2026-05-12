import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from aiogram import Router, F
from aiogram.types import CallbackQuery

import database as db
from game.finance import calculate_fixed_costs, format_pnl
from keyboards.main import back_kb

router = Router()


@router.callback_query(F.data == "menu:finance")
async def show_finance(callback: CallbackQuery):
    player = await db.get_player(callback.from_user.id)
    if not player:
        await callback.answer("Сначала /start")
        return

    costs = calculate_fixed_costs(player)
    transactions = await db.get_transactions(callback.from_user.id, limit=10)

    tx_lines = ""
    for t in transactions:
        sign = "+" if t["amount"] > 0 else ""
        emoji = "💚" if t["amount"] > 0 else "❤️"
        tx_lines += f"{emoji} Ход {t['turn']}: {sign}${t['amount']:,.0f} — {t['description']}\n"

    text = (
        f"💰 <b>Финансы</b>\n"
        f"{'─'*28}\n"
        f"💰 Баланс: <b>${player.balance:,.0f}</b>\n\n"
        f"<b>Расходы каждый ход:</b>\n"
        f"  🏠 Аренда: ${costs['rent']:,}\n"
        f"  👷 Зарплата рабочих: ${costs['worker_salary']:,}\n"
        f"  👔 Зарплата менеджеров: ${costs['manager_salary']:,}\n"
        f"  📌 Итого: <b>${costs['total']:,}/ход</b>\n\n"
        f"<b>Последние транзакции:</b>\n"
        f"{tx_lines if tx_lines else '  Нет транзакций'}"
    )
    await callback.message.edit_text(text, parse_mode="HTML", reply_markup=back_kb())
    await callback.answer()


@router.callback_query(F.data == "menu:report")
async def show_report(callback: CallbackQuery):
    player = await db.get_player(callback.from_user.id)
    if not player:
        await callback.answer("Сначала /start")
        return

    transactions = await db.get_transactions(callback.from_user.id, limit=100)
    text = format_pnl(transactions, player.current_turn)
    await callback.message.edit_text(text, parse_mode="HTML", reply_markup=back_kb())
    await callback.answer()
