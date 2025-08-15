from dotenv import load_dotenv
import os

load_dotenv()

class Settings:
    DEFAULT_CITY = os.getenv("DEFAULT_CITY", "Miami")
    DEFAULT_STATE = os.getenv("DEFAULT_STATE", "FL")
    MIN_DAYS_ON_MARKET = int(os.getenv("MIN_DAYS_ON_MARKET", 30))
    MAX_PHOTOS = int(os.getenv("MAX_PHOTOS", 8))
    MIN_PRICE = int(os.getenv("MIN_PRICE", 200000))
    MAX_PRICE = int(os.getenv("MAX_PRICE", 5000000))
    ALLOWED_TYPES = [s.strip() for s in os.getenv("ALLOWED_TYPES", "residential,condo,townhouse,single_family").split(",") if s.strip()]

    PROVIDER = os.getenv("PROVIDER", "ATTOM").upper()
    ATTOM_API_KEY = os.getenv("ATTOM_API_KEY")

    # Alerts
    ALERT_DELAY_BASIC_HOURS = int(os.getenv("ALERT_DELAY_BASIC_HOURS", 6))
    ALERT_DELAY_PRO_HOURS = int(os.getenv("ALERT_DELAY_PRO_HOURS", 0))
    ALERT_DELAY_AGENCY_HOURS = int(os.getenv("ALERT_DELAY_AGENCY_HOURS", 0))

    EMAIL_FROM = os.getenv("EMAIL_FROM")
    SMTP_HOST = os.getenv("SMTP_HOST")
    SMTP_PORT = int(os.getenv("SMTP_PORT", 587))
    SMTP_USERNAME = os.getenv("SMTP_USERNAME")
    SMTP_PASSWORD = os.getenv("SMTP_PASSWORD")
    WEBHOOK_URL = os.getenv("WEBHOOK_URL")

settings = Settings()
