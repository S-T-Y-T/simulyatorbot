import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from aiogram import Router, F
from aiogram.types import CallbackQuery

import database as db
from game.finance import deduct_fixed_costs
from game.production import run_production_cycle
from game.sales import run_sales
from game.events import maybe_trigger_event
from handlers.dashboard import edit_to_dashboard, build_dashboard_text
from keyboards.main import dashboard_kb

router = Router()


@router.callback_query(F.data == "action:next_turn")
async def next_turn(callback: CallbackQuery):
    player = await db.get_player(callback.from_user.id)
    if not player:
        await callback.answer("Сначала /start")
        return

    turn = player.current_turn
    summary_lines = [f"<b>📋 Итоги хода {turn}</b>\n{'─'*28}"]

    # 1. Fixed costs
    costs, bankrupt = deduct_fixed_costs(player)
    summary_lines.append(
        f"🏠 Аренда: -${costs['rent']:,}\n"
        f"👷 Зарплаты: -${costs['worker_salary'] + costs['manager_salary']:,}\n"
        f"📌 Расходы: -${costs['total']:,}"
    )
    await db.add_transaction(
        player.user_id, "expense", -costs["total"],
        "Фиксированные расходы", turn,
    )

    if bankrupt:
        summary_lines.append("⚠️ <b>БАНКРОТСТВО!</b> Баланс ушёл в минус.")
        player.current_turn += 1
        await db.save_player(player)
        text = "\n\n".join(summary_lines) + "\n\n" + build_dashboard_text(player)
        await callback.message.edit_text(text, parse_mode="HTML", reply_markup=dashboard_kb())
        await callback.answer()
        return

    # 2. Production
    produced, wasted, prod_msg = run_production_cycle(player)
    if prod_msg:
        summary_lines.append(f"🏭 Производство: {prod_msg}")

    # 3. Sales
    units_sold, revenue, sales_msg = run_sales(player)
    if units_sold > 0:
        summary_lines.append(f"🏪 Продажи: {sales_msg}")
        await db.add_transaction(
            player.user_id, "income", revenue,
            f"Продажа {units_sold} ед.", turn,
        )
    else:
        summary_lines.append(f"🏪 Продажи: {sales_msg}")

    # 4. Random event
    event_result = maybe_trigger_event(player)
    if event_result:
        e_type, e_desc, e_effect = event_result
        emoji = {"positive": "🎉", "negative": "⚠️", "neutral": "ℹ️"}.get(e_type, "🎲")
        summary_lines.append(f"{emoji} Событие: {e_desc}\n   Эффект: {e_effect}")
        await db.add_event_log(player.user_id, e_type, e_desc, turn)

    player.current_turn += 1
    await db.save_player(player)

    text = "\n\n".join(summary_lines) + "\n\n" + build_dashboard_text(player)
    await callback.message.edit_text(text, parse_mode="HTML", reply_markup=dashboard_kb())
    await callback.answer()


@router.callback_query(F.data == "menu:dashboard")
async def back_to_dashboard(callback: CallbackQuery):
    player = await db.get_player(callback.from_user.id)
    if not player:
        await callback.answer("Сначала /start")
        return
    await edit_to_dashboard(callback, player)
