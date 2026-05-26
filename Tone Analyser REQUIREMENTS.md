# Tone Analyser — Requirements

## Overview

A single-page HTML tool that analyses the tone of pasted writing by sending it to the Claude API and displaying structured results inline. No external libraries. No build step. One file.

---

## Tech Stack

- **Single file:** `index.html` (HTML + CSS + vanilla JavaScript)
- **API:** Anthropic Messages API — `https://api.anthropic.com/v1/messages`
- **Model:** `claude-sonnet-4-20250514`
- **Transport:** Native `fetch()`
- **Dependencies:** None — no CDN links, no npm packages

---

## UI Components

### 1. API Key Input
- Type: `password` (characters masked)
- Placeholder: `sk-ant-…`
- Label: `API Key`
- Positioned at the top of the page

### 2. Writing Input
- Element: `<textarea>`
- Label: `Paste your writing here`
- Minimum height: 300px, full width
- Placeholder: `Paste the text you want to analyse…`

### 3. Analyse Button
- Label: `Analyse Tone`
- Background colour: `#2563EB`
- Text: white
- Disabled while request is in flight

### 4. Spinner
- Displayed between button and results while the fetch is pending
- Pure CSS animation — no GIF, no external icon
- Hidden when idle or when results are shown

### 5. Results Box
- Background: `#EFF6FF` (light blue)
- Hidden until a successful response is received
- Renders three labelled sections (see System Prompt below):
  - **OVERALL TONE**
  - **WHAT'S WORKING** (3 bullets)
  - **WHAT TO CONSIDER** (3 bullets)
- Parses and formats Claude's plain-text response into readable HTML

### 6. Error Box
- Background: red (e.g. `#FEE2E2`), red border, dark red text
- Hidden unless an error occurs
- Displays validation errors and API/network errors

### 7. Clear & Start Again Button
- Appears after results or an error are shown
- Resets: textarea, results box, error box, spinner
- Does NOT clear the API key field

---

## System Prompt (exact string to send)

```
You are a professional writing coach. Analyse the tone of the writing.
Respond with three sections:

OVERALL TONE
[Your analysis here]

WHAT'S WORKING
• [Point 1]
• [Point 2]
• [Point 3]

WHAT TO CONSIDER
• [Point 1]
• [Point 2]
• [Point 3]

Be specific. Reference the actual words or phrases in the text.
```

---

## API Call Specification

### Endpoint

```
POST https://api.anthropic.com/v1/messages
```

### Required Headers (authoritative — use these exact strings)

| Header | Value |
|---|---|
| `x-api-key` | Value from the API key input field |
| `anthropic-version` | `2023-06-01` |
| `content-type` | `application/json` |
| `anthropic-dangerous-direct-browser-access` | `true` |

> **⚠ Header name note:** An earlier draft of this file used `anthropic-dangerous-direct-browser-calls`. The correct header name per these requirements is `anthropic-dangerous-direct-browser-access`. Verify against the current [Anthropic docs](https://docs.anthropic.com) before shipping, as this header controls direct browser access and must be exact.

### Request Body

```js
fetch("https://api.anthropic.com/v1/messages", {
  method: "POST",
  headers: {
    "x-api-key": "<value from API key input>",
    "anthropic-version": "2023-06-01",
    "content-type": "application/json",
    "anthropic-dangerous-direct-browser-access": "true"
  },
  body: JSON.stringify({
    model: "claude-sonnet-4-20250514",
    max_tokens: 600,
    system: "<system prompt above>",
    messages: [
      {
        role: "user",
        content: "<value from textarea>"
      }
    ]
  })
})
```

### Token Budget

- `max_tokens`: **600**
- This is intentionally lower than the earlier draft value of 1024
- Sufficient for the three-section structured response; trim the system prompt if responses are being cut off

---

## Behaviour & Validation

| Condition | Expected behaviour |
|---|---|
| API key field is empty | Show error box: `Please enter your API key.` Do not call the API. |
| Textarea is empty | Show error box: `Please paste some text to analyse.` Do not call the API. |
| Request in flight | Disable button · Show spinner · Hide previous results/errors |
| Successful response | Hide spinner · Render formatted results in blue box · Show Clear button |
| API error (non-2xx) | Hide spinner · Show error box with status + message · Show Clear button |
| Network / fetch failure | Hide spinner · Show error box with generic message · Show Clear button |
| Clear & Start Again clicked | Hide results · Hide error · Hide spinner · Clear textarea · Re-enable button |

---

## Response Parsing

Claude's response will be plain text with the three sections separated by headings. The renderer should:

1. Split on the section headings (`OVERALL TONE`, `WHAT'S WORKING`, `WHAT TO CONSIDER`)
2. Wrap each heading in a `<h3>` tag
3. Convert bullet lines starting with `•` into `<li>` elements inside a `<ul>`
4. Wrap remaining paragraph text in `<p>` tags
5. Render the assembled HTML into the results box

---

## Out of Scope (v1)

- No streaming
- No conversation history / multi-turn
- No file upload
- No copy-to-clipboard
- No dark mode
- No local storage of API key
