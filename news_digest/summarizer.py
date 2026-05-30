"""Use Claude to synthesize news feeds into a digest."""

import os
import anthropic
from feeds import Article

_client: anthropic.Anthropic | None = None


def _get_client() -> anthropic.Anthropic:
    global _client
    if _client is None:
        api_key = os.getenv("ANTHROPIC_API_KEY")
        if not api_key:
            raise ValueError("ANTHROPIC_API_KEY environment variable is not set")
        _client = anthropic.Anthropic(api_key=api_key)
    return _client


def _format_articles(articles: list[Article]) -> str:
    lines = []
    for i, art in enumerate(articles, 1):
        lines.append(f"{i}. {art.title}")
        if art.summary:
            lines.append(f"   {art.summary[:250]}")
    return "\n".join(lines)


def generate_news_synopsis(source_name: str, articles: list[Article]) -> str:
    """Return a 4-5 bullet synopsis for one news source."""
    if not articles:
        return f"No articles available from {source_name} today."

    prompt = (
        f"Here are today's top stories from {source_name}:\n\n"
        f"{_format_articles(articles)}\n\n"
        "Write a concise synopsis of 4-5 bullet points covering the most important stories. "
        "Each bullet should be 1-2 sentences. Be factual, informative, and specific. "
        "Start each bullet with '- '."
    )

    response = _get_client().messages.create(
        model="claude-sonnet-4-6",
        max_tokens=400,
        messages=[{"role": "user", "content": prompt}],
    )
    return response.content[0].text.strip()


def generate_ai_brief(ai_feeds: dict[str, list[Article]]) -> str:
    """Return a consolidated one-page AI news brief from all AI sources."""
    lines = []
    for source_name, articles in ai_feeds.items():
        for art in articles[:8]:
            snippet = art.summary[:150] if art.summary else ""
            lines.append(f"[{source_name}] {art.title}" + (f": {snippet}" if snippet else ""))

    if not lines:
        return "No AI news available today."

    combined = "\n".join(lines[:50])

    prompt = (
        "Here are today's AI news stories from multiple sources:\n\n"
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
        max_tokens=900,
        messages=[{"role": "user", "content": prompt}],
    )
    return response.content[0].text.strip()


def generate_digest(feeds: dict) -> str:
    """Orchestrate all Claude calls and return the final HTML email."""
    from email_template import build_email_html

    synopses: dict[str, str] = {}
    for source_name, articles in feeds["general"].items():
        print(f"  Summarising {source_name}...")
        synopses[source_name] = generate_news_synopsis(source_name, articles)

    print("  Generating AI brief...")
    ai_brief = generate_ai_brief(feeds["ai"])

    return build_email_html(synopses, ai_brief)
