from typing import List, Dict
import requests
from tenacity import retry, stop_after_attempt, wait_exponential
from datetime import datetime

def _headers(api_key: str):
    return {"apikey": api_key}

@retry(stop=stop_after_attempt(5), wait=wait_exponential(min=1, max=10))
def _get(url, params, headers):
    r = requests.get(url, params=params, headers=headers, timeout=30)
    r.raise_for_status()
    return r.json()

def search(city: str, state: str, min_price: int, max_price: int, *, api_key: str) -> List[Dict]:
    BASE = "https://api.gateway.attomdata.com/propertyapi/v1.0.0/"
    url = BASE + "listings/sale"
    params = {
        "city": city,
        "state": state,
        "minPrice": min_price,
        "maxPrice": max_price,
        "pageSize": 100,
        "page": 1,
    }
    data = _get(url, params, _headers(api_key))
    out = []
    props = data.get("property") or []
    for it in props:
        photos = len(it.get("photos", [])) if isinstance(it.get("photos"), list) else (it.get("photoCount") or 0)
        dom = it.get("daysOnMarket") or 0
        dt_str = it.get("listDate") or it.get("dateUpdated")
        list_date = datetime.fromisoformat(dt_str.replace("Z", "+00:00")) if dt_str else None
        ptype = (it.get("property", {}).get("type") or "residential").lower()
        agents = it.get("agents") or [{}]
        agent0 = agents[0] if agents else {}
        out.append({
            "ext_id": str(it.get("listingId") or it.get("identifier") or it.get("propertyId")),
            "address": (it.get("address") or {}).get("oneLine", ""),
            "city": (it.get("address") or {}).get("city", city),
            "state": (it.get("address") or {}).get("state", state),
            "postal_code": (it.get("address") or {}).get("postal1", ""),
            "property_type": ptype,
            "price": int(it.get("listPrice") or it.get("price") or 0),
            "photos": int(photos or 0),
            "days_on_market": int(dom or 0),
            "list_date": list_date,
            "agent": agent0.get("name", ""),
            "brokerage": agent0.get("officeName", ""),
            "phone": agent0.get("phone", ""),
            "email": agent0.get("email", ""),
            "url": it.get("detailsUrl") or it.get("url") or "",
        })
    return out
