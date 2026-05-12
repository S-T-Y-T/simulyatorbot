import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from aiogram import Router, F
from aiogram.types import CallbackQuery

import database as db
from game.production import start_production, get_production_capacity
from game.models import RAW_PER_PRODUCT
from keyboards.main import production_kb, back_kb
from handlers.dashboard import edit_to_dashboard

router = Router()


def _production_text(player, extra: str = "") -> str:
    capacity = get_production_capacity(player)
    quality_pct = int(player.raw_material_quality * 100)
    status = "🟢 Работает" if player.production_running else "🔴 Остановлено"
    cycles = f" | Осталось: {player.production_cycles_left} цикл." if player.production_running else ""
    text = (
        f"📦 <b>Производство</b>\n"
        f"{'─'*28}\n"
        f"Статус: {status}{cycles}\n"
        f"Мощность: <b>{capacity} ед./цикл</b>\n"
        f"Рабочие: <b>{player.workers}</b> | Менеджеры: <b>{player.managers}</b>\n"
        f"Сырьё: <b>{player.raw_materials} ед.</b> | Качество: <b>{quality_pct}%</b>\n"
        f"Продуктов на складе: <b>{player.products}</b>\n"
        f"Формула: {RAW_PER_PRODUCT} ед. сырья + 1 рабочий-час → 1 продукт"
    )
    if extra:
        text += f"\n\n{extra}"
    return text


@router.callback_query(F.data == "menu:production")
async def show_production(callback: CallbackQuery):
    player = await db.get_player(callback.from_user.id)
    if not player:
        await callback.answer("Сначала /start")
        return
    await callback.message.edit_text(
        _production_text(player),
        parse_mode="HTML",
        reply_markup=production_kb(player.production_running),
    )
    await callback.answer()


@router.callback_query(F.data.startswith("prod:start:"))
async def start_prod(callback: CallbackQuery):
    player = await db.get_player(callback.from_user.id)
    if not player:
        await callback.answer("Сначала /start")
        return
    cycles = int(callback.data.split(":")[2])
    ok, msg = start_production(player, cycles)
    if ok:
        await db.save_player(player)
    await callback.message.edit_text(
        _production_text(player, msg),
        parse_mode="HTML",
        reply_markup=production_kb(player.production_running),
    )
    await callback.answer()


@router.callback_query(F.data == "prod:stop")
async def stop_prod(callback: CallbackQuery):
    player = await db.get_player(callback.from_user.id)
    if not player:
        await callback.answer("Сначала /start")
        return
    player.production_running = False
    player.production_cycles_left = 0
    await db.save_player(player)
    await callback.message.edit_text(
        _production_text(player, "⏹ Производство остановлено."),
        parse_mode="HTML",
        reply_markup=production_kb(False),
    )
    await callback.answer()
