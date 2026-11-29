# Hosting Feuria so others can play the full game

The full game needs keys for Gemini, F13 Espresso, Gradium and ClickHouse. Keys never go in the repository, so to let others play with them the game runs on a server that holds them.

## What a host has to do

Any host that runs Node 22.18 or newer works. Two commands:

| | Command |
|---|---|
| Build | `npm install && npm run build` |
| Start | `npm start` (listens on `$PORT`) |

`npm start` serves the built page together with the same endpoints the development server has.

## Settings (environment variables)

| Variable | What |
|---|---|
| `SITE_PASSWORD` | **Set this on any public copy.** The site then asks for a password; any user name works. Give it to the people who should play |
| `GEMINI_API_KEY`, `ESPRESSO_API_KEY`, `GRADIUM_API_KEY` | the services; each is optional |
| `CLICKHOUSE_URL`, `CLICKHOUSE_USER`, `CLICKHOUSE_PASSWORD` | the data base |
| `LIMIT_TEXT`, `LIMIT_DRAW`, `LIMIT_VOICE` | how many requests an hour, for all players together, may go to Gemini (default 1500), Espresso (60) and Gradium (200). Past the limit the game falls back to its hand-written content, plain sentences and silence; it keeps working |

## On Render (one way to do it)

1. Sign in at render.com with the GitHub account that owns the repository.
2. New → Blueprint → choose this repository. Render reads `render.yaml`.
3. Fill in the values it asks for: a `SITE_PASSWORD` of your choosing, and the keys.
4. Deploy. The address is `https://<name>.onrender.com`.

On the free plan the service sleeps when nobody uses it; the first visit after that takes about a minute.

## Things to know

- Drawings and recordings made on the server are lost when it restarts. The recorded briefing is in the repository, so it is always there.
- A played game uses roughly 100 to 150 Gemini requests, 4 to 8 Espresso drawings and about 20 Gradium headlines.
- Without `SITE_PASSWORD` anyone with the address can spend the keys, up to the hourly limits.
