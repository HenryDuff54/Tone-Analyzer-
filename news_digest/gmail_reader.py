"""Read daily newsletters from Gmail inbox and extract clean text."""

import base64
import re
from datetime import datetime, timedelta, timezone
from dataclasses import dataclass

from bs4 import BeautifulSoup

import gmail_client


@dataclass
class Newsletter:
    name: str
    sender: str
    subject: str
    date: str
    text: str       # cleaned plain text, max 8 000 chars
    found: bool     # False when no email arrived today


# ---------------------------------------------------------------------------
# Newsletter registry
# ---------------------------------------------------------------------------

# Key = display name, value = sender search term (passed to Gmail "from:" filter)
GENERAL_NEWS_SENDERS: dict[str, str] = {
    "NYT Morning Briefing":   "nytdirect",        # nytdirect_at_nytimes_com_...
    "NYT Breaking News":      "breakingnews",      # breakingnews_at_nytimes_com_...
    "Morning CORE (PVI)":     "nlampone@pinevalleyinvestments.com",
}

AI_NEWS_SENDERS: dict[str, str] = {
    "The AI Report":          "theaireport@mail.beehiiv.com",
    "AI with Kyle":           "aiwithkyle@mail.beehiiv.com",
    "AI for Work":            "aiforwork@mail.beehiiv.com",
    "Uncover AI":             "uncoverai@mail.beehiiv.com",
    "Technology Newsletter":  "technology-newsletter@mail.beehiiv.com",
    "AI Command Brief":       "ai-command-brief@mail.beehiiv.com",
    "The AI Break":           "theaibreak@substack.com",
}


# ---------------------------------------------------------------------------
# HTML → plain text
# ---------------------------------------------------------------------------

_WHITESPACE_RE = re.compile(r"\s{3,}")


def _html_to_text(html: str) -> str:
    soup = BeautifulSoup(html, "lxml")
    for tag in soup(["style", "script", "head", "meta", "link", "img"]):
        tag.decompose()
    raw = soup.get_text(separator="\n")
    lines = [ln.strip() for ln in raw.splitlines()]
    # Drop blank or very short lines (spacers / table artefacts)
    lines = [ln for ln in lines if len(ln) > 3]
    # Drop pure-URL lines (tracking pixels, unsubscribe links)
    lines = [ln for ln in lines if not re.match(r"^https?://\S+$", ln)]
    return "\n".join(lines)[:8_000]


# ---------------------------------------------------------------------------
# Gmail payload parser
# ---------------------------------------------------------------------------

def _decode_part(data: str) -> str:
    # Gmail base64url may be missing padding
    padded = data + "=" * (-len(data) % 4)
    return base64.urlsafe_b64decode(padded).decode("utf-8", errors="replace")


def _extract_text(payload: dict) -> str:
    mime = payload.get("mimeType", "")
    parts = payload.get("parts", [])

    if mime == "text/plain":
        data = payload.get("body", {}).get("data", "")
        return _decode_part(data) if data else ""

    if mime == "text/html":
        data = payload.get("body", {}).get("data", "")
        return _html_to_text(_decode_part(data)) if data else ""

    # multipart/* — prefer plain, fall back to html
    plain_text = html_text = ""
    for part in parts:
        result = _extract_text(part)
        if part.get("mimeType") == "text/plain" and result:
            plain_text = result
        elif part.get("mimeType") == "text/html" and result:
            html_text = result
        elif not plain_text and not html_text and result:
            plain_text = result

    return plain_text or html_text


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def _fetch_newsletter(name: str, sender: str, days_back: int = 1) -> Newsletter:
    service = gmail_client.get_service()
    since = (datetime.now(timezone.utc) - timedelta(days=days_back)).strftime("%Y/%m/%d")
    query = f"from:{sender} after:{since}"

    result = service.users().messages().list(
        userId="me", q=query, maxResults=3
    ).execute()
    messages = result.get("messages", [])

    if not messages:
        return Newsletter(name=name, sender=sender, subject="", date="", text="", found=False)

    # Most recent message
    msg = service.users().messages().get(
        userId="me", id=messages[0]["id"], format="full"
    ).execute()

    # Extract subject + date from headers
    headers = {h["name"]: h["value"] for h in msg.get("payload", {}).get("headers", [])}
    subject = headers.get("Subject", "(no subject)")
    date = headers.get("Date", "")

    text = _extract_text(msg.get("payload", {}))
    return Newsletter(name=name, sender=sender, subject=subject, date=date,
                      text=text, found=bool(text))


def fetch_all_newsletters() -> dict[str, dict[str, Newsletter]]:
    general: dict[str, Newsletter] = {}
    ai: dict[str, Newsletter] = {}

    print("  Reading general-news newsletters from Gmail...")
    for name, sender in GENERAL_NEWS_SENDERS.items():
        nl = _fetch_newsletter(name, sender)
        general[name] = nl
        status = f"{len(nl.text)} chars" if nl.found else "not found today"
        print(f"    {name}: {status}")

    print("  Reading AI newsletters from Gmail...")
    for name, sender in AI_NEWS_SENDERS.items():
        nl = _fetch_newsletter(name, sender)
        ai[name] = nl
        status = f"{len(nl.text)} chars" if nl.found else "not found today"
        print(f"    {name}: {status}")

    return {"general": general, "ai": ai}
