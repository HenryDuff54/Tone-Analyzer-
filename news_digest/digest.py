"""Daily news digest — reads Gmail newsletters, summarises with Claude, emails the result.

Usage:
    python digest.py              # send email to RECIPIENT_EMAIL
    python digest.py --preview    # write digest_preview.html locally instead
    python digest.py --days 2     # look back 2 days instead of 1 (useful on Mondays)
"""

import argparse
import os

from dotenv import load_dotenv

load_dotenv(os.path.join(os.path.dirname(__file__), ".env"))
load_dotenv()


def main() -> None:
    parser = argparse.ArgumentParser(description="Send (or preview) the daily news digest")
    parser.add_argument("--preview", action="store_true",
                        help="Write HTML to digest_preview.html instead of sending email")
    parser.add_argument("--days", type=int, default=1,
                        help="How many days back to search for newsletters (default 1)")
    args = parser.parse_args()

    from gmail_reader import fetch_all_newsletters
    from summarizer import generate_digest

    print("Reading newsletters from Gmail...")
    newsletters = fetch_all_newsletters()

    print("Generating digest with Claude...")
    html = generate_digest(newsletters)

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
