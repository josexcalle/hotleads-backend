from typing import List, Dict, Optional
import os
from datetime import datetime
import pandas as pd

DEFAULT_COLS = [
    "ext_id","address","city","state","postal_code","property_type","price",
    "photos","days_on_market","list_date","agent","brokerage","phone","email","url",
    "low_photos","high_dom","is_new","price_drop_pct","photos_up","vacant","score","hot",
    "first_seen","last_seen","last_price","last_photos"
]

def _ensure_dir():
    os.makedirs("data", exist_ok=True)

def export_rows(rows: List[Dict], *, fmt: str = "csv", filename_prefix: str = "leads", cols: Optional[List[str]] = None) -> str:
    fmt = (fmt or "csv").lower()
    _ensure_dir()
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    path = f"data/{filename_prefix}_{ts}.{fmt}"
    df = pd.DataFrame(rows or [])
    if cols:
        df = df[[c for c in cols if c in df.columns]]
    else:
        present = [c for c in DEFAULT_COLS if c in df.columns]
        others = [c for c in df.columns if c not in present]
        if present or others:
            df = df[present + others]
    if fmt == "xlsx":
        df.to_excel(path, index=False)
    else:
        df.to_csv(path, index=False)
    return path
