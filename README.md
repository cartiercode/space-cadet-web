# Space Cadet Pinball — Web + Telegram Mini App

Fully legal web build of the classic Windows Space Cadet pinball using:
- Engine: https://github.com/cartiercode/SpaceCadetPinball (fork of k4zmu2a / alula Emscripten port)
- Assets: https://github.com/cartiercode/open-cadet (CC0 public-domain sounds + PINBALL.DAT)

## Website (GitHub Pages)
1. Build the Emscripten target from the engine fork (or use a pre-built WASM).
2. Copy the generated `SpaceCadetPinball.html`, `.js`, `.wasm`, `.data` into this repo.
3. Place the open-cadet `PINBALL.DAT` and all `sound*.wav` where the data file expects them.
4. Enable GitHub Pages: Settings → Pages → Deploy from branch → `main` / root.
5. Site will be live at `https://cartiercode.github.io/space-cadet-web/`

## Telegram Mini App
1. Host the site on HTTPS (GitHub Pages is fine).
2. Create a bot with @BotFather.
3. Use `/newgame` or set the Mini App URL to your Pages URL.
4. The included `index.html` already loads `telegram-web-app.js` and calls `Telegram.WebApp.ready()` + `expand()`.
5. Optional: wire high scores via `TelegramGameProxy.shareScore()` or the WebApp API.

## Controls
- Left flipper: Z or left mouse / touch
- Right flipper: / or right mouse / touch
- Plunger: Space

Touch buttons are stubbed in `index.html` for mobile.

## Status
Placeholder shell is ready. Next step is to drop in the compiled WASM build + CC0 assets.
