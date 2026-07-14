"""
WhatsApp sending, via Twilio. Same log-mode fallback pattern as
capo-agents -- if creds aren't set, log what would've been sent instead
of crashing.
"""

import logging

from twilio.rest import Client as TwilioClient

from digest.config import get_settings, twilio_configured

logger = logging.getLogger("digest.send")

# WhatsApp caps a single message around 65k chars technically, but
# stays far more readable split well before that -- this is a soft
# safety cap in case a feed goes wild with entries.
MAX_MESSAGE_CHARS = 4000


def send_digest(message: str) -> dict:
    settings = get_settings()

    if not settings.recipient_whatsapp_number:
        logger.warning("send_digest called with no recipient number configured, skipping")
        return {"sent": False, "reason": "no_recipient_number"}

    if len(message) > MAX_MESSAGE_CHARS:
        message = message[: MAX_MESSAGE_CHARS - 20].rstrip() + "\n... (truncated)"

    if not twilio_configured():
        logger.info("[LOG-MODE] WhatsApp digest to %s:\n%s", settings.recipient_whatsapp_number, message)
        return {"sent": False, "reason": "log_mode", "to": settings.recipient_whatsapp_number, "body": message}

    client = TwilioClient(settings.twilio_account_sid, settings.twilio_auth_token)
    to_number = settings.recipient_whatsapp_number
    to_whatsapp = to_number if to_number.startswith("whatsapp:") else f"whatsapp:{to_number}"

    result = client.messages.create(
        from_=settings.twilio_whatsapp_from,
        to=to_whatsapp,
        body=message,
    )
    return {"sent": True, "sid": result.sid, "to": to_number}
