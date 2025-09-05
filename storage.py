import json
from pathlib import Path

DATA = Path("data")
USERS = DATA / "users"
TX = DATA / "transactions"

for d in (USERS, TX):
    d.mkdir(parents=True, exist_ok=True)

def user_path(tg_id: int):
    return USERS / f"{tg_id}.user.json"

def tx_path(tg_id: int):
    return TX / f"{tg_id}.tx.json"

def read_json(path: Path, default):
    if not path.exists():
        path.write_text(json.dumps(default, indent=2))
        return default
    return json.loads(path.read_text())

def write_json(path: Path, data):
    path.write_text(json.dumps(data, indent=2))

def load_user(tg_id: int):
    p = user_path(tg_id)
    default = {
        "tg_id": tg_id,
        "name": "Anon",
        "tier": "🌟 Initiate",
        "balance": 0.0,
        "total_deposited": 0.0,
        "total_withdrawn": 0.0,
        "referral_bonus": 0.0,
        "referrals_count": 0,
        "secure_mode": False,
        "daily_yield": 0.0,
        "remaining_days": 0,
        "accrued_profit": 0.0,
        "allow_withdraw": False,
        "referrer_tg": None
    }
    return read_json(p, default)

def save_user(tg_id: int, data: dict):
    write_json(user_path(tg_id), data)

def load_tx(tg_id: int):
    p = tx_path(tg_id)
    default = {
        "pending_requests": [],
        "history": []
    }
    return read_json(p, default)

def save_tx(tg_id: int, data: dict):
    write_json(tx_path(tg_id), data)