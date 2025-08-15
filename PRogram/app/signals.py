from datetime import datetime, timedelta
from typing import Dict

VACANT_HINTS = ["vacant","unstaged","empty","needs work","fixer","as-is"]

def compute(item: Dict, prev: Dict | None, *, max_photos: int, min_dom: int):
    now = datetime.utcnow()
    photos = item.get("photos", 0)
    dom = item.get("days_on_market", 0)
    list_date = item.get("list_date")

    low_photos = photos <= max_photos
    high_dom = dom >= min_dom
    is_new = (list_date and (now - list_date) <= timedelta(days=3))

    price_drop_pct = 0.0
    if prev and prev.get("last_price"):
        prev_price = prev["last_price"]
        cur_price = item.get("price") or prev_price
        if prev_price and cur_price and cur_price < prev_price:
            price_drop_pct = (prev_price - cur_price) / prev_price * 100.0

    photos_up = 0
    if prev and prev.get("last_photos") is not None:
        photos_up = max(0, (item.get("photos") or 0) - (prev.get("last_photos") or 0))

    desc = (item.get("description") or "").lower()
    vacant = any(k in desc for k in VACANT_HINTS)

    score = (
        max(0, (max_photos - photos)) * 2 +
        (dom / 5) +
        (price_drop_pct * 0.6) +
        (5 if is_new and low_photos else 0) +
        (2 if vacant else 0)
    )
    hot = (
        (is_new and low_photos) or (high_dom and low_photos) or (price_drop_pct >= 3.0) or (vacant and low_photos)
    )
    return {
        "low_photos": low_photos,
        "high_dom": high_dom,
        "is_new": bool(is_new),
        "price_drop_pct": round(price_drop_pct, 2),
        "photos_up": photos_up,
        "vacant": vacant,
        "score": round(score, 2),
        "hot": hot,
    }
