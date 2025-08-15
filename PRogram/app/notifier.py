import aiosmtplib
from email.message import EmailMessage
import httpx
from .config import settings

def render_email_html(listing: dict):
    sigs = []
    if listing.get("is_new"): sigs.append("NEW")
    if listing.get("low_photos"): sigs.append("LOW PHOTOS")
    if listing.get("high_dom"): sigs.append(f"DOM {listing.get('days_on_market')}")
    if (listing.get("price_drop_pct") or 0) >= 3: sigs.append(f"DROP {listing.get('price_drop_pct')}%")
    if listing.get("vacant"): sigs.append("VACANT")
    sigs = " | ".join(sigs)
    return f"""<h3>Hot Lead: {listing.get('address','')}</h3>
<p><strong>Price:</strong> ${listing.get('price',0):,} • <strong>Photos:</strong> {listing.get('photos',0)} • <strong>Days:</strong> {listing.get('days_on_market',0)}</p>
<p><strong>Agent:</strong> {listing.get('agent','')} • <strong>Brokerage:</strong> {listing.get('brokerage','')}</p>
<p><a href="{listing.get('url','#')}" target="_blank">Open Listing</a></p>
<p><em>Signals:</em> {sigs}</p>
"""

async def send_email(to_email: str, subject: str, html: str):
    if not settings.SMTP_HOST or not settings.EMAIL_FROM:
        return  # email disabled
    msg = EmailMessage()
    msg["From"] = settings.EMAIL_FROM
    msg["To"] = to_email
    msg["Subject"] = subject
    msg.set_content("HTML not supported")
    msg.add_alternative(html, subtype="html")
    await aiosmtplib.send(
        msg,
        hostname=settings.SMTP_HOST,
        port=settings.SMTP_PORT,
        username=settings.SMTP_USERNAME,
        password=settings.SMTP_PASSWORD,
        start_tls=True,
    )

async def send_webhook(url: str, payload: dict):
    if not url: return
    async with httpx.AsyncClient(timeout=15) as client:
        await client.post(url, json=payload)
