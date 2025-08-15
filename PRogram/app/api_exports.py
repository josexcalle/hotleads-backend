from fastapi import APIRouter, Query
from fastapi.responses import FileResponse, PlainTextResponse
from datetime import datetime
from app.store import Store
from app.service import get_leads
from .export_all import export_rows

router = APIRouter(prefix="/api")

@router.get("/leads/export")
async def export_leads(
    city: str = Query(...),
    state: str = Query(...),
    hot_only: bool = Query(False, description="False = export ALL leads"),
    min_dom: int = Query(0),
    max_photos: int = Query(999),
    min_price: int = Query(0),
    max_price: int = Query(100000000),
    allowed_types: str = Query("residential,condo,townhouse,single_family"),
    format: str = Query("csv", regex="^(csv|xlsx)$"),
):
    types = [t.strip() for t in allowed_types.split(",") if t.strip()]
    rows = await get_leads(
        city=city, state=state, hot_only=hot_only, limit=100000,
        min_dom=min_dom, max_photos=max_photos, min_price=min_price, max_price=max_price, allowed_types=types
    )
    path = export_rows(rows, fmt=format, filename_prefix=f"leads_{city}_{state}")
    media_type = "text/csv" if format == "csv" else "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    return FileResponse(path, media_type=media_type, filename=path.split("/")[-1])

@router.get("/db/export_listings")
async def export_db(
    city: str | None = None,
    state: str | None = None,
    since: str | None = Query(None, description="ISO date, e.g. 2025-08-01"),
    format: str = Query("csv", regex="^(csv|xlsx)$")
):
    s = Store()
    since_dt = datetime.fromisoformat(since) if since else None
    recs = s.all_listings(city=city, state=state, since=since_dt)
    rows = [s.to_dict(r) for r in recs]
    path = export_rows(rows, fmt=format, filename_prefix=f"db_{city or 'ALL'}_{state or 'ALL'}")
    media_type = "text/csv" if format == "csv" else "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    return FileResponse(path, media_type=media_type, filename=path.split("/")[-1])

@router.get("/leads/export.csv", response_class=PlainTextResponse)
async def export_csv_quick(city: str, state: str, hot_only: bool = False):
    rows = await get_leads(city=city, state=state, hot_only=hot_only, limit=100000, min_dom=0, max_photos=999, min_price=0, max_price=100000000, allowed_types=["residential","condo","townhouse","single_family"])
    if not rows:
        return "address,city,state,price,photos,days_on_market,agent,brokerage,phone,email,url,score\n"
    cols = list({k for r in rows for k in r.keys()})
    out = ",".join(cols)+"\n"
    for r in rows:
        vals = [str(r.get(c,"")) for c in cols]
        safe = [v.replace('"','""') for v in vals]
        out += ",".join([f'"{v}"' for v in safe]) + "\n"
    return out
