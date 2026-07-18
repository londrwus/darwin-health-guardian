"""G7.2: point the Twilio number's Voice webhook at the current PUBLIC_BASE_URL.

Run after the cloudflared tunnel is up and PUBLIC_BASE_URL is set (in DEMO_MODE the
app also calls this on boot). Idempotent.
"""
import sys

from twilio.rest import Client

from app.config import settings


def update() -> str | None:
    if not settings.public_base_url:
        print("PUBLIC_BASE_URL not set — skipping webhook update.")
        return None
    if not (settings.twilio_account_sid and settings.twilio_auth_token and settings.twilio_phone_number):
        print("Twilio credentials / number missing — skipping webhook update.")
        return None
    client = Client(settings.twilio_account_sid, settings.twilio_auth_token)
    voice_url = f"{settings.public_base_url}/twilio/voice"
    nums = client.incoming_phone_numbers.list(phone_number=settings.twilio_phone_number)
    if not nums:
        print(f"Number {settings.twilio_phone_number} not found on this account.")
        return None
    nums[0].update(voice_url=voice_url, voice_method="POST")
    print(f"Twilio voice webhook → {voice_url}")
    return voice_url


if __name__ == "__main__":
    sys.exit(0 if update() else 1)
