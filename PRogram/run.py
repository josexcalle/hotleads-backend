import asyncio
import argparse
from app.service import refresh_and_export

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--city", default=None)
    parser.add_argument("--state", default=None)
    args = parser.parse_args()
    asyncio.run(refresh_and_export(city=args.city, state=args.state))
