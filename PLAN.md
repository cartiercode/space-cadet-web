# Space Cadet Pinball: Web + Telegram Mini App MVP Plan

Status as of Thu Dec 10, 2026. Working branch: \`wasm-mvp\` in \`cartiercode/space-cadet-web\`. Nothing is deployed. GitHub Pages is not enabled.

## 1. Where things stand

| Repo | What it is | Verdict |
|---|---|---|
| \`cartiercode/SpaceCadetPinball\` | Fork of k4zmu2a (MIT). Public. Identical to upstream master (\`cb9b7b8\`, 2024-08-21). | Native engine only. **No Emscripten support.** |
| \`cartiercode/open-cadet\` | Fork of andrewnakas/open-cadet. Public. 1 commit (\`4ae332b\`, 2026-08-14). PINBALL.DAT + 47 WAV + CC0 + NOTICE. | CC0 recreation. See section 2. |
| \`cartiercode/space-cadet-web\` | Public. \`main\` is a placeholder shell (index.html, README, TELEGRAM.md). | \`wasm-mvp\` now boots the game. |
| \`r3m00n/SpaceCadetPinball\` | Public. **Prebuilt output only, no source**, no license file. | Byte-identical (.js/.wasm/.data, sha256) to \`alula/SpaceCadetPinball\` gh-pages. Its \`.data\` bundles **Microsoft's** files. **Do not ship it.** |
| \`alula/SpaceCadetPinball\` (upstream of the port) | Emscripten port from 2021, based on an engine from 2021. | Builds, but wraps the game in a fake Windows XP window. |
| \`max31000/SpaceCadetPinball\` branch \`bliss-web\` | Emscripten port from Oct 2026 on current upstream 2.1.x (MIT). ES-module factory, host API (\`bliss_new_game\`, pause, high scores), IDBFS persistence, audio resume on first gesture, no window chrome. | **Chosen engine for the MVP.** |

**Local build result (M0 done):** the \`bliss-web\` port (commit \`9be2cde\`) was built with emsdk **6.0.10** and the open-cadet assets preloaded (\`-DPINBALL_WEB_PRELOAD_DIR\`). It boots locally in headless Chrome on desktop, mobile portrait and mobile landscape. Output: \`game/SpaceCadetPinball.{js,wasm,data}\` = 188 KB + 1.77 MB + 1.43 MB, about **1.5 MB gzipped** in total.
Gotchas found:
- emsdk 7.x fails to compile \`bliss-web\` (a \`std::reference_wrapper\` error). Pin **6.0.10**.
- alula's CMake uses \`-s DEMANGLE_SUPPORT=1\`, which emsdk 7 removed. The alula build works once that flag is deleted, but we don't need alula.
- The engine uppercases sound filenames. open-cadet files are lowercase. \`bliss-web\` matches names case-insensitively, and preloading sidesteps the issue anyway.
- \`bliss-web\` defaults to language \`ru_xp\` (Russian XP strings). The on-screen text in our renders was English. Check on a device. \`bliss_set_language('en')\` restarts the game instance.
- open-cadet ships no music (no PINBALL.MID/OGG), so there is no background music. That's fine for the MVP.

## 2. Licensing verdict

- **Engine:** MIT (k4zmu2a, "Copyright (c) 2020-2021 Andrey Muzychenko"). The \`bliss-web\` port keeps that LICENSE. Redistribution is OK if the MIT notice is kept. Copied to \`licenses/ENGINE-MIT.txt\`.
- **open-cadet assets: a genuine recreation, not Microsoft's files.** Evidence:
  - It has its own \`CC0-LICENSE.txt\` and \`NOTICE.md\`. These say the bitmaps, palette, all 47 sounds (synthesised with numpy) and the text strings are original. They also say the container structure, geometry coordinates, physics constants and sound filenames were reused as "facts" for interoperability.
  - Our byte comparison against the Microsoft files extracted from r3m00n/alula's \`.data\`: PINBALL.DAT differs (sha256 \`3945713a…\` vs \`42defd5d…\`; about 768k differing bytes). open-cadet's DAT contains the string "Open Cadet - CC0 public-domain table data", and the Microsoft DAT contains "3D-Pinball: Copyright 1994, Cinematronics".
  - All 41 sounds that exist in both sets differ. open-cadet's WAVs are 16-bit/22.05 kHz; the Microsoft ones are 8-bit/11.025 kHz. open-cadet has 6 sound files the Microsoft set lacks.
  - Caveat: the repo is a single commit with no generator scripts, so the provenance rests on the author's statement. Reused geometry and physics follow the Wine/ReactOS interoperability argument, which is reasonable but not a legal opinion. Residual risk is low but not zero. "Space Cadet" is a trademark, so keep the "not affiliated" line.
- **r3m00n / alula prebuilt \`.data\`:** contains Microsoft's PINBALL.DAT, PINBALL.MID, sounds, FONT.DAT and wavemix.inf (strings include "Microsoft Plus!" and "Donald S. Griffin - Computer Music Consulting"). **Never publish these.**
- **Safe to publish publicly:** the MIT engine build, plus open-cadet's DAT and WAVs (what is on \`wasm-mvp\`), with both license files and the not-affiliated notice.
- **Not safe:** anything containing r3m00n/alula \`.data\`, or Microsoft assets fetched from elsewhere.
- Note: \`cartiercode/space-cadet-web\` is already **public**, so the \`wasm-mvp\` branch is public too.

## 3. MVP definition (smallest shippable)

One static page, \`index.html\`, that:
- boots the WASM build fullscreen and scales it to fit while keeping the aspect ratio (600x416 table);
- has touch controls: left and right flipper zones, a plunger (hold to pull, release to launch), tilt/nudge, and a New Game button;
- works with a keyboard on desktop (Z / /, Space, X . Up, F2);
- inside Telegram calls \`ready()\`, \`expand()\` and \`disableVerticalSwipes()\`, respects safe areas, and unlocks audio on the first tap;
- has no backend, no leaderboard and no payments.

**Out of scope (later):** leaderboards (Telegram CloudStorage or a backend), score sharing (\`shareMessage\`/inline), haptics (\`HapticFeedback\`), Telegram Stars, accounts, music track, PWA/offline, landscape-only mode, custom tables.

## 4. Milestones

| # | Milestone | Done when |
|---|---|---|
| **M0** | Local WASM boot with CC0 assets | **Done.** Build committed on \`wasm-mvp\`; loads locally on desktop and mobile viewports with no console errors (only a favicon 404). |
| **M1** | Touch controls and portrait layout | On a phone-sized touch viewport: left zone = left flipper, right zone = right flipper, plunger hold/release launches, tilt works, New Game works. Portrait uses at least 60% of the screen height (rotated layout). |
| **M2** | Telegram shell integration | Opened via a Telegram test link: expands to full height, no swipe-down close during play, content is clear of Telegram's header and safe areas, sound plays after the first tap, BackButton pauses or exits cleanly, and the game pauses on \`visibilitychange\`. |
| **M3** | GitHub Pages deploy (Actions) | **Gated on Chris's approval and on accepting the licensing verdict in section 2.** \`https://cartiercode.github.io/space-cadet-web/\` serves the game over HTTPS with correct MIME types (\`application/wasm\`). |
| **M4** | BotFather + Mini App link + device smoke test | Chris creates the bot and sets the Mini App URL. The QA matrix in section 6 passes on iOS Telegram, Android Telegram and desktop Telegram. |

## 5. Technical choices

- **Engine:** \`max31000/SpaceCadetPinball@bliss-web\` (MIT), pinned to \`9be2cde\`, built with emsdk 6.0.10. Keep a small patch branch in a cartiercode fork for the input bridge below.
- **Assets:** **preload** (\`--preload-file …@/data\`) into \`SpaceCadetPinball.data\`. That means one request, no file-list maintenance, and no case issues. The alternative, fetching files individually (as in the port's host-test page), needs the full Microsoft sound list plus tahoma.ttf and 404s on open-cadet's 47-sound set.
- **Threads / headers:** no pthreads, so no SharedArrayBuffer and **no COOP/COEP headers**. This works on GitHub Pages.
- **Audio:** browsers block audio until a user gesture. \`bliss-web\`'s pre.js resumes the SDL AudioContext on the first keydown, pointerdown or touchstart. Verify on iOS.
- **Input bridge (key M1 task):** tested locally, **synthetic DOM \`KeyboardEvent\`/\`MouseEvent\` do not reach the game**, so JS-only touch zones can't drive the right flipper or plunger. Real touch on the canvas acts as a left click, which is the **left flipper everywhere**. Fix: add one export to \`web_api.cpp\`, e.g. \`bliss_input(int action, int down)\` with actions leftFlipper/rightFlipper/plunger/tiltL/tiltR/tiltUp, calling \`pb::keydown\`/\`pb::keyup\`. The touch zones call it. Also stop canvas touches from becoming left-flipper clicks (an overlay with \`pointer-events\` capture, or an engine flag).
- **Orientation:** the table plus score panel is landscape (600x416). In phone portrait it uses only about 32% of the height. Rotating the canvas 90° with CSS raises that to about 67%. Use the rotated layout in portrait, with zone positions mapped to match. Landscape phones and desktop stay unrotated.
- **Persistence:** \`bliss-web\` mounts IDBFS at \`/libsdl\` and saves options and high scores to IndexedDB (flushed on \`pagehide\`). Nothing to build for the MVP. Telegram WebViews keep IndexedDB per origin.
- **Size:** about 3.4 MB raw, about 1.5 MB gzipped (GitHub Pages gzips). Acceptable on mobile.

## 6. Checklists

### Integration
- [x] WASM built with open-cadet assets preloaded (M0)
- [x] \`index.html\` boots \`game/\` with relative URLs (works under \`/space-cadet-web/\`)
- [x] Telegram script loaded; \`ready()\`/\`expand()\` only when \`platform !== 'unknown'\`
- [ ] Input bridge export in the engine, then wire the touch zones (left, right, plunger, tilt) and a New Game button (\`bliss_new_game\`)
- [ ] Suppress the touch-to-left-flipper behavior on the canvas
- [ ] Portrait rotated layout
- [ ] Pause on hidden tab or Telegram minimize; BackButton
- [ ] favicon (removes the 404)
- [ ] License files and not-affiliated notice in the footer or About (\`licenses/\` is committed)

### GitHub Pages (Chris approves before enabling)
- [ ] Add \`.github/workflows/pages.yml\`: \`actions/checkout\`, \`upload-pages-artifact\` (path \`.\`, excluding docs if wanted), \`deploy-pages\`; trigger \`workflow_dispatch\` only, so nothing deploys by surprise
- [ ] Turn off failure notifications if the workflow emails Chris (standing preference)
- [ ] Settings, Pages, Source = **GitHub Actions** (Chris)
- [ ] URL is \`https://cartiercode.github.io/space-cadet-web/\` (project path \`/space-cadet-web/\`); all asset URLs stay relative
- [ ] HTTPS is automatic; confirm the \`.wasm\` MIME type is \`application/wasm\`

### BotFather (Chris does all of these; the bot token never goes in the repo)
- [ ] \`/newbot\`, choose a name and a username ending in \`bot\`; store the token privately (not in git)
- [ ] Bot Settings, **Configure Mini App**, Enable, set the URL to the Pages URL (or \`/newapp\` to get a direct link \`t.me/<bot>/<shortname>\`)
- [ ] \`/setmenubutton\` to make the chat menu button open the Mini App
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

1. **Touch needs an engine change.** Synthetic events don't work (tested), so the input bridge export is required for right flipper, plunger and tilt.
2. **Licensing residual risk** on open-cadet's reused geometry and physics, plus the "Space Cadet" trademark. This is Chris's call before a public deploy.
3. **Repo is public.** \`wasm-mvp\` is already publicly visible.
4. **Russian default language** (\`ru_xp\`) in \`bliss-web\`. Check whether any UI text appears in Russian on devices.
5. **Portrait playability.** Even rotated, the score panel takes space. Decide whether to accept it or hide the panel later (engine change).
6. **Engine provenance.** \`bliss-web\` is a third-party fork. Vendor it (mirror the branch into a cartiercode repo) so the build is reproducible.
7. **Telegram WebView quirks:** iOS audio unlock, IndexedDB in Telegram's in-app browser, and safe-area values on older clients.

## 8. Next 3 actions

1. **Builder:** add the \`bliss_input\` export to the \`bliss-web\` engine, rebuild with emsdk 6.0.10, and wire the touch zones plus New Game on \`wasm-mvp\` (M1).
2. **Chris:** accept or reject the licensing verdict (section 2) for a public Pages deploy, and decide whether public is OK for this repo.
3. **Chris (after M2):** approve enabling GitHub Pages via Actions; then do the BotFather steps (M4).
