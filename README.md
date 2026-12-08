# weird-town-bot

Renders one blocky 3D Short per run (voice, captions, sound) and uploads it to the Weird Town Bob YouTube channel.

## One-time setup
1. Create a Composio API key (dashboard.composio.dev, project settings, API keys).
2. In this repo: Settings, Secrets and variables, Actions, New repository secret: `COMPOSIO_API_KEY`.
3. Optional repo variables (same page, Variables tab): `NOTIFY_EMAIL`, `YT_ACCOUNT_ID`, `GMAIL_ACCOUNT_ID`, `COMPOSIO_USER_ID`.
4. Actions tab, enable workflows, then run "daily-short" once by hand (Run workflow) to test.

## Daily use
- It runs every day at the cron time in `.github/workflows/daily.yml` and posts the next episode in `episodes.json`.
- "Run workflow" posts on demand, any time. You can pick an episode id and privacy.
- Every run emails you the result. If the YouTube upload fails, the video is attached to the email.

## Adding episodes
Add an entry to `episodes.json` (slots choose scene types, texts is what is spoken, disp is the on-screen words) and append its id to `order`.
Scene slots: 0 clock tower hook, 1 mayor stage, 2 Bob close-up, 3 run, 4 lava, 5 gravity flip, 6 duck, 7 cardboard box, 8 countdown, 9 vanish, 10 ending.
