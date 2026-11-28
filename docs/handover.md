# Feuria: handover

State of the experiments at tag `v0-experiments` (28 November 2026). Facts only.

## What is built, and where

| Part | Where | Notes |
|---|---|---|
| Game engine | `src/game/engine.ts` | Pure functions, no dependencies. `createGame(content)` gives `newGame(seed)` and `step(state, action)`. Seeded random. |
| All content and numbers | `src/game/content.ts` | Rules, 20 events, 4 main tasks, 2 turning points, 4 endings, newspaper stories, letters, briefing, meter notes. |
| Inovta Desk content | `src/game/desk.ts` | 10 explainers, mapping lines, Tavily queries, fallback cards, decoder lines, trusted news sources. |
| Bots | `src/game/bots.ts` | ignore, random, first, orb-greedy, balance, bold, safe, planner (planner is an extra, not in the brief). |
| Newspaper helpers | `src/news/paper.ts`, `ink.ts`, `writer.ts`, `world.ts` | Plain-text edition, ink recolouring of SVGs, Gemini lead writer, "In our world" card (Tavily). |
| Terminal mode | `scripts/play.ts` | `npm run play` (`-- --seed 42` for a fixed game). |
| Balance simulation | `scripts/simulate.ts` | `npm run sim`. 1,000 games per bot, plus a runaway check. |
| Web test page | `web/index.html`, `scripts/web.ts` | `npm run web`, then http://localhost:5173. The server strips types and serves the real engine. |
| Keys and Espresso client | `scripts/services.ts` | Reads `.env`. Rate limit: 2 in flight, 600 ms between starts. |
| Lead images | `scripts/art.ts`, `art-cache/` | `npm run art` draws missing images. 25 drawings are cached and committed. |
| F13 API test | `test-espresso.mjs`, `espresso-test/` | Gallery in `espresso-test/index.html`, raw numbers in `results.json`. |
| Tests | `src/game/engine.test.ts`, `src/news/news.test.ts` | `npm test`. 73 tests, all passing. |

No dependencies. Needs Node 22.18 or newer (it runs TypeScript directly). There is no build step and no web framework yet.

## Game rules as implemented

- 12 weeks. Seven meters, 0-100: Roots, Orbs, Inovta, Ambio, Unity, People, Independence.
- Each week 2 new events. An option is bold or safe, may cost Orbs, and moves up to 3 meters.
- Bold options: +4 Ambio, 25% chance to fail (Orbs lost, Ambio -3, nothing else happens).
- "Back a character": costs Orbs, gives Ambio over the next 3 weeks.
- Events left open: People -1 and Ambio -1 per event per week; costs and losses grow 25% per week.
- Inovta drifts down every week, faster over time. Inovta gains are multiplied by 0.5 + Ambio/100. Each week Ambio changes by (Inovta - 35) x 0.1.
- Main tasks are checked at their deadline week; turning points are gated by Ambio (55 in week 6, 60 in week 9).
- Order at the end of a week: deadlines, turning points, open-event losses, backing, Inovta-Ambio loop, drift.
- Goal score "Feuria's Future": geometric mean of Flourish (Roots, People, Orbs), Self-reliance (Independence, Inovta) and Harmony (Unity). Zones: 70+ thriving, 40-69 holding, under 40 fading.
- Forecast: each meter's average change over the last 3 weeks, projected to week 12, with known drift; tasks and turning points still ahead are decided on the projected meters.
- Endings are decided by flags plus four meter minimums. They do not use the Future score.

## Balance (1,000 games per bot, seeds 1-1000)

| Bot | Wins | Average final Future |
|---|---|---|
| ignore | 0% | 32 |
| random | 2% | 38 |
| first | 1% | 41 |
| orb-greedy | 0% | 5 |
| balance | 34% | 52 |
| bold | 35% | 56 |
| safe | 0% | 20 |
| planner | 46% | 55 |

- All four endings are reached.
- Bold-only runs out of Orbs in 61% of games.
- After week 4, 32% of balance and bold games are already lost (win chance 10% or less); about 60% are still open.
- Ahead on Ambio after week 4: 55% wins (balance). Behind: 11%.
- The week-6 forecast names the right ending 41-66% of the time for the bots whose games are still open.

Known weak spots: Orbs have no regular income; saving the stables is hard (planner 26%); the Orb Compact rarely happens (6-25%); safe-only can never win; the balance bot plays almost like the bold bot.

## F13 Espresso test results

10 requests, all returned a valid SVG on the first try. No 429s, no resends.

- **Speed:** single objects 8.9-14.9 s (median 12.4 s). Chart 1.6 s, map 7.5 s, object with photo 21.9 s, whole scene 33.5 s. In the later batch of 25 images, with 2 in flight, the last ones finished after about 140 s.
- **Dragon and golem:** both drawn. The drake is a green dragon with saddle, straps and buckles. The golem is a blocky stone figure; asked to walk, it stands facing front. No refusals, no real-animal substitutes.
- **Whole scene:** it draws one, but poorly: small crude dragons, most of the land as one 280 KB shape, 341 KB in total.
- **SVG structure:** every shape is one `<path>` in its own `<g id="component-N" data-component-id="N">`, with one flat fill. No gradients, filters, clip paths, text or transforms. 48-150 paths per object (the orb has 3).
- **Part names:** not in ids. They are in an XML comment before each path (`<!--roof-->`). 64-100% of paths have one. Names differ between requests for the same prompt.
- **Background:** object drawings have none; they are transparent around the subject and in the thin gaps between parts. Only the chart and the map have a white background rect.
- **viewBox:** `0 0 1024 688` for five of six objects; the forge came back `0 0 1024 1024`. The subject does not fill the canvas.
- **Combining:** ids collide across drawings (`component-1` in each), so prefix them when inlining.
- **No glow:** "glowing" prompts come back as flat shapes.
- **Extras:** the forge prompt came back with a blacksmith nobody asked for.
- **Photo option:** PNG 1289x866, transparent background, 1.7 MB, same aspect ratio as the SVG.
- **Not tested:** the `labels` and `language` options.
- The Espresso key is valid for 48 hours from issue. The 25 newspaper images are cached in `art-cache/` so they work without it.

## External services

| Service | Status | Key in `.env` |
|---|---|---|
| F13 Espresso | Working. | `ESPRESSO_API_KEY` |
| Gemini | Working live. Model `gemini-flash-lite-latest`, 0.6-1.4 s, 15 of 15 leads accepted. `gemini-2.5-flash` is retired; the larger flash models took 7-17 s. | `GEMINI_API_KEY`, optional `GEMINI_MODEL` |
| Tavily | Not tested live: no key. Only the endpoint and sign-in were confirmed from the docs; the `topic` and `time_range` fields I send were not. Every "Now" card shows its stored fallback until a key is added. | `TAVILY_API_KEY` |

## What works

- Engine, bots, simulation, terminal mode, web test page, 73 tests, strict type check.
- The Weekly Orb: an edition every week with lead story, lead image in ink, news from beyond the borders, council notes, letters with option buttons, exchange ticker, seers, final edition.
- Gemini writes headline and article from the edition's facts; the template is used if it is slow, fails, runs long, or uses a real-world or unknown name.
- Inovta Desk flip card, "In our world" back with fallback cards, decoder tracked in game state and shown in full at the end.

## What does not work, or is unfinished

- Tavily is untested live (see above).
- The name check cannot catch an invented name at the start of a sentence.
- Gemini text is sometimes weak: one failed bold choice was headlined with the offer instead of the failure; game jargon ("turning point") can leak into an article.
- Most bold results get a generic headline; only 5 options have a story of their own.
- "The Crystal Forge" means two things: the explainer says it builds the lathes that cut crystals (ASML); the turning-point story says it is a furnace fed by a crystal seam.
- The scenario cards (topics 7, 8, 10) hold only one line each; the Europe 2031 scenario text was not available.
- There is no real game UI: `web/index.html` is a single-file test page.
- The plan to build scenes from separate recoloured drawings has not been started. Only the newspaper uses Espresso images.

## Decisions made along the way

- Turning point thresholds were lowered to 40/44 under the six-meter rules, then set back to 55/60 when Ambio became its own meter.
- Winning needs one turning point plus Roots 50, Independence 40, Inovta 40, People 45.
- Ameron's protectorate needs three Ameron flags; Qinara's debtor two Qinara flags.
- Four main tasks are defined and three appear per game: saving the stables triggers the Inovta Charter, losing them triggers "Buy back the Hollow forges".
- Ambio starts at 30.
- Backing a character is tagged safe and cannot fail.
- Open events lower People as well as Ambio.
- "Aether" was renamed to "Inovta" everywhere, including story text. Flag and event ids still contain `aether`.
- "Hearthfire" became `future` ("Feuria's Future"); the pillar "Independence" became `selfReliance` ("Self-reliance").
- Lead story priority: turning point, main task, delayed consequence, bold result.
- Only the lead's own facts are sent to Gemini.
- Real-world facts on cards come only from a Tavily result from 22 trusted sources or a stored fallback card.
- Three decoder lines were added to the seven given: Hollows = robots and automation, Feuria = Europe, the middle realms = the middle powers.
- Text mode shows the "In our world" card straight away, which counts as flipping it.
- `art-cache/` is committed on purpose. `.env` is not.

## To be checked by a person

- The 20 letters, the 25 newspaper stories and the 10 Inovta Desk articles are first drafts.
- The 7 fallback cards in `src/game/desk.ts` were checked by web search on 28 November 2026; read them against their sources before a demo.
