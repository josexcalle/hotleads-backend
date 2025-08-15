from sqlalchemy.orm import sessionmaker
from sqlalchemy import create_engine, select
from datetime import datetime
from .models import Base, Listing, User, LeadNotification
import os

os.makedirs("data", exist_ok=True)
engine = create_engine("sqlite:///data/leads.db", echo=False, future=True)
SessionLocal = sessionmaker(bind=engine)
Base.metadata.create_all(engine)

class Store:
    def __init__(self):
        self.db = SessionLocal()

    # listings
    def upsert_listing(self, item: dict):
        existing = self.db.execute(select(Listing).where(Listing.ext_id == item["ext_id"]).limit(1)).scalar_one_or_none()
        now = datetime.utcnow()
        if existing:
            existing.last_price = existing.price
            existing.last_photos = existing.photos
            for k, v in item.items():
                if hasattr(existing, k) and v is not None:
                    setattr(existing, k, v)
            existing.last_seen = now
            self.db.add(existing)
            self.db.commit()
            return existing
        rec = Listing(
            **item,
            first_seen=now,
            last_seen=now,
            last_price=item.get("price") or 0,
            last_photos=item.get("photos") or 0,
        )
        self.db.add(rec)
        self.db.commit()
        return rec

    # users
    def upsert_user(self, email: str, tier: str, city: str, state: str, phone: str = "", webhook_url: str = "", delay_minutes: int = 0):
        u = self.db.execute(select(User).where(User.email == email).limit(1)).scalar_one_or_none()
        if u:
            u.tier, u.city, u.state, u.phone, u.webhook_url, u.delay_minutes = tier, city, state, phone, webhook_url, delay_minutes
            self.db.add(u); self.db.commit(); return u
        u = User(email=email, tier=tier, city=city, state=state, phone=phone, webhook_url=webhook_url, delay_minutes=delay_minutes)
        self.db.add(u); self.db.commit(); return u

    def users_for_market(self, city: str, state: str):
        q = self.db.execute(select(User).where((User.city == city) & (User.state == state)))
        market_users = q.scalars().all()
        q2 = self.db.execute(select(User).where(User.tier == "AGENCY"))
        return market_users + [u for u in q2.scalars().all() if u not in market_users]

    # notifications
    def enqueue_notification(self, user_id: int, listing_id: int, due_at: datetime, channel: str):
        n = LeadNotification(user_id=user_id, listing_id=listing_id, due_at=due_at, sent_at=None, channel=channel)
        self.db.add(n); self.db.commit(); return n

    def due_notifications(self, now: datetime):
        q = self.db.execute(select(LeadNotification).where((LeadNotification.due_at <= now) & (LeadNotification.sent_at == None)))
        return q.scalars().all()

    def mark_sent(self, notif_id: int):
        n = self.db.execute(select(LeadNotification).where(LeadNotification.id == notif_id)).scalar_one()
        n.sent_at = datetime.utcnow(); self.db.add(n); self.db.commit()

    # exports helpers
    def all_listings(self, *, city: str | None = None, state: str | None = None, since: datetime | None = None):
        from sqlalchemy import and_
        q = select(Listing)
        if city:
            q = q.where(Listing.city == city)
        if state:
            q = q.where(Listing.state == state)
        if since:
            q = q.where(Listing.last_seen >= since)
        q = q.order_by(Listing.last_seen.desc())
        return self.db.execute(q).scalars().all()

    def to_dict(self, rec: Listing) -> dict:
        return {
            "ext_id": rec.ext_id,
            "address": rec.address,
            "city": rec.city,
            "state": rec.state,
            "postal_code": rec.postal_code,
            "property_type": rec.property_type,
            "price": rec.price,
            "photos": rec.photos,
            "days_on_market": rec.days_on_market,
            "list_date": rec.list_date.isoformat() if rec.list_date else "",
            "agent": rec.agent,
            "brokerage": rec.brokerage,
            "phone": rec.phone,
            "email": rec.email,
            "url": rec.url,
            "first_seen": rec.first_seen.isoformat() if rec.first_seen else "",
            "last_seen": rec.last_seen.isoformat() if rec.last_seen else "",
            "last_price": rec.last_price,
            "last_photos": rec.last_photos,
        }
