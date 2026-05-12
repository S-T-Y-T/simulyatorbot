import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from aiogram import Router, F
from aiogram.types import CallbackQuery

import database as db
from game.hr import hire_worker, hire_manager, fire_worker, fire_manager, total_employees
from game.models import HIRE_COSTS, FIXED_COSTS, MAX_EMPLOYEES
from keyboards.main import hr_kb

router = Router()


def _hr_text(player, extra: str = "") -> str:
    text = (
        f"👥 <b>Управление персоналом</b>\n"
        f"{'─'*28}\n"
        f"👷 Рабочих: <b>{player.workers}</b> (зарплата ${FIXED_COSTS['salary_worker']:,}/ход каждый)\n"
        f"👔 Менеджеров: <b>{player.managers}</b> (зарплата ${FIXED_COSTS['salary_manager']:,}/ход каждый)\n"
        f"👥 Всего: <b>{total_employees(player)}/{MAX_EMPLOYEES}</b>\n\n"
        f"<b>Стоимость найма:</b>\n"
        f"  Рабочий: ${HIRE_COSTS['worker']['one_time']:,} (единоразово)\n"
        f"  Менеджер: ${HIRE_COSTS['manager']['one_time']:,} (единоразово)\n\n"
        f"💡 Менеджер ускоряет производство на 20%"
    )
    if extra:
        text += f"\n\n{extra}"
    return text


@router.callback_query(F.data == "menu:hr")
async def show_hr(callback: CallbackQuery):
    player = await db.get_player(callback.from_user.id)
    if not player:
        await callback.answer("Сначала /start")
        return
    await callback.message.edit_text(
        _hr_text(player), parse_mode="HTML", reply_markup=hr_kb()
    )
    await callback.answer()


@router.callback_query(F.data == "hr:hire_worker")
async def do_hire_worker(callback: CallbackQuery):
    player = await db.get_player(callback.from_user.id)
    if not player:
        await callback.answer("Сначала /start")
        return
    ok, msg = hire_worker(player)
    if ok:
        await db.save_player(player)
        await db.add_transaction(
            player.user_id, "expense",
            -HIRE_COSTS["worker"]["one_time"],
            "Найм рабочего", player.current_turn,
        )
    await callback.message.edit_text(
        _hr_text(player, msg), parse_mode="HTML", reply_markup=hr_kb()
    )
    await callback.answer()


@router.callback_query(F.data == "hr:hire_manager")
async def do_hire_manager(callback: CallbackQuery):
    player = await db.get_player(callback.from_user.id)
    if not player:
        await callback.answer("Сначала /start")
        return
    ok, msg = hire_manager(player)
    if ok:
        await db.save_player(player)
        await db.add_transaction(
            player.user_id, "expense",
            -HIRE_COSTS["manager"]["one_time"],
            "Найм менеджера", player.current_turn,
        )
    await callback.message.edit_text(
        _hr_text(player, msg), parse_mode="HTML", reply_markup=hr_kb()
    )
    await callback.answer()


@router.callback_query(F.data == "hr:fire_worker")
async def do_fire_worker(callback: CallbackQuery):
    player = await db.get_player(callback.from_user.id)
    if not player:
        await callback.answer("Сначала /start")
        return
    ok, msg = fire_worker(player)
    if ok:
        await db.save_player(player)
        await db.add_transaction(
            player.user_id, "expense",
            -FIXED_COSTS["salary_worker"],
            "Выходное пособие рабочему", player.current_turn,
        )
    await callback.message.edit_text(
        _hr_text(player, msg), parse_mode="HTML", reply_markup=hr_kb()
    )
    await callback.answer()


@router.callback_query(F.data == "hr:fire_manager")
async def do_fire_manager(callback: CallbackQuery):
    player = await db.get_player(callback.from_user.id)
    if not player:
        await callback.answer("Сначала /start")
        return
    ok, msg = fire_manager(player)
    if ok:
        await db.save_player(player)
        await db.add_transaction(
            player.user_id, "expense",
            -FIXED_COSTS["salary_manager"],
            "Выходное пособие менеджеру", player.current_turn,
        )
    await callback.message.edit_text(
        _hr_text(player, msg), parse_mode="HTML", reply_markup=hr_kb()
    )
    await callback.answer()
