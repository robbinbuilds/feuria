<p align="center">
  <img src="docs/logo.svg" alt="Feuria" width="560">
</p>

<p align="center">
  <b>A decision game about a fantasy world that is quietly our own.</b><br>
  Made in one weekend at the Big Berlin Hack, November 2026, by Robbin and Teo.
</p>

<p align="center">
  <a href="#play-it">Play it</a> ·
  <a href="#how-a-game-goes">How a game goes</a> ·
  <a href="#what-is-technically-in-it">What is in it</a> ·
  <a href="docs/TECHNICAL.md">Technical document</a> ·
  <a href="docs/HOSTING.md">Hosting</a>
</p>

---

You arrive in Feuria as an outsider, sent for by the Wise. For four years its people bring you their troubles, and once a year you take a decision for all of them. Feuria is slipping: every season it loses a little of its prosperity, its independence and its craft, while two great powers across the sea pull ahead. Standing still loses. The way back is **Ambio**, collective ambition: it is costly to build, it can go wrong, and it is the only thing that turns the tide.

Feuria is Europe, Ameron and Qinara are the United States and China, Aether is AI, and every letter you answer retells a real fact from 2026. The game does not say so at first: the Wise lets it out a little more each year.

It was inspired by the book "Europe 2031" (in Dutch, "Als Europa verliest"), and built to find out how far today's AI models can be pushed inside a game whose rules they are not allowed to touch.

## Play it

**We recommend running it locally: that is where it performs best.** A hosted copy works, but its server is slower, so pictures, voice and generated text take longer to arrive.

You need [Node.js](https://nodejs.org) 22.18 or newer. Nothing else is installed globally.

```bash
git clone https://github.com/robbinbuilds/feuria
cd feuria
npm install
npm run dev
```

The game opens at http://localhost:5173. Use a recent desktop browser, with sound on. A game takes about 20 minutes.

**It runs without any keys.** You then play the four hand-written years, with the narrated briefing, the music, the map and the newspaper. With keys (below) the letters, outcomes, newspapers, consequences and drawings are generated as you play.

### Keys, for the full game

Copy `.env.example` to `.env` and fill in what you have. Each service is optional and switches itself on when its key is present.

| Variable | Service | What it switches on |
|---|---|---|
| `GEMINI_API_KEY` | Google Gemini | letters written for your game, outcomes, newspapers, answers in your own words, consequences |
| `ESPRESSO_API_KEY` | F13 Espresso | a monument on the map for each decision of the year, engravings in the newspaper |
| `GRADIUM_API_KEY` | Gradium | the narrator speaking each newspaper headline (the briefing is already recorded in the repo) |
| `CLICKHOUSE_URL`, `CLICKHOUSE_USER`, `CLICKHOUSE_PASSWORD` | ClickHouse Cloud | every game recorded; "what earlier games chose"; how rare your path is |

Keys are read by the local server only. They never reach the browser and are never logged.

### Letting others play the full game

Keys never go in the repository. To let others play with them, host a copy that holds the keys, behind a password and with hourly limits: see [docs/HOSTING.md](docs/HOSTING.md).

### Useful addresses

| Address | What |
|---|---|
| `http://localhost:5173` | the game |
| `http://localhost:5173/?samples` | the hand-written years only, nothing generated |
| `http://localhost:5173/?seed=7` | a fixed game: the same seed and the same choices give the same game |
| `http://localhost:5173/logic.html` | **how it works**: a pan-and-zoom canvas with twelve frames, every number read live from the game |
| `http://localhost:5173/art.html` | every picture, and the map in any state |

## How a game goes

- **Four years, four seasons each.** In winter, spring and summer Feurians write to you. You cannot hear everyone: each season fits a limited number of conversations.
- **Each letter has two answers, or your own.** The buttons show what each answer moves. You can also type any answer: a clerk reads what it would cost, and nothing is free.
- **Two troubles a year** are decided by how you answered the letters that belong to them.
- **Ambitious Feurians** come with ideas. Ask around, back them or turn them away. An idea that works raises Ambio.
- **The tide** takes Orbs, Independence and Aether every season, more each year. Ambio holds it back, and enough of it turns it.
- **Red is a crisis.** Three parameters in the red at once, and Feuria comes apart.
- **In autumn, the decision of the year:** a bold option that needs Ambio, or one of two safe ones that wear out.
- **Decisions come back.** An answer can leave a consequence that arrives seasons later.
- **The Weekly Orb** reports each season, and the last edition tells how it ended.
- **The Wise** speaks after a season in which something happened, and ties it to a real fact from our world.

## What is technically in it

The short version; the long one is in [docs/TECHNICAL.md](docs/TECHNICAL.md) and, interactively, at `/logic.html`.

- **A rules engine that owns every number.** `apply(state, action)` is a pure function with seeded dice. Content, written or generated, can only use the labels *small, medium, large*; the engine turns them into numbers from one config file.
- **A language model that can write anything and change nothing it should not.** Gemini writes to a schema in which it has no field for a number, and what it writes passes the engine's validator and four word and data checks, with a hand-written fallback.
- **Free-text answers, refereed.** The player's own words are read into the fixed table by Gemini and then judged by an engine rule: an answer may not give more than it costs.
- **Consequences written now, arriving later.** A generated event is planted in the engine and returns as an urgent letter that names the old decision.
- **A world drawn while you play.** F13 Espresso draws one object as vectors; the game's own converter turns it into pixel art in the game's palette and places it on the map.
- **An art set made the same way.** 372 layered SVG pictures, drawn by Espresso and by code and converted by Teo's pipeline (see [his notes](assets/feuria_art/STYLE.md)).
- **Every game recorded in ClickHouse.** One row per step; two materialized views answer "what did earlier games choose?" in about 5 ms while you play; the logic page shows 10,000 simulated games live.
- **A narrator and adaptive music.** Gradium speaks the briefing and each headline; two tracks fade into each other with the state of the world; the sound effects are made in the browser.

## Commands

| Command | What it does |
|---|---|
| `npm run dev` | start the game |
| `npm test` | 26 tests of the rules engine |
| `npm run sim -- 1000` | play 1,000 automatic games per way of playing and print how they end |
| `npm run sim:load -- 2000` | play 10,000 automatic games and write every step to ClickHouse |
| `npm run gen:check -- 5` | generate years with Gemini and report which pass the checks |
| `npm run art:check` | check that every picture the game expects is there and well-formed |
| `npm run typecheck` | check the types |
| `npm run build` | build the three pages (the game, the logic canvas, the art check) |
| `npm start` | serve the built pages with the game's endpoints, as a host does |

## Where things are

| Path | What |
|---|---|
| `src/engine/` | the rules: types, engine, validator, tests. No names, no text, no numbers of its own |
| `src/config.ts` | every number of the game, in one file |
| `src/names.ts` | every Feurian name, in one file |
| `src/content/` | the hand-written years, crises, events, lore and the data base of real facts |
| `src/gen/` | Gemini, F13 Espresso, the pixel converter, Gradium, ClickHouse |
| `src/sim/` | automatic players, the simulator, the ClickHouse loader |
| `src/data/` | what is recorded about a game |
| `src/art/` | which pictures exist and where each piece stands on the map |
| `src/ui/` | the page, the logic canvas, the art check page, and the local server's endpoints |
| `assets/` | Teo's art deliveries and his tools |
| `art-cache/`, `voice-cache/` | drawings and recordings made so far, kept so they are never made twice |
| `docs/` | the technical document, hosting, the game design and its decision map, the research behind the letters |

The first night's experiments are no longer in the tree; they are kept in the history at the tag `v0-experiments`.

## Built with

- **TypeScript**, run directly by **Node.js** 22 (no compile step), and **Vite** for the page and the local server. No runtime dependencies.
- **Google Gemini** (`gemini-flash-lite-latest`) for text.
- **F13 Espresso** for vector drawings.
- **ClickHouse Cloud** for recording and analytics.
- **Gradium** for the narrator's voice.
- **Claude Code** as the coding assistant throughout.
- Fonts: Cormorant Garamond and PT Sans Caption, from Google Fonts.

## Licence

The code and the generated art are under the [MIT licence](LICENSE). Three things are not: the photograph of the makers, the two music tracks, and the PDF documents in `docs/`.

## Team

Robbin and Teo. Robbin made the game, its rules and the generation; Teo made the art, the art pipeline and the interface pass.

<p align="center"><img src="src/ui/public/about/robbin-and-teo.jpg" alt="Robbin and Teo on their way to the Big Berlin Hack" width="320"></p>
