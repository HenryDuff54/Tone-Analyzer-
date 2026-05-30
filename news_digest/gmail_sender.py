"""Send the digest email via the shared Gmail OAuth client."""

import base64
from datetime import datetime
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

import gmail_client


def send_digest_email(recipient: str, html_content: str) -> None:
    service = gmail_client.get_service()
    today = datetime.now().strftime("%B %d, %Y")

    msg = MIMEMultipart("alternative")
    msg["Subject"] = f"Daily News Digest — {today}"
    msg["To"] = recipient
    msg.attach(MIMEText(html_content, "html"))

    raw = base64.urlsafe_b64encode(msg.as_bytes()).decode()
    service.users().messages().send(userId="me", body={"raw": raw}).execute()
    print(f"  Email delivered to {recipient}")
