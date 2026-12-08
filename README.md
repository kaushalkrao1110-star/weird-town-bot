# weird-town-bot
Renders one blocky 3D Short per run (own 3D engine + free Kokoro voice), uploads it to the Weird Town Bob channel via Composio, and emails you the result.

## One-time setup
1. Create a Composio API key (dashboard.composio.dev -> Settings -> API keys).
2. In this repo: Settings -> Secrets and variables -> Actions -> New repository secret:
   - `COMPOSIO_API_KEY` = your key (required)
   - `COMPOSIO_USER_ID` = your Composio user id (only if uploads say user not found)
3. Actions tab -> daily-short -> Run workflow to post right now. It also runs every day on the cron schedule.

## Episodes
`episodes.json` holds the queue. `state.json` records which are done. When the queue is empty you get an email: ask Claude for new episodes.
If the automatic upload fails (quota etc.), the email attaches the video so you can upload it by hand.
