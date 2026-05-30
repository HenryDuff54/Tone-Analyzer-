"""Use Claude to synthesise Gmail newsletters into a digest."""

import os
import anthropic

from gmail_reader import Newsletter

_client: anthropic.Anthropic | None = None


def _get_client() -> anthropic.Anthropic:
    global _client
    if _client is None:
        api_key = os.getenv("ANTHROPIC_API_KEY")
        if not api_key:
            raise ValueError("ANTHROPIC_API_KEY environment variable is not set")
        _client = anthropic.Anthropic(api_key=api_key)
    return _client


def generate_news_synopsis(newsletter: Newsletter) -> str:
    """Return a 4-5 bullet synopsis for one newsletter."""
    if not newsletter.found or not newsletter.text:
        return f"No edition of {newsletter.name} received today."

    prompt = (
        f"Below is today's edition of '{newsletter.name}' (subject: {newsletter.subject!r}):\n\n"
        f"{newsletter.text[:6_000]}\n\n"
        "Write a concise synopsis of 4-5 bullet points covering the most important stories. "
        "Each bullet should be 1-2 sentences. Be factual, informative, and specific. "
        "Start each bullet with '- '."
    )

    response = _get_client().messages.create(
        model="claude-sonnet-4-6",
        max_tokens=450,
        messages=[{"role": "user", "content": prompt}],
    )
    return response.content[0].text.strip()


def generate_ai_brief(ai_newsletters: dict[str, Newsletter]) -> str:
    """Return a consolidated one-page AI news brief from all AI newsletters."""
    sections = []
    for name, nl in ai_newsletters.items():
        if nl.found and nl.text:
            sections.append(f"=== {name} — {nl.subject} ===\n{nl.text[:2_000]}")

    if not sections:
        return "No AI newsletters received today."

    combined = "\n\n".join(sections[:7])

    prompt = (
        "Here are today's AI newsletters delivered to my inbox:\n\n"
        f"{combined}\n\n"
        "Create a consolidated one-page AI news brief with these exact sections:\n\n"
        "**TOP STORY**\n"
        "The single most important AI development today (2-3 sentences).\n\n"
        "**KEY DEVELOPMENTS**\n"
        "4-5 bullet points of significant AI news.\n\n"
        "**RESEARCH & MODELS**\n"
        "2-3 bullets on notable papers, model releases, or technical breakthroughs.\n\n"
        "**INDUSTRY & BUSINESS**\n"
        "2-3 bullets on AI company news, funding, or partnerships.\n\n"
        "**WHAT TO WATCH**\n"
        "One trend or story worth following closely (1-2 sentences).\n\n"
        "Be concise, factual, and informative. Use '- ' for all bullet points."
    )

    response = _get_client().messages.create(
        model="claude-sonnet-4-6",
        max_tokens=1_000,
        messages=[{"role": "user", "content": prompt}],
    )
    return response.content[0].text.strip()


def generate_digest(newsletters: dict) -> str:
    """Orchestrate all Claude calls and return the final HTML email."""
    from email_template import build_email_html

    synopses: dict[str, str] = {}
    for name, nl in newsletters["general"].items():
        print(f"  Summarising {name}...")
        synopses[name] = generate_news_synopsis(nl)

    print("  Generating AI brief...")
    ai_brief = generate_ai_brief(newsletters["ai"])

    return build_email_html(synopses, ai_brief)
