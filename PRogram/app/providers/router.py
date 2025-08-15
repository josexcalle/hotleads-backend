from app.config import settings
from . import attom_client

def search(city, state, min_price, max_price):
    if settings.PROVIDER == "ATTOM":
        if not settings.ATTOM_API_KEY:
            raise RuntimeError("Missing ATTOM_API_KEY")
        return attom_client.search(city, state, min_price, max_price, api_key=settings.ATTOM_API_KEY)
    raise RuntimeError(f"Unsupported PROVIDER: {settings.PROVIDER}")
