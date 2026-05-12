import aiosqlite
from datetime import datetime
from typing import Optional
from game.models import Player, Transaction, EventLog

DB_PATH = "business_bot.db"


async def init_db(db_path: str = DB_PATH):
    async with aiosqlite.connect(db_path) as db:
        await db.execute("""
            CREATE TABLE IF NOT EXISTS players (
                user_id INTEGER PRIMARY KEY,
                username TEXT,
                balance REAL DEFAULT 50000,
                raw_materials INTEGER DEFAULT 100,
                products INTEGER DEFAULT 0,
                workers INTEGER DEFAULT 2,
                managers INTEGER DEFAULT 0,
                reputation INTEGER DEFAULT 50,
                current_turn INTEGER DEFAULT 1,
                production_running INTEGER DEFAULT 0,
                production_cycles_left INTEGER DEFAULT 0,
                sales_channel TEXT DEFAULT 'market',
                product_price REAL DEFAULT 50.0,
                raw_material_quality REAL DEFAULT 0.85,
                created_at TEXT,
                updated_at TEXT
            )
        """)
        await db.execute("""
            CREATE TABLE IF NOT EXISTS transactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                type TEXT,
                amount REAL,
                description TEXT,
                turn INTEGER,
                created_at TEXT
            )
        """)
        await db.execute("""
            CREATE TABLE IF NOT EXISTS events_log (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                event_type TEXT,
                description TEXT,
                turn INTEGER,
                created_at TEXT
            )
        """)
        await db.commit()


async def get_player(user_id: int, db_path: str = DB_PATH) -> Optional[Player]:
    async with aiosqlite.connect(db_path) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            "SELECT * FROM players WHERE user_id = ?", (user_id,)
        ) as cursor:
            row = await cursor.fetchone()
            if row is None:
                return None
            return Player(
                user_id=row["user_id"],
                username=row["username"],
                balance=row["balance"],
                raw_materials=row["raw_materials"],
                products=row["products"],
                workers=row["workers"],
                managers=row["managers"],
                reputation=row["reputation"],
                current_turn=row["current_turn"],
                production_running=bool(row["production_running"]),
                production_cycles_left=row["production_cycles_left"],
                sales_channel=row["sales_channel"],
                product_price=row["product_price"],
                raw_material_quality=row["raw_material_quality"],
                created_at=row["created_at"],
                updated_at=row["updated_at"],
            )


async def create_player(user_id: int, username: str, db_path: str = DB_PATH) -> Player:
    now = datetime.utcnow().isoformat()
    player = Player(user_id=user_id, username=username, created_at=now, updated_at=now)
    async with aiosqlite.connect(db_path) as db:
        await db.execute(
            """
            INSERT INTO players (
                user_id, username, balance, raw_materials, products, workers, managers,
                reputation, current_turn, production_running, production_cycles_left,
                sales_channel, product_price, raw_material_quality, created_at, updated_at
            ) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
            """,
            (
                player.user_id, player.username, player.balance, player.raw_materials,
                player.products, player.workers, player.managers, player.reputation,
                player.current_turn, int(player.production_running),
                player.production_cycles_left, player.sales_channel,
                player.product_price, player.raw_material_quality,
                player.created_at, player.updated_at,
            ),
        )
        await db.commit()
    return player


async def save_player(player: Player, db_path: str = DB_PATH):
    player.updated_at = datetime.utcnow().isoformat()
    async with aiosqlite.connect(db_path) as db:
        await db.execute(
            """
            UPDATE players SET
                username=?, balance=?, raw_materials=?, products=?, workers=?,
                managers=?, reputation=?, current_turn=?, production_running=?,
                production_cycles_left=?, sales_channel=?, product_price=?,
                raw_material_quality=?, updated_at=?
            WHERE user_id=?
            """,
            (
                player.username, player.balance, player.raw_materials, player.products,
                player.workers, player.managers, player.reputation, player.current_turn,
                int(player.production_running), player.production_cycles_left,
                player.sales_channel, player.product_price, player.raw_material_quality,
                player.updated_at, player.user_id,
            ),
        )
        await db.commit()


async def reset_player(user_id: int, username: str, db_path: str = DB_PATH) -> Player:
    async with aiosqlite.connect(db_path) as db:
        await db.execute("DELETE FROM players WHERE user_id=?", (user_id,))
        await db.execute("DELETE FROM transactions WHERE user_id=?", (user_id,))
        await db.execute("DELETE FROM events_log WHERE user_id=?", (user_id,))
        await db.commit()
    return await create_player(user_id, username, db_path)


async def add_transaction(
    user_id: int, tx_type: str, amount: float,
    description: str, turn: int, db_path: str = DB_PATH
):
    now = datetime.utcnow().isoformat()
    async with aiosqlite.connect(db_path) as db:
        await db.execute(
            "INSERT INTO transactions (user_id, type, amount, description, turn, created_at) VALUES (?,?,?,?,?,?)",
            (user_id, tx_type, amount, description, turn, now),
        )
        await db.commit()


async def get_transactions(user_id: int, limit: int = 10, db_path: str = DB_PATH) -> list:
    async with aiosqlite.connect(db_path) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            "SELECT * FROM transactions WHERE user_id=? ORDER BY id DESC LIMIT ?",
            (user_id, limit),
        ) as cursor:
            rows = await cursor.fetchall()
            return [dict(r) for r in rows]


async def add_event_log(
    user_id: int, event_type: str, description: str,
    turn: int, db_path: str = DB_PATH
):
    now = datetime.utcnow().isoformat()
    async with aiosqlite.connect(db_path) as db:
        await db.execute(
            "INSERT INTO events_log (user_id, event_type, description, turn, created_at) VALUES (?,?,?,?,?)",
            (user_id, event_type, description, turn, now),
        )
        await db.commit()


async def get_stats(user_id: int, db_path: str = DB_PATH) -> dict:
    async with aiosqlite.connect(db_path) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            "SELECT COALESCE(SUM(amount),0) as total FROM transactions WHERE user_id=? AND type='income'",
            (user_id,),
        ) as cur:
            income_row = await cur.fetchone()

        async with db.execute(
            "SELECT COALESCE(SUM(amount),0) as total FROM transactions WHERE user_id=? AND type='expense'",
            (user_id,),
        ) as cur:
            expense_row = await cur.fetchone()

        async with db.execute(
            "SELECT COUNT(*) as cnt FROM events_log WHERE user_id=?", (user_id,)
        ) as cur:
            events_row = await cur.fetchone()

    return {
        "total_income": income_row["total"],
        "total_expense": abs(expense_row["total"]),
        "events_count": events_row["cnt"],
    }
