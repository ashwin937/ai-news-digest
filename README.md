# AI News Digest — Daily WhatsApp Summary

Pulls recent posts from a handful of AI/agentic-AI RSS feeds, asks
Claude to web-search for anything notable those feeds might have
missed, and sends you one WhatsApp message with the lot. Runs once a
day via a Render Cron Job.

## Important: verify the feed URLs once before relying on this

`digest/config.py` ships with a best-guess list of feeds (Simon
Willison, Latent Space, LangChain's blog, Anthropic's news, smol.ai).
RSS feed URLs drift when sites change platforms, so a couple of these
may be stale by the time you deploy — that's fine, a dead feed is
skipped and logged, it doesn't break the run. But do check Render's
logs after the first real run for lines like:

```
Could not fetch feed https://... : ...
Feed https://... looks broken (...) and returned no entries, skipping
```

If you see one, just fix or drop that URL — either edit
`DEFAULT_FEED_URLS` in `digest/config.py`, or set the `FEED_URLS` env
var to your own comma-separated list to override it without a code
change.

## 1. Get your credentials

- **Twilio** — same WhatsApp sandbox/number you set up for capo-agents
  works fine here too. Reuse the same `TWILIO_ACCOUNT_SID` /
  `TWILIO_AUTH_TOKEN` / `TWILIO_WHATSAPP_FROM`.
- **RECIPIENT_WHATSAPP_NUMBER** — your own number, in `whatsapp:+91...`
  format. Remember: if you're still on the Twilio sandbox, this number
  needs to have sent the "join xxxxx" message to the sandbox number
  first, or Twilio won't deliver to it.
- **Anthropic API key** — console.anthropic.com → API Keys. This is
  what powers the search-fallback step (Claude searches the web live
  for anything notable). Costs a few cents a day at most for one call.

## 2. Deploy to Render

1. Push this repo to GitHub as its own repo (e.g. `ai-news-digest`).
2. Render → New → Blueprint → point at the repo. `render.yaml` defines
   it as a Cron Job, scheduled for `30 3 * * *` (03:30 UTC = 9:00am
   IST) — adjust the cron expression if you're not in IST or want a
   different time.
3. Fill in the env vars Render asks for.
4. Render Cron Jobs don't run immediately on deploy — use the "Trigger
   Run" button in the Render dashboard to test it right away instead
   of waiting for 9am.

## Manual QA checklist

1. Run it locally first (see below) with real credentials in `.env`
   and confirm a WhatsApp message actually lands on your phone.
2. On Render, hit "Trigger Run" manually and check the logs — look for
   `Pulled N feed items from 5 feeds` and `Send result: {...}`.
3. Check your WhatsApp a minute or two after triggering.
4. Wait for the actual scheduled run once, to confirm the cron
   expression is doing what you expect timezone-wise.

## Running locally

```
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env             # fill in your real values
python main.py
```

With no credentials filled in, it runs in log-mode and prints what it
would have sent to your terminal instead of actually sending.

## Running the tests

```
pip install pytest
pytest -q
```
