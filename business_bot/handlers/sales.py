import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from aiogram import Router, F
from aiogram.types import CallbackQuery, Message
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

import database as db
from game.sales import set_price, set_channel
from game.models import SALES_CHANNELS
from keyboards.main import sales_kb, back_kb

router = Router()


class SalesState(StatesGroup):
    waiting_price = State()


def _sales_text(player, extra: str = "") -> str:
    ch = SALES_CHANNELS.get(player.sales_channel, SALES_CHANNELS["market"])
    channels_info = ""
    for key, data in SALES_CHANNELS.items():
        active = " ✅" if key == player.sales_channel else ""
        rep_note = f" (нужно реп. {data['rep_required']}+)" if data["rep_required"] > 0 else ""
        channels_info += f"  {data['emoji']} {data['name']}: ×{data['price_multiplier']} цена, спрос ~{data['base_demand']}{rep_note}{active}\n"

    text = (
        f"🏪 <b>Продажи</b>\n"
        f"{'─'*28}\n"
        f"📦 Продуктов на складе: <b>{player.products}</b>\n"
        f"💲 Цена товара: <b>${player.product_price:,.2f}</b>\n"
        f"📡 Активный канал: <b>{ch['emoji']} {ch['name']}</b>\n\n"
        f"<b>Каналы продаж:</b>\n{channels_info}"
        f"\n💡 Продажи происходят автоматически каждый ход"
    )
    if extra:
        text += f"\n\n{extra}"
    return text


@router.callback_query(F.data == "menu:sales")
async def show_sales(callback: CallbackQuery):
    player = await db.get_player(callback.from_user.id)
    if not player:
        await callback.answer("Сначала /start")
        return
    await callback.message.edit_text(
        _sales_text(player), parse_mode="HTML", reply_markup=sales_kb()
    )
    await callback.answer()


@router.callback_query(F.data.startswith("sales:channel:"))
async def do_set_channel(callback: CallbackQuery):
    player = await db.get_player(callback.from_user.id)
    if not player:
        await callback.answer("Сначала /start")
        return
    channel = callback.data.split(":")[2]
    ok, msg = set_channel(player, channel)
    if ok:
        await db.save_player(player)
    await callback.message.edit_text(
        _sales_text(player, msg), parse_mode="HTML", reply_markup=sales_kb()
    )
    await callback.answer()


@router.callback_query(F.data == "sales:set_price")
async def ask_price(callback: CallbackQuery, state: FSMContext):
    player = await db.get_player(callback.from_user.id)
    if not player:
        await callback.answer("Сначала /start")
        return
    await state.set_state(SalesState.waiting_price)
    await callback.message.edit_text(
        f"💲 <b>Установка цены</b>\n\nТекущая цена: <b>${player.product_price:,.2f}</b>\n\n"
        "Введите новую цену (например: 75):",
        parse_mode="HTML",
        reply_markup=back_kb(),
    )
    await callback.answer()


@router.message(SalesState.waiting_price)
async def receive_price(message: Message, state: FSMContext):
    player = await db.get_player(message.from_user.id)
    if not player:
        await message.answer("Сначала /start")
        await state.clear()
        return
    try:
        price = float(message.text.strip().replace(",", "."))
    except ValueError:
        await message.answer("Введите число, например: 75")
        return

    ok, msg = set_price(player, price)
    if ok:
        await db.save_player(player)
    await state.clear()
    await message.answer(
        _sales_text(player, msg), parse_mode="HTML", reply_markup=sales_kb()
    )
