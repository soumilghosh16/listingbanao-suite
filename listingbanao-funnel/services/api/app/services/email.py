import logging

import httpx

from app.config import settings

logger = logging.getLogger(__name__)


def send_fulfillment_email(*, to_email: str, license_key: str, plan_name: str, download_token: str) -> None:
    download_url = f"{settings.api_public_url}/download?token={download_token}"
    subject = f"[ListingBanao] Your {plan_name} license"
    body = f"""Thank you for purchasing ListingBanao {plan_name}.

License key (copy into the desktop app):
{license_key}

Download (link expires in 72 hours):
{download_url}

Install guide: {settings.app_base_url}/docs/install

— ListingBanao
"""

    if not settings.resend_api_key:
        logger.info("Fulfillment email (console only)\nTo: %s\nSubject: %s\n%s", to_email, subject, body)
        return

    httpx.post(
        "https://api.resend.com/emails",
        headers={"Authorization": f"Bearer {settings.resend_api_key}"},
        json={
            "from": settings.from_email,
            "to": [to_email],
            "subject": subject,
            "text": body,
        },
        timeout=30,
    ).raise_for_status()
