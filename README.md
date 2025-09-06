# Amazon Warehouse Job Notifier (London & St. Thomas, ON)

Get **instant Telegram alerts** when new Amazon warehouse jobs appear in **London, Ontario** or **St. Thomas, Ontario** on https://hiring.amazon.ca/app#/jobSearch.

> Mode: **Notification-only** (no auto-submit yet). Opens job links so you can apply fast.

---

## Features
- Monitors Amazon hiring page with a headless browser (Playwright).
- Filters for **London, ON** and **St. Thomas, ON**.
- Sends **instant Telegram messages** with job title + location + apply link.
- Persists `seen_ids.json` so you’re only alerted to **new** postings.
- Configurable polling interval and optional keyword filtering.

---

## Quick Start

### 1) Install dependencies
```bash
# Python 3.10+ recommended
pip install -r requirements.txt

# Install Playwright browsers
python -m playwright install
```

### 2) Set environment variables
Copy `.env.example` to `.env` and fill in your details:
```bash
cp .env.example .env
```

Edit `.env`:
```
TELEGRAM_BOT_TOKEN=123456:ABC-your-bot-token
TELEGRAM_CHAT_ID=123456789   # your chat ID
```

How to get these quickly:
1. In Telegram, talk to **@BotFather** → `/newbot` → get `TELEGRAM_BOT_TOKEN`.
2. Start a chat with your bot, send any message.
3. Get your chat id quickly via https://api.telegram.org/bot<YOUR_TOKEN>/getUpdates (send a message to your bot first).

> If your chat ID is negative (e.g., for groups), paste it as-is (e.g. `-1001234567890`).

### 3) Configure locations / polling
Edit `config.json` if needed:
```json
{
  "locations": ["London", "St. Thomas"],
  "province": "Ontario",
  "country": "Canada",
  "poll_interval_seconds": 60,
  "job_keywords_any": ["warehouse", "fulfillment", "associate"],
  "open_links_on_alert": true
}
```

### 4) Run
```bash
python main.py
```

Let it run in a terminal window. You will receive Telegram alerts as soon as new jobs appear.

---

## Files
- `main.py` – orchestrates the loop (poll → diff → notify).
- `scraper.py` – Playwright scraper for job cards.
- `notifier.py` – Telegram notifier.
- `storage.py` – persists and loads `seen_ids.json`.
- `config.json` – filter & behavior configuration.
- `.env` – secrets (Telegram).
- `requirements.txt` – Python dependencies.

---

## Tips
- Keep `poll_interval_seconds` at 30–60s for near-instant alerts.
- If you see no results, try setting `job_keywords_any` to `[]` to notify on **all** roles in those cities.
- You can add more cities by editing `config.json` → `"locations"`.
- For desktop auto-open, set `"open_links_on_alert": true` (opens in default browser).

---

## Troubleshooting
- **No alerts?** Ensure:
  - Your bot token and chat ID are correct.
  - You’ve sent a message to your bot first.
  - Playwright is installed (`python -m playwright install`).
- **Amazon blocks?** The script uses polite headless browsing with realistic headers. If issues persist, increase `poll_interval_seconds` to reduce frequency.

---

## Next Step (Optional)
- Add email fallback (`smtplib`) or Discord/Slack webhooks.
- Add **auto-apply module** once resume/work history fields are finalized.
