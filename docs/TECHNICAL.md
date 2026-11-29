# Feuria: technical document

For the jury. The same content is at `http://localhost:5173/logic.html` as a canvas you can move through, where every number is read from the running game and the scenario map is filled by playing 1,000 games in the page.

## 1. The idea in one paragraph

The game is three parts that do not trust each other. A **rules engine** decides every number and outcome and never sees text. **Content**, whether written by hand or by a language model, tells the story and can only say *which* parameter an answer moves and *how strongly* (small, medium, large). The **page** shows what the engine reports and places pictures by name. This split is what makes it safe to generate almost everything while the game is played: the model can write anything, and can change nothing it is not allowed to.

```
player ──action──▶ engine ──events + new state──▶ page
                     ▲                             │
     content (labels only) ◀── validator ◀── Gemini (words only)
                                                   │
                              F13 Espresso (shapes only) ──▶ pixel converter ──▶ map, newspaper
                     every step ──▶ ClickHouse ──▶ "what did earlier games choose?"
```

## 2. The rules engine (`src/engine/`)

- `apply(state, action) → { state, events }`: a pure function. Randomness is a seeded generator kept in the state, so the same seed and choices always give the same game.
- It contains no names, no sentences and no numbers of its own. Every number is in `src/config.ts`; every name in `src/names.ts`.
- **State:** six world parameters from 0 to 100 (Roots, Orbs, Aether, Unity, People, Independence), each with a red zone at both ends, plus Ambio.
- **Actions:** `beginYear`, `answer`, `ownAnswer`, `askAround`, `back`, `turnAway`, `turningPoint`, `plant`, `endQuarter`.
- **Main rules:**
  - *Effects:* content gives `{param, dir, size}`; the engine applies `size` from the config (3 / 7 / 12).
  - *The tide:* Orbs, Independence and Aether fall every season; the fall grows each year and after a safe decision, and shrinks after a bold one. Every 3 Ambio held takes 1 off each. At or below zero the tide has turned.
  - *Ambio:* earned by ideas that work, a little by trying and by solving a trouble at its root; lost to reckless ideas; spent on the bold decision. It also draws more ideas and chances, and makes ideas wilder.
  - *Crisis and collapse:* a parameter in the red starts a crisis with a deadline; three in the red at once ends the game.
  - *Twist:* a quarter of answers turn out one size step better or worse.
  - *Own answers:* an answer written by the player is accepted only if it costs at least what it gives (small 1, medium 2, large 3), touches at most three parameters and never Ambio.
  - *Consequences:* an event can be planted to arrive 2 to 4 seasons later; it is validated like any other event.
- **Validator** (`validate.ts`): rejects content that contains a number anywhere, an unknown parameter, or a malformed letter, before the engine accepts it.
- **Tests:** 26 (`npm test`), run from a neutral world so they hold whatever the numbers in the config are.

All formulas, with the live numbers, are in frame 3 of `/logic.html`.

## 3. Outside services

All calls are made by the local server (`src/ui/vite.config.ts`, a Vite plugin). Keys come from the environment or `.env`, are never sent to the browser and never logged. Every service is optional.

### Google Gemini (`src/gen/gemini.ts`, `src/gen/scenario.ts`)

- **API:** `POST https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent`, key in the `x-goog-api-key` header, `responseMimeType: application/json` with a `responseSchema`.
- **Models:** `gemini-flash-lite-latest`, then `gemini-flash-latest` as second choice (`GEMINI_MODEL` overrides).
- **What it writes, and what happens when it fails:**

| Call | When | Fallback |
|---|---|---|
| A year: scene, two troubles with letters, a side story, ideas | years 2 to 4, while the player reads | the hand-written year |
| The letters of a season, reworded to continue the story | start of each season | the first drafts |
| The outcome of an answer | after every answer | a plain sentence |
| Reading an answer in the player's own words | when one is sent | a refusal |
| A consequence | after about half of the answers | none |
| The newspaper of a season | end of each season | a template edition |
| What a decision leaves standing (for a drawing) | after the decision of the year | none |
| The final newspaper | the end | a plain edition |

- **How it is kept in line:**
  - *Schema:* an answer has two lists, `costs` and `helps`; the model names a parameter and a size in each. Direction comes from the list, the number from the engine. There is no field for a number.
  - *Checks on every text:* the engine's validator; real-world names; modern words; loaded words in answers (neither answer may be framed as the wrong one); data rules (every letter retells a data point from `src/content/database.ts`); how costs are spread over the parameters.
  - *Repair:* only failing sentences are rewritten; up to three attempts; then the fallback.
  - *The referee:* a reading of the player's own words is checked by the engine's rule, and a generous reading is trimmed to a fair one in code.
- **Memory:** a log of what happened (the last 60 dated sentences) is sent with every request, so later text can refer to earlier decisions.

### F13 Espresso (`src/gen/espresso.ts`, `src/gen/pixelize.ts`, `src/gen/draw.ts`)

- **API:** an OpenAI-style chat completions endpoint, model `espresso`, `Authorization: Bearer`. The answer is an SVG of flat vector shapes.
- **Use during play:** Gemini names one object; the description passes the word checks; Espresso draws it; the game's converter turns it into pixel art.
- **The converter** (written for the game, no dependencies): reads each path and cuts curves into straight pieces; fits the drawing into the target grid; samples nine points per pixel and takes the shape on top; snaps each colour to the shared 85-colour palette; limits a map piece to six colours and removes lone pixels; adds the outline; writes whole-pixel rectangles. An ink mode with ordered dither is used for the newspaper.
- **Limits handled:** one request at a time, about a second apart, retries on "too many requests" and gateway errors; a drawing takes 35 to 60 seconds, so nothing waits for it; every drawing is cached by its description in `art-cache/`.
- **The art set** (370 pictures in `src/ui/public/art/`) was made before play with the same model and Teo's own converter, which keeps Espresso's named parts as layers. See `assets/feuria_art/STYLE.md` and frame 9 of `/logic.html`.

### ClickHouse Cloud (`src/gen/clickhouse.ts`, `src/data/telemetry.ts`, `src/sim/load.ts`)

- **API:** the plain HTTP interface, `X-ClickHouse-User` / `X-ClickHouse-Key` headers, `JSONEachRow` for inserts, query parameters for values. No client library.
- **Schema:** one table `events` (`MergeTree`, ordered by `type, ref, game_id, seq`), one row per action and per engine event, with the seven numbers after it. A game is a random id; no personal data.
- **Two incremental materialized views** keep the counts the game asks for during play (answers per letter, endings per way of playing), so those lookups read a few hundred rows however many games are stored.
- **Inserts:** a played game sends a few rows per click, using async inserts; the simulator sends large gzip-compressed batches.
- **Use in the game:** after an answer, "Of N earlier answers to this letter, P in 100 chose the same"; at the end, how many games took the same path and where the game's numbers stand among all others.
- **Use for balance:** `npm run sim:load -- 2000` writes 10,000 automatic games (about 850,000 rows). Frame 10 of `/logic.html` queries them live and shows ClickHouse's own timings.
- **Measured on 853,000 rows:** answers per letter 5 ms; endings by way of playing 6 ms; the tide per season 12 ms; every answer joined to how its game ended 54 ms.

### Gradium (`src/gen/voice.ts`)

- **API:** `POST https://api.gradium.ai/api/speech/tts`, key in `x-api-key`, `output_format: pcm_24000`, wrapped as WAV by the server.
- **Use:** the briefing, recorded once and kept in `voice-cache/`, and the headline of each newspaper. Nothing else is spoken, to keep the cost down.
- **Telling:** what is sent to the voice differs from what is shown: names are respelled for pronunciation and pauses are inserted.

## 4. The page (`src/ui/`)

- One page, no framework: the state is drawn to HTML on every change.
- The map is built from pieces placed by name (`src/art/scene.ts`): terrain, places, units, season sprites, and a picture for each parameter near or in the red. Pieces with a second frame are animated in CSS.
- Sound: effects are synthesised with the Web Audio API; two music tracks cross-fade with the state of the world; the narrator ducks the music.
- `logic.html`: the canvas that explains all of this. `art.html`: every picture and the map in any state.

## 5. How it was tested

- **Engine:** 26 unit tests.
- **Balance:** five automatic players (`src/sim/bots.ts`) that use only what a player could know. With the current numbers, careful play reaches the good ending in about 40 of 100 games; playing only safe never does and loses about 70.
- **The real page:** a script drives the actual page code with a stand-in browser, in three styles, with sample content and with live Gemini and Espresso, and saves screens.
- **A fresh clone without keys** was installed and run: the game plays on the hand-written years, with the recorded briefing.

## 6. Known limits

- The page is served by Vite's development server, which also holds the keys. There is no hosted build.
- Espresso drawings arrive a season late and are rough at map size.
- The automatic players see the effects of answers exactly; people see only arrows, and will do worse.
- The simulated games in ClickHouse were played before free-text answers and consequences existed, so they contain none.
- The hand-written decisions of years 2 and 3 are stand-ins.
