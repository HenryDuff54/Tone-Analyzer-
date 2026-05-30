# Daily News Digest — Setup Guide

## What it does

Fetches top stories from BBC News, The Guardian, Reuters, Hacker News, USA Today, New York Times, and Tangle, plus AI-specific news from Import AI, The Rundown AI, AI News, and Hacker News AI posts. Claude synthesises everything into a formatted HTML email sent to your Gmail.

---

## 1. Install dependencies

```bash
pip install -r requirements.txt
```

---

## 2. Set your Anthropic API key

Copy `.env.example` to `.env` in the project root:

```bash
cp .env.example .env
```

Edit `.env` and fill in your key:

```
ANTHROPIC_API_KEY=sk-ant-...
RECIPIENT_EMAIL=robinsonduff2@gmail.com
```

---

## 3. Set up Gmail API credentials

### 3a. Create a Google Cloud project

1. Go to https://console.cloud.google.com/
2. Click **New Project**, give it a name (e.g. `daily-digest`), click **Create**
3. In the search bar type **Gmail API**, select it, click **Enable**

### 3b. Create OAuth 2.0 credentials

1. In the left sidebar go to **APIs & Services → Credentials**
2. Click **+ Create Credentials → OAuth client ID**
3. If prompted to configure the consent screen:
   - Choose **External**, click **Create**
   - Fill in App name (e.g. `Daily Digest`) and your email, save
   - On the **Scopes** page click **Save and Continue**
   - On the **Test users** page add `robinsonduff2@gmail.com`, save
4. Back on Create OAuth client ID:
   - Application type: **Desktop app**
   - Name: `Daily Digest`
   - Click **Create**
5. Click **Download JSON**, rename the file to `credentials.json`
6. Move `credentials.json` into the `news_digest/` folder

### 3c. Authenticate (first run only)

```bash
cd news_digest
python digest.py --preview
```

A browser window will open asking you to sign in with Google and grant permission. After approval a `token.json` file is saved — future runs use this automatically without a browser.

> **Note:** `credentials.json` and `token.json` are in `.gitignore` and will never be committed.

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
# Opens digest_preview.html — open it in a browser
```

---

## 5. Schedule it daily (optional)

### macOS / Linux — cron

```bash
crontab -e
```

Add (runs every day at 7:00 AM):

```
0 7 * * * cd /path/to/Tone-Analyzer-/news_digest && python digest.py >> ~/digest.log 2>&1
```

### GitHub Actions

See `.github/workflows/daily-digest.yml` if you want the digest to run in CI without a local machine.

---

## News sources

| Category | Source | Feed |
|----------|--------|------|
| General | BBC News | BBC RSS |
| General | The Guardian | Guardian RSS |
| General | Reuters | Reuters RSS |
| General | Hacker News | HN RSS |
| General | USA Today | USA Today RSS |
| General | New York Times | NYT RSS |
| General | Tangle | Tangle RSS |
| AI | Import AI | Substack RSS |
| AI | The Rundown AI | therundown.ai RSS |
| AI | AI News | artificialintelligence-news.com RSS |
| AI | Hacker News AI | HN filtered RSS |
