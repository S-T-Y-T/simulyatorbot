from dataclasses import dataclass, field
from typing import Optional
from datetime import datetime


@dataclass
class Player:
    user_id: int
    username: str
    balance: float = 50000.0
    raw_materials: int = 100
    products: int = 0
    workers: int = 2
    managers: int = 0
    reputation: int = 50
    current_turn: int = 1
    production_running: bool = False
    production_cycles_left: int = 0
    sales_channel: str = "market"
    product_price: float = 50.0
    raw_material_quality: float = 0.85
    created_at: Optional[str] = None
    updated_at: Optional[str] = None


@dataclass
class Transaction:
    user_id: int
    type: str          # income / expense / event
    amount: float
    description: str
    turn: int
    created_at: Optional[str] = None
    id: Optional[int] = None


@dataclass
class EventLog:
    user_id: int
    event_type: str    # positive / negative / neutral
    description: str
    turn: int
    created_at: Optional[str] = None
    id: Optional[int] = None


SUPPLIERS = {
    "cheap": {
        "name": "Дешёвый поставщик",
        "price": 10,
        "quality": 0.60,
        "emoji": "💸",
    },
    "medium": {
        "name": "Средний поставщик",
        "price": 18,
        "quality": 0.85,
        "emoji": "⚖️",
    },
    "premium": {
        "name": "Премиум поставщик",
        "price": 30,
        "quality": 0.99,
        "emoji": "💎",
    },
}

SALES_CHANNELS = {
    "market": {
        "name": "Рынок",
        "emoji": "🛒",
        "price_multiplier": 0.8,
        "base_demand": 30,
        "rep_required": 0,
    },
    "b2b": {
        "name": "B2B офис",
        "emoji": "🏢",
        "price_multiplier": 1.0,
        "base_demand": 20,
        "rep_required": 0,
    },
    "premium": {
        "name": "Премиум",
        "emoji": "⭐",
        "price_multiplier": 1.4,
        "base_demand": 10,
        "rep_required": 70,
    },
}

FIXED_COSTS = {
    "rent": 2000,
    "salary_worker": 1500,
    "salary_manager": 3000,
}

HIRE_COSTS = {
    "worker": {"one_time": 500, "salary": 1500},
    "manager": {"one_time": 2000, "salary": 3000},
}

MAX_EMPLOYEES = 10
RAW_PER_PRODUCT = 3
