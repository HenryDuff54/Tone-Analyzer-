# Daily News Digest — Setup Guide

## What it does

Reads your actual Gmail newsletters every morning, uses Claude to synthesise them into
a clean digest, then emails the result back to you at robinsonduff2@gmail.com.

### General-news newsletters it reads
| Newsletter | Sender |
|---|---|
| NYT Morning Briefing | nytdirect@nytimes.com (via Apple relay) |
| NYT Breaking News | breakingnews@nytimes.com (via Apple relay) |
| Morning CORE by Nick Lampone (PVI) | nlampone@pinevalleyinvestments.com |

### AI newsletters it reads
| Newsletter | Sender |
|---|---|
| The AI Report | theaireport@mail.beehiiv.com |
| AI with Kyle | aiwithkyle@mail.beehiiv.com |
| AI for Work | aiforwork@mail.beehiiv.com |
| Uncover AI | uncoverai@mail.beehiiv.com |
| Technology Newsletter | technology-newsletter@mail.beehiiv.com |
| AI Command Brief | ai-command-brief@mail.beehiiv.com |
| The AI Break | theaibreak@substack.com |

---

## 1. Install dependencies

```bash
pip install -r requirements.txt
```

---

## 2. Set your Anthropic API key

```bash
cp .env.example .env
```

Edit `.env`:
```
ANTHROPIC_API_KEY=sk-ant-...
RECIPIENT_EMAIL=robinsonduff2@gmail.com
```

---

## 3. Set up Gmail API credentials

### 3a. Create a Google Cloud project

1. Go to https://console.cloud.google.com/
2. Click **New Project**, name it `daily-digest`, click **Create**
3. Search **Gmail API**, select it, click **Enable**

### 3b. Create OAuth 2.0 credentials

1. **APIs & Services → Credentials → + Create Credentials → OAuth client ID**
2. Configure consent screen if prompted:
   - User type: **External** → **Create**
   - App name: `Daily Digest`, add your email, save
   - Scopes page: save and continue
   - Test users: add `robinsonduff2@gmail.com`
3. Application type: **Desktop app** → name: `Daily Digest` → **Create**
4. **Download JSON** → rename to `credentials.json`
5. Move `credentials.json` into the `news_digest/` folder

> **Note:** The digest needs two Gmail scopes — `gmail.readonly` (to read newsletters)
> and `gmail.send` (to send the digest). Both are requested in the same OAuth flow.
> If you previously created a `token.json` with only `gmail.send`, delete it first
> so you get a fresh token with both scopes.

### 3c. Authenticate (first run only)

```bash
cd news_digest
python digest.py --preview
```

A browser window opens — sign in, grant access. A `token.json` is saved; future runs
use it silently.

---

## 4. Run the digest

**Send the email:**
```bash
cd news_digest
python digest.py
```

**Preview locally (no email sent):**
```bash
cd news_digest
python digest.py --preview
# then open digest_preview.html in a browser
```

**Monday / after a long weekend (look back 3 days):**
```bash
python digest.py --days 3
```

---

## 5. Schedule it daily

### macOS / Linux — cron (runs at 7:30 AM every day)

```bash
crontab -e
```

```
30 7 * * * cd /path/to/Tone-Analyzer-/news_digest && python digest.py >> ~/digest.log 2>&1
```

### GitHub Actions

Add `.github/workflows/daily-digest.yml` to run on a schedule in CI —
store `ANTHROPIC_API_KEY` and the contents of `credentials.json` / `token.json`
as GitHub Secrets.

---

## 6. Adding or removing newsletters

Edit the two dictionaries in `news_digest/gmail_reader.py`:

```python
GENERAL_NEWS_SENDERS = {
    "My New Source": "sender@domain.com",
    ...
}

AI_NEWS_SENDERS = {
    "My New AI Feed": "newsletter@beehiiv.com",
    ...
}
```

The value is whatever appears in the Gmail `from:` field for that newsletter.
