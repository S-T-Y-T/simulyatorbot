import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from aiogram import Router
from aiogram.filters import Command
from aiogram.types import Message

import database as db
from handlers.dashboard import send_dashboard

router = Router()


@router.message(Command("start"))
async def cmd_start(message: Message):
    user_id = message.from_user.id
    username = message.from_user.username or message.from_user.first_name or str(user_id)

    player = await db.get_player(user_id)
    if player is None:
        player = await db.create_player(user_id, username)
        welcome = (
            "👋 <b>Добро пожаловать в Бизнес Симулятор!</b>\n\n"
            "Вы — новый предприниматель. У вас есть:\n"
            "💰 <b>$50,000</b> стартового капитала\n"
            "👷 <b>2 рабочих</b>\n"
            "🧱 <b>100 ед.</b> сырья\n"
            "⭐ <b>Репутация: 50/100</b>\n\n"
            "Производите товары, закупайте сырьё, управляйте персоналом и продавайте продукцию. "
            "Ваша цель — максимизировать прибыль!\n\n"
        )
        await message.answer(welcome, parse_mode="HTML")

    await send_dashboard(message, player)


@router.message(Command("reset"))
async def cmd_reset(message: Message):
    user_id = message.from_user.id
    username = message.from_user.username or message.from_user.first_name or str(user_id)
    player = await db.reset_player(user_id, username)
    await message.answer(
        "🔄 <b>Игра сброшена!</b>\nВсе данные удалены. Начинаем сначала.",
        parse_mode="HTML",
    )
    await send_dashboard(message, player)


@router.message(Command("stats"))
async def cmd_stats(message: Message):
    user_id = message.from_user.id
    player = await db.get_player(user_id)
    if player is None:
        await message.answer("Вы ещё не начали игру. Используйте /start")
        return

    stats = await db.get_stats(user_id)
    profit = stats["total_income"] - stats["total_expense"]
    sign = "+" if profit >= 0 else ""
    text = (
        f"📊 <b>Статистика</b>\n\n"
        f"🔄 Ходов сыграно: <b>{player.current_turn - 1}</b>\n"
        f"💰 Текущий баланс: <b>${player.balance:,.0f}</b>\n"
        f"💚 Всего заработано: <b>${stats['total_income']:,.0f}</b>\n"
        f"❤️ Всего потрачено: <b>${stats['total_expense']:,.0f}</b>\n"
        f"📈 Общая прибыль: <b>{sign}${profit:,.0f}</b>\n"
        f"⭐ Репутация: <b>{player.reputation}/100</b>\n"
        f"🎲 Событий: <b>{stats['events_count']}</b>"
    )
    await message.answer(text, parse_mode="HTML")
