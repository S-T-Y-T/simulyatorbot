import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from aiogram.types import Message, CallbackQuery

import database as db
from game.models import Player, SALES_CHANNELS
from keyboards.main import dashboard_kb


def build_dashboard_text(player: Player) -> str:
    prod_status = "🟢 Работает" if player.production_running else "🔴 Остановлено"
    cycles_info = f" ({player.production_cycles_left} цикл.)" if player.production_running else ""
    channel = SALES_CHANNELS.get(player.sales_channel, SALES_CHANNELS["market"])
    return (
        f"🏭 <b>БИЗНЕС СИМУЛЯТОР</b>\n"
        f"{'─' * 28}\n"
        f"💰 Баланс:        <b>${player.balance:>12,.0f}</b>\n"
        f"📦 Продуктов:     <b>{player.products:>12} шт</b>\n"
        f"🧱 Сырья:         <b>{player.raw_materials:>12} ед</b>\n"
        f"👥 Сотрудников:   <b>{player.workers}р + {player.managers}м = {player.workers+player.managers}</b>\n"
        f"⭐ Репутация:     <b>{player.reputation}/100</b>\n"
        f"🔄 Ход:           <b>{player.current_turn}</b>\n"
        f"{'─' * 28}\n"
        f"🏭 Производство:  {prod_status}{cycles_info}\n"
        f"🏪 Канал продаж:  {channel['emoji']} {channel['name']}\n"
        f"💲 Цена товара:   <b>${player.product_price:,.2f}</b>"
    )


async def send_dashboard(message: Message, player: Player):
    await message.answer(
        build_dashboard_text(player),
        parse_mode="HTML",
        reply_markup=dashboard_kb(),
    )


async def edit_to_dashboard(callback: CallbackQuery, player: Player):
    await callback.message.edit_text(
        build_dashboard_text(player),
        parse_mode="HTML",
        reply_markup=dashboard_kb(),
    )
    await callback.answer()
