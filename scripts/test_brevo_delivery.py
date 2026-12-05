"""One-time operational test for Brevo transactional delivery.

Run manually with the production/local environment configured. This script
does not create or modify learner accounts and never prints secrets.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from services import email_service


def main() -> int:
    recipient = os.getenv("BREVO_TEST_RECIPIENT", "").strip()
    if not recipient:
        print("BREVO_TEST_RECIPIENT is not configured. Aborting.")
        return 2

    if not email_service.email_configured():
        print("Email delivery is not configured. Check BREVO_API_KEY, MAIL_FROM, and EMAIL_PROVIDER.")
        return 2

    if email_service.email_provider() != "brevo":
        print(f"Configured provider is {email_service.email_provider()}, not Brevo. Aborting.")
        return 2

    subject = "MODO UP Brevo delivery test"
    text = (
        "This is a one-time Modo Up Brevo delivery test. "
        "No account was created or modified."
    )
    html = "<p>This is a one-time Modo Up Brevo delivery test. No account was created or modified.</p>"

    result = email_service.send_email(
        to=recipient,
        subject=subject,
        text=text,
        html=html,
        event_type="brevo_delivery_test",
        recipient_ref="brevo-test",
    )

    if result.ok:
        print(f"Brevo accepted the request. Message ID: {result.message_id or 'not returned'}")
        print("API acceptance is not proof of delivery. Check Brevo logs/webhooks for the final event.")
        return 0

    print(f"Brevo rejected or failed the request. Error: {result.error}")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
