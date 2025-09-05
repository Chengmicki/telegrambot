from datetime import datetime
import uuid

def now_iso():
    return datetime.utcnow().isoformat() + "Z"

def make_request_id(prefix="req"):
    return f"{prefix}_{uuid.uuid4().hex[:8]}"

def make_tx_id():
    return f"tx_{uuid.uuid4().hex[:10]}"