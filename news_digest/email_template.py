"""Build the HTML email for the daily digest."""

import re
from datetime import datetime


SOURCE_COLORS = {
    "BBC News": "#BB1919",
    "The Guardian": "#052962",
    "Reuters": "#FF8000",
    "Hacker News": "#FF6600",
    "USA Today": "#009BDE",
    "New York Times": "#000000",
    "Tangle": "#6B46C1",
}


def _md_to_html(text: str) -> str:
    """Convert simple markdown (bold, bullets, headers) to HTML."""
    lines = text.strip().split("\n")
    html_parts = []
    in_list = False

    for raw in lines:
        line = raw.strip()
        if not line:
            if in_list:
                html_parts.append("</ul>")
                in_list = False
            html_parts.append("<br>")
            continue

        # Section headers like **HEADING** or ## Heading
        if re.match(r"^#{1,4}\s+(.+)", line):
            if in_list:
                html_parts.append("</ul>")
                in_list = False
            title = re.sub(r"^#{1,4}\s+", "", line)
            title = re.sub(r"\*\*(.+?)\*\*", r"\1", title)
            html_parts.append(f'<h4 class="brief-heading">{title}</h4>')
            continue

        # Standalone bold line acting as heading: **HEADING**
        if re.match(r"^\*\*[^*]+\*\*$", line):
            if in_list:
                html_parts.append("</ul>")
                in_list = False
            title = line[2:-2]
            html_parts.append(f'<h4 class="brief-heading">{title}</h4>')
            continue

        # Bullet points
        if re.match(r"^[-*•]\s+", line):
            if not in_list:
                html_parts.append("<ul>")
                in_list = True
            content = re.sub(r"^[-*•]\s+", "", line)
            content = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", content)
            html_parts.append(f"<li>{content}</li>")
            continue

        # Numbered list
        if re.match(r"^\d+\.\s+", line):
            if not in_list:
                html_parts.append("<ul>")
                in_list = True
            content = re.sub(r"^\d+\.\s+", "", line)
            content = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", content)
            html_parts.append(f"<li>{content}</li>")
            continue

        if in_list:
            html_parts.append("</ul>")
            in_list = False

        line = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", line)
        html_parts.append(f"<p>{line}</p>")

    if in_list:
        html_parts.append("</ul>")

    return "\n".join(html_parts)


def _source_block(source: str, synopsis: str) -> str:
    color = SOURCE_COLORS.get(source, "#555")
    return f"""
    <div class="source-block">
      <div class="source-label" style="border-left:4px solid {color}; padding-left:10px;">
        <span class="source-name">{source}</span>
      </div>
      <div class="synopsis-body">
        {_md_to_html(synopsis)}
      </div>
    </div>"""


def build_email_html(synopses: dict[str, str], ai_brief: str) -> str:
    today = datetime.now().strftime("%A, %B %d, %Y")

    sources_html = "\n".join(
        _source_block(src, text) for src, text in synopses.items()
    )
    ai_html = _md_to_html(ai_brief)

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Daily News Digest</title>
<style>
  body {{
    margin: 0; padding: 20px;
    background: #f0f2f5;
    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Arial, sans-serif;
    color: #1a1a1a;
  }}
  .wrapper {{ max-width: 660px; margin: 0 auto; }}
  .card {{
    background: #fff;
    border-radius: 10px;
    overflow: hidden;
    box-shadow: 0 2px 12px rgba(0,0,0,0.08);
    margin-bottom: 20px;
  }}
  .header {{
    background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%);
    color: #fff;
    padding: 28px 32px;
  }}
  .header h1 {{ margin: 0; font-size: 24px; font-weight: 800; letter-spacing: -0.5px; }}
  .header .date {{ margin: 6px 0 0; opacity: 0.65; font-size: 13px; }}
  .section {{ padding: 24px 32px; border-bottom: 1px solid #f0f0f0; }}
  .section:last-child {{ border-bottom: none; }}
  .section-label {{
    font-size: 11px; font-weight: 700; text-transform: uppercase;
    letter-spacing: 1.2px; color: #888; margin: 0 0 18px;
  }}
  .source-block {{ margin-bottom: 22px; }}
  .source-block:last-child {{ margin-bottom: 0; }}
  .source-name {{
    font-size: 14px; font-weight: 700; color: #1a1a1a;
    display: block; margin-bottom: 8px;
  }}
  .synopsis-body {{
    font-size: 14px; line-height: 1.75; color: #333;
  }}
  .synopsis-body p {{ margin: 0 0 8px; }}
  .synopsis-body ul {{ margin: 6px 0; padding-left: 18px; }}
  .synopsis-body li {{ margin-bottom: 6px; }}
  .ai-card {{
    background: #f4f7ff;
    border: 1px solid #d8e4ff;
    border-radius: 8px;
    padding: 20px 24px;
  }}
  .ai-card h4.brief-heading {{
    font-size: 12px; font-weight: 700; text-transform: uppercase;
    letter-spacing: 1px; color: #4a6cf7; margin: 18px 0 8px;
  }}
  .ai-card h4.brief-heading:first-child {{ margin-top: 0; }}
  .ai-card p {{ font-size: 14px; line-height: 1.75; color: #333; margin: 0 0 8px; }}
  .ai-card ul {{ margin: 6px 0; padding-left: 18px; }}
  .ai-card li {{ font-size: 14px; line-height: 1.7; color: #333; margin-bottom: 6px; }}
  .footer {{
    text-align: center; padding: 16px; font-size: 12px; color: #aaa;
  }}
</style>
</head>
<body>
<div class="wrapper">
  <div class="card">
    <div class="header">
      <h1>Daily News Digest</h1>
      <div class="date">{today}</div>
    </div>

    <div class="section">
      <div class="section-label">Today's News Synopsis</div>
      {sources_html}
    </div>

    <div class="section">
      <div class="section-label">AI News Brief</div>
      <div class="ai-card">
        {ai_html}
      </div>
    </div>
  </div>

  <div class="footer">Daily Digest &middot; Powered by Claude &middot; {today}</div>
</div>
</body>
</html>"""
