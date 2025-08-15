from .store import Store
from .signals import compute
from .config import settings
from .providers import router
from .export_all import export_rows
from .notifier import send_email, send_webhook, render_email_html
from datetime import datetime, timedelta

TIER_DELAY_HOURS = {
    "BASIC": settings.ALERT_DELAY_BASIC_HOURS,
    "PRO": settings.ALERT_DELAY_PRO_HOURS,
    "AGENCY": settings.ALERT_DELAY_AGENCY_HOURS,
}

async def _fetch(city, state, min_price, max_price, allowed_types):
    data = router.search(city, state, min_price, max_price)
    allowed = set(t.lower() for t in allowed_types)
    return [d for d in data if (d.get("property_type") or "residential").lower() in allowed]

async def refresh_and_get(*, city, state, min_dom, max_photos, min_price, max_price, allowed_types):
    store = Store()
    raw = await _fetch(city, state, min_price, max_price, allowed_types)
    rows = []
    for item in raw:
        rec = store.upsert_listing({**item, "city": city, "state": state})
        prev = {"last_price": rec.last_price, "last_photos": rec.last_photos}
        sig = compute(item, prev, max_photos=max_photos, min_dom=min_dom)
        full = {**item, **sig, "db_id": rec.id}
        rows.append(full)
    rows.sort(key=lambda x: (-int(x["hot"]), -x["score"]))

    # enqueue notifications for hot rows
    users = store.users_for_market(city, state)
    now = datetime.utcnow()
    for lead in rows:
        if not lead.get("hot"):
            continue
        for u in users:
            # tier delay or per-user override
            base_delay = TIER_DELAY_HOURS.get(u.tier.upper(), settings.ALERT_DELAY_BASIC_HOURS)
            if getattr(u, "delay_minutes", 0):
                due = now + timedelta(minutes=int(u.delay_minutes))
            else:
                due = now + timedelta(hours=base_delay)
            # email + webhook
            store.enqueue_notification(u.id, lead["db_id"], due, channel="email")
            webhook = u.webhook_url or settings.WEBHOOK_URL
            if webhook:
                store.enqueue_notification(u.id, lead["db_id"], due, channel="webhook")
    return rows

async def get_leads(*, city, state, hot_only, limit, min_dom, max_photos, min_price, max_price, allowed_types):
    rows = await refresh_and_get(city=city, state=state, min_dom=min_dom, max_photos=max_photos, min_price=min_price, max_price=max_price, allowed_types=allowed_types)
    if hot_only:
        rows = [r for r in rows if r.get("hot")]
    return rows[:limit]

async def refresh_and_export(*, city=None, state=None):
    city = city or settings.DEFAULT_CITY
    state = state or settings.DEFAULT_STATE
    rows = await refresh_and_get(city=city, state=state, min_dom=settings.MIN_DAYS_ON_MARKET, max_photos=settings.MAX_PHOTOS, min_price=settings.MIN_PRICE, max_price=settings.MAX_PRICE, allowed_types=settings.ALLOWED_TYPES)
    hot = [r for r in rows if r.get("hot")]
    path = export_rows(hot, fmt="csv", filename_prefix=f"hot_leads_{city}_{state}")
    print(f"Exported {len(hot)} hot leads -> {path}")
    return path

async def dispatch_due_alerts():
    store = Store()
    now = datetime.utcnow()
    due = store.due_notifications(now)
    from .models import Listing, User
    for n in due:
        listing = store.db.get(Listing, n.listing_id)
        user = store.db.get(User, n.user_id)
        if not listing or not user:
            store.mark_sent(n.id); continue
        payload = {
            "address": listing.address,
            "price": listing.price,
            "photos": listing.photos,
            "days_on_market": listing.days_on_market,
            "agent": listing.agent,
            "brokerage": listing.brokerage,
            "phone": listing.phone,
            "email": listing.email,
            "url": listing.url,
        }
        if n.channel == "email":
            html = render_email_html(payload)
            await send_email(user.email, f"Hot Lead: {listing.address}", html)
        elif n.channel == "webhook":
            await send_webhook(user.webhook_url, payload)
        store.mark_sent(n.id)
