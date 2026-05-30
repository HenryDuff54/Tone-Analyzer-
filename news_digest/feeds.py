"""Fetch and parse RSS feeds from news sources."""

import re
import feedparser
from dataclasses import dataclass


@dataclass
class Article:
    title: str
    url: str
    summary: str
    published: str
    source: str


GENERAL_NEWS_FEEDS = {
    "BBC News": "http://feeds.bbci.co.uk/news/rss.xml",
    "The Guardian": "https://www.theguardian.com/world/rss",
    "Reuters": "https://feeds.reuters.com/reuters/topNews",
    "Hacker News": "https://hnrss.org/frontpage",
    "USA Today": "http://rssfeeds.usatoday.com/usatoday-NewsTopStories",
    "New York Times": "https://rss.nytimes.com/services/xml/rss/nyt/HomePage.xml",
    "Tangle": "https://www.readtangle.com/feed/",
}

AI_NEWS_FEEDS = {
    "Import AI": "https://importai.substack.com/feed",
    "The Rundown AI": "https://www.therundown.ai/rss",
    "AI News": "https://www.artificialintelligence-news.com/feed/",
    "Hacker News AI": "https://hnrss.org/newest?q=artificial+intelligence+OR+machine+learning+OR+LLM",
}

_TAG_RE = re.compile(r"<[^>]+>")


def _strip_html(text: str) -> str:
    return _TAG_RE.sub("", text).strip()


def fetch_feed(name: str, url: str, max_items: int = 10) -> list[Article]:
    try:
        feed = feedparser.parse(url)
        if feed.bozo and not feed.entries:
            print(f"  Warning: could not parse feed for {name}")
            return []
        articles = []
        for entry in feed.entries[:max_items]:
            raw_summary = getattr(entry, "summary", "") or ""
            summary = _strip_html(raw_summary)[:400]
            articles.append(Article(
                title=_strip_html(entry.get("title", "Untitled")),
                url=entry.get("link", ""),
                summary=summary,
                published=entry.get("published", ""),
                source=name,
            ))
        return articles
    except Exception as exc:
        print(f"  Error fetching {name}: {exc}")
        return []


def fetch_all_feeds() -> dict[str, dict[str, list[Article]]]:
    general, ai = {}, {}

    print("  Fetching general news feeds...")
    for name, url in GENERAL_NEWS_FEEDS.items():
        articles = fetch_feed(name, url)
        general[name] = articles
        print(f"    {name}: {len(articles)} articles")

    print("  Fetching AI news feeds...")
    for name, url in AI_NEWS_FEEDS.items():
        articles = fetch_feed(name, url)
        ai[name] = articles
        print(f"    {name}: {len(articles)} articles")

    return {"general": general, "ai": ai}
