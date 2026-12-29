import logging

import resend
from django.conf import settings
from django.core.mail import EmailMessage

logger = logging.getLogger(__name__)


def send_email(to, subject, html):
    if settings.SMTP_HOST:
        message = EmailMessage(subject=subject, body=html, to=[to])
        message.content_subtype = "html"
        try:
            message.send()
        except Exception as exc:
            logger.error("SMTP delivery failed for %s: %s", subject, type(exc).__name__)
        return

    if not settings.RESEND_API_KEY:
        logger.warning("Skipped email to %s: RESEND_API_KEY is not set", to)
        return
    resend.api_key = settings.RESEND_API_KEY
    try:
        resend.Emails.send(
            {
                "from": settings.DEFAULT_FROM_EMAIL,
                "to": [to],
                "subject": subject,
                "html": html,
            }
        )
        logger.info(f"Sent email to {to}: {subject}")
    except Exception as e:
        logger.error(f"Failed to send email to {to}: {e}")
