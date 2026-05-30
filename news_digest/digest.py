"""Daily news digest — fetch, summarise, and email a one-page brief.

Usage:
    python digest.py              # send email
    python digest.py --preview    # write digest.html locally instead of emailing
"""

import argparse
import os
import sys

from dotenv import load_dotenv

# Load .env from the project root or the script's directory
load_dotenv(os.path.join(os.path.dirname(__file__), ".env"))
load_dotenv()  # also try cwd


def main() -> None:
    parser = argparse.ArgumentParser(description="Send (or preview) the daily news digest")
    parser.add_argument(
        "--preview",
        action="store_true",
        help="Write HTML to digest_preview.html instead of sending email",
    )
    args = parser.parse_args()

    from feeds import fetch_all_feeds
    from summarizer import generate_digest

    print("Fetching news feeds...")
    feeds = fetch_all_feeds()

    print("Generating digest with Claude...")
    html = generate_digest(feeds)

    if args.preview:
        out = os.path.join(os.path.dirname(__file__), "digest_preview.html")
        with open(out, "w", encoding="utf-8") as fh:
            fh.write(html)
        print(f"Preview saved to: {out}")
        return

    from gmail_sender import send_digest_email

    recipient = os.getenv("RECIPIENT_EMAIL", "robinsonduff2@gmail.com")
    print(f"Sending email to {recipient}...")
    send_digest_email(recipient, html)
    print("Done.")


if __name__ == "__main__":
    main()
