# Space Cadet Pinball: Web + Telegram Mini App MVP Plan

Status as of Thu Dec 10, 2026 (night). Working branch: `wasm-mvp` in `cartiercode/space-cadet-web`. **M0 and M1 done. M2 code done, pending a real-device / real-Telegram check. M3 is live:** GitHub Pages serves `wasm-mvp` (root) at https://cartiercode.github.io/space-cadet-web/ (Chris approved). The repo stays public.

## 1. Where things stand

| Repo | What it is | Verdict |
|---|---|---|
| `cartiercode/SpaceCadetPinball` | Fork of k4zmu2a (MIT). Public. Identical to upstream master (`cb9b7b8`, 2024-08-21). | Native engine only. **No Emscripten support.** |
| `cartiercode/open-cadet` | Fork of andrewnakas/open-cadet. Public. 1 commit (`4ae332b`, 2026-08-14). PINBALL.DAT + 47 WAV + CC0 + NOTICE. | CC0 recreation. See section 2. |
| `cartiercode/space-cadet-web` | Public. `main` is a placeholder shell (index.html, README, TELEGRAM.md). | `wasm-mvp` now boots the game. |
| `r3m00n/SpaceCadetPinball` | Public. **Prebuilt output only, no source**, no license file. | Byte-identical (.js/.wasm/.data, sha256) to `alula/SpaceCadetPinball` gh-pages. Its `.data` bundles **Microsoft's** files. **Do not ship it.** |
| `alula/SpaceCadetPinball` (upstream of the port) | Emscripten port from 2021, based on an engine from 2021. | Builds, but wraps the game in a fake Windows XP window. |
| `max31000/SpaceCadetPinball` branch `bliss-web` | Emscripten port from Oct 2026 on current upstream 2.1.x (MIT). ES-module factory, host API (`bliss_new_game`, pause, high scores), IDBFS persistence, audio resume on first gesture, no window chrome. | **Chosen engine for the MVP.** |

**Local build result (M0 done):** the `bliss-web` port (commit `9be2cde`) was built with emsdk **6.0.10** and the open-cadet assets preloaded (`-DPINBALL_WEB_PRELOAD_DIR`). It boots locally in headless Chrome on desktop, mobile portrait and mobile landscape. Output: `game/SpaceCadetPinball.{js,wasm,data}` = 188 KB + 1.77 MB + 1.43 MB, about **1.5 MB gzipped** in total.
Gotchas found:
- emsdk 7.x fails to compile `bliss-web` (a `std::reference_wrapper` error). Pin **6.0.10**.
- alula's CMake uses `-s DEMANGLE_SUPPORT=1`, which emsdk 7 removed. The alula build works once that flag is deleted, but we don't need alula.
- The engine uppercases sound filenames. open-cadet files are lowercase. `bliss-web` matches names case-insensitively, and preloading sidesteps the issue anyway.
- `bliss-web` defaults to language `ru_xp` (Russian XP strings). The on-screen text in our renders was English. Check on a device. `bliss_set_language('en')` restarts the game instance.
- open-cadet ships no music (no PINBALL.MID/OGG), so there is no background music. That's fine for the MVP.

## 2. Licensing verdict

- **Engine:** MIT (k4zmu2a, "Copyright (c) 2020-2021 Andrey Muzychenko"). The `bliss-web` port keeps that LICENSE. Redistribution is OK if the MIT notice is kept. Copied to `licenses/ENGINE-MIT.txt`.
- **open-cadet assets: a genuine recreation, not Microsoft's files.** Evidence:
  - It has its own `CC0-LICENSE.txt` and `NOTICE.md`. These say the bitmaps, palette, all 47 sounds (synthesised with numpy) and the text strings are original. They also say the container structure, geometry coordinates, physics constants and sound filenames were reused as "facts" for interoperability.
  - Our byte comparison against the Microsoft files extracted from r3m00n/alula's `.data`: PINBALL.DAT differs (sha256 `3945713a…` vs `42defd5d…`; about 768k differing bytes). open-cadet's DAT contains the string "Open Cadet - CC0 public-domain table data", and the Microsoft DAT contains "3D-Pinball: Copyright 1994, Cinematronics".
  - All 41 sounds that exist in both sets differ. open-cadet's WAVs are 16-bit/22.05 kHz; the Microsoft ones are 8-bit/11.025 kHz. open-cadet has 6 sound files the Microsoft set lacks.
  - Caveat: the repo is a single commit with no generator scripts, so the provenance rests on the author's statement. Reused geometry and physics follow the Wine/ReactOS interoperability argument, which is reasonable but not a legal opinion. Residual risk is low but not zero. "Space Cadet" is a trademark, so keep the "not affiliated" line.
- **r3m00n / alula prebuilt `.data`:** contains Microsoft's PINBALL.DAT, PINBALL.MID, sounds, FONT.DAT and wavemix.inf (strings include "Microsoft Plus!" and "Donald S. Griffin - Computer Music Consulting"). **Never publish these.**
- **Safe to publish publicly:** the MIT engine build, plus open-cadet's DAT and WAVs (what is on `wasm-mvp`), with both license files and the not-affiliated notice.
- **Not safe:** anything containing r3m00n/alula `.data`, or Microsoft assets fetched from elsewhere.
- Note: `cartiercode/space-cadet-web` is already **public**, so the `wasm-mvp` branch is public too.

## 3. MVP definition (smallest shippable)

One static page, `index.html`, that:
- boots the WASM build fullscreen and scales it to fit while keeping the aspect ratio (600x416 table);
- has touch controls: left and right flipper zones, a plunger (hold to pull, release to launch), tilt/nudge, and a New Game button;
- works with a keyboard on desktop (Z / /, Space, X . Up, F2);
- inside Telegram calls `ready()`, `expand()` and `disableVerticalSwipes()`, respects safe areas, and unlocks audio on the first tap;
- has no backend, no leaderboard and no payments.

**Out of scope (later):** leaderboards (Telegram CloudStorage or a backend), score sharing (`shareMessage`/inline), haptics (`HapticFeedback`), Telegram Stars, accounts, music track, PWA/offline, landscape-only mode, custom tables.

## 4. Milestones

| # | Milestone | Done when |
|---|---|---|
| **M0** | Local WASM boot with CC0 assets | **Done.** Build committed on `wasm-mvp`; loads locally on desktop and mobile viewports with no console errors (only a favicon 404). |
| **M1** | Touch controls and portrait layout | **Done (Dec 10).** Left/right flippers by multi-touch, hold-to-pull plunger launches the ball, nudge L/U/R, New Game, Pause all verified with CDP `Input.dispatchTouchEvent` on portrait phone, landscape phone and desktop (keyboard). Portrait uses the **crop** layout (see section 5), not rotation. English UI confirmed. |
| **M2** | Telegram shell integration | **Code done (Dec 10), pending real-device check.** Inside Telegram only: `ready()`, `expand()`, `disableVerticalSwipes()` (7.7+), closing confirmation while a game is active (6.2+), device + content safe-area insets via CSS vars and events, BackButton (pauses a running game, otherwise closes), pause on `visibilitychange` and Telegram `deactivated`, iOS audio unlock on first gesture (resume + silent buffer), black header/background/bottom-bar colors, light haptics on flipper press with a toggle. Verified with a mock `Telegram.WebApp` in headless Chrome (`tests/telegram_mock.py`); plain web unaffected. |
| **M3** | GitHub Pages deploy | **Live (Dec 10).** Deploy-from-branch source: `wasm-mvp`, root, with `.nojekyll`. https://cartiercode.github.io/space-cadet-web/ returns 200 over HTTPS; `.wasm` served as `application/wasm`; the game boots on desktop and portrait in headless Chrome with no failed requests. No Actions workflow needed. |
| **M4** | BotFather + Mini App link + device smoke test | **Next.** Chris creates the bot and sets the Mini App URL (see `TELEGRAM.md`). The QA matrix in section 6 and the real-Telegram M2 checks run on iOS Telegram, Android Telegram and desktop Telegram. |

## 5. Technical choices

- **Engine:** `cartiercode/SpaceCadetPinball` branch `web-touch` (MIT) = `max31000/bliss-web@9be2cde` + our input change (`f8dc918`), built with emsdk 6.0.10. Credits for k4zmu2a, alula and max31000 are in `CREDITS-WEB.md` and `licenses/ENGINE-CREDITS.md`. `master` is untouched.
- **Assets:** **preload** (`--preload-file …@/data`) into `SpaceCadetPinball.data`. That means one request, no file-list maintenance, and no case issues. The alternative, fetching files individually (as in the port's host-test page), needs the full Microsoft sound list plus tahoma.ttf and 404s on open-cadet's 47-sound set.
- **Threads / headers:** no pthreads, so no SharedArrayBuffer and **no COOP/COEP headers**. This works on GitHub Pages.
- **Audio:** browsers block audio until a user gesture. `bliss-web`'s pre.js resumes the SDL AudioContext on the first keydown, pointerdown or touchstart. Verify on iOS.
- **Input bridge (done):** synthetic DOM key/mouse events do not reach the game, so the engine now exports `bliss_input(action, down)` (0 left flipper, 1 right flipper, 2 plunger, 3/4/5 nudge left/right/up) via a new `pb::ApplyBinding`. The build also sets `SDL_HINT_TOUCH_MOUSE_EVENTS=0`, so touches never become left-flipper clicks. The page uses pointer events (one entry per finger), so both flippers and the plunger work at the same time. Desktop mouse and keyboard keep the engines own controls.
- **Orientation (changed from the first plan):** rotating the canvas 90 degrees was rejected. The 600x416 canvas is a landscape window that already holds an upright playfield (about 350x416) beside the score panel, so rotating would lay the table on its side (ball running sideways, flippers on one edge). Instead, portrait phones crop the canvas to the playfield and scale it to the screen width (about 456 px tall on a 390x844 phone, about 54% of the height), and the score panel is mirrored into a small 2D canvas below it (needs `preserveDrawingBuffer`, set by wrapping `canvas.getContext`). Landscape phones and desktop show the whole canvas; touch controls sit in the side margins.
- **Persistence:** `bliss-web` mounts IDBFS at `/libsdl` and saves options and high scores to IndexedDB (flushed on `pagehide`). Nothing to build for the MVP. Telegram WebViews keep IndexedDB per origin.
- **Size:** about 3.4 MB raw, about 1.5 MB gzipped (GitHub Pages gzips). Acceptable on mobile.

## 6. Checklists

### Integration
- [x] WASM built with open-cadet assets preloaded (M0)
- [x] `index.html` boots `game/` with relative URLs (works under `/space-cadet-web/`)
- [x] Telegram script loaded; `ready()`/`expand()` only when `platform !== 'unknown'`
- [x] Input bridge export in the engine (`bliss_input`), touch zones (left, right, plunger, nudges) and New Game / Pause buttons
- [x] Suppress the touch-to-left-flipper behavior (SDL hint + `touchstart` preventDefault)
- [x] Portrait layout: crop to playfield + mirrored score panel (rotation rejected)
- [ ] Pause on hidden tab or Telegram minimize; BackButton
- [x] favicon (inline SVG)
- [ ] License files and not-affiliated notice in the footer or About (`licenses/` is committed)

### GitHub Pages (done, Dec 10, with Chris's approval)
- [x] Source = deploy from branch `wasm-mvp`, folder `/` (legacy build, no Actions workflow)
- [x] `.nojekyll` added
- [x] URL `https://cartiercode.github.io/space-cadet-web/` (project path `/space-cadet-web/`); asset URLs are relative, so they resolve under the base path
- [x] HTTPS enforced; `.wasm` served as `application/wasm`

### BotFather (Chris does all of these; the bot token never goes in the repo)
- [ ] `/newbot`, choose a name and a username ending in `bot`; store the token privately (not in git)
- [ ] Bot Settings, **Configure Mini App**, Enable, set the URL to the Pages URL (or `/newapp` to get a direct link `t.me/<bot>/<shortname>`)
- [ ] `/setmenubutton` to make the chat menu button open the Mini App
- [ ] Optional: description, icon and splash via BotFather; a short name for the direct link

### QA matrix
| Check | Desktop Chrome/Firefox/Safari | iOS Telegram | Android Telegram | Telegram Desktop |
|---|---|---|---|---|
| Loads and shows the table | | | | |
| Keyboard flippers/plunger | | n/a | n/a | |
| Touch left/right flipper, plunger, tilt | n/a | | | n/a |
| Sound after first tap | | | | |
| Portrait layout readable | n/a | | | n/a |
| Full height, no swipe-close, safe areas | n/a | | | |
| High score persists after reload | | | | |

## 7. Risks and open questions

1. Touch needed an engine change: done in M1 (`bliss_input`). Remaining: only emulated touch was tested; real iOS and Android devices are still to be checked in M2/M4.
2. **Licensing residual risk** on open-cadet's reused geometry and physics, plus the "Space Cadet" trademark. This is Chris's call before a public deploy.
3. **Repo is public.** `wasm-mvp` is already publicly visible.
4. Russian default language: the port defaults to `ru_xp`. The page switches to `en` once at startup (restarts the game instance; saved in IndexedDB). Verified: `language` is `en` and the UI text is English. The first load restarts the game once, which adds a short flash.
5. **Portrait playability.** The cropped table is smaller than a rotated one would be but plays upright. Thumb comfort and the mirrored score panel need a real-phone check. The score digits themselves have only been seen at 0 so far.
6. **Engine provenance.** `bliss-web` is a third-party fork. Vendor it (mirror the branch into a cartiercode repo) so the build is reproducible.
7. **Telegram WebView quirks:** iOS audio unlock, IndexedDB in Telegram's in-app browser, and safe-area values on older clients.

## 8. Next 3 actions

1. **Chris:** BotFather setup per `TELEGRAM.md` (M4), then open the Mini App on iPhone, Android and desktop Telegram and run the smoke-test list there.
2. **Builder:** fix anything the real-device check finds (safe areas, audio on iOS, back button behavior).
3. **Later:** leaderboards / score sharing / Stars are out of MVP scope.
