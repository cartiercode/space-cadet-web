# Telegram Mini App setup (BotFather checklist for Chris)

Live game URL (GitHub Pages, served from the `wasm-mvp` branch):
**https://cartiercode.github.io/space-cadet-web/**

Chris does every BotFather step. The bot token is only needed if a backend is added later (none is needed for the MVP). **Never commit the token or paste it into the repo.**

## 1. Create the bot
1. Open [@BotFather](https://t.me/BotFather) in Telegram and send `/newbot`.
2. Enter a display name, e.g. `Space Cadet Pinball`.
3. Enter a username ending in `bot`, e.g. `SpaceCadetPinballBot`.
4. BotFather replies with a token. Keep it private (password manager). It is not needed to launch the Mini App.

## 2. Point the bot at the Mini App (pick one or both)
**A. Menu button in the bot chat (simplest)**
1. Send `/setmenubutton` (or `/mybots` → your bot → **Bot Settings** → **Menu Button**).
2. Pick the bot, enter the URL `https://cartiercode.github.io/space-cadet-web/`, then a button title such as `Play`.

**B. Main Mini App (profile "Launch app" button + direct link)**
1. `/mybots` → your bot → **Bot Settings** → **Configure Mini App** (Main Mini App) → enable it and set the URL `https://cartiercode.github.io/space-cadet-web/`.
2. Direct link: `https://t.me/<botusername>?startapp`
3. Optional: **Configure Splash Screen** (icon and colors) in the same menu.

**C. Named direct-link app (optional)**
- `/newapp` lets you add a named Mini App with its own short name, giving a link like `https://t.me/<botusername>/<shortname>`. Use the same Pages URL.

The current docs are at https://core.telegram.org/bots/webapps (sections "Menu Button", "Main Mini App", "Direct Link Mini Apps"). BotFather menu labels can change slightly.

## 3. Smoke test (M4)
- Open the bot chat, tap the menu button (or the profile **Launch app** button, or the direct link).
- Check on iOS Telegram, Android Telegram and Telegram Desktop:
  - the table shows and fits below Telegram's header; nothing is hidden behind notches;
  - swiping down on the table does not close the Mini App;
  - New Game, flippers, plunger and nudges work; sound starts after the first tap;
  - the Back button pauses a running game; pressing it again closes the Mini App;
  - closing is confirmed while a game is running;
  - minimizing Telegram pauses the game;
  - the "Vibrate" toggle works on phones.

## Notes
- The page loads `https://telegram.org/js/telegram-web-app.js`. Telegram features only activate inside Telegram (`platform !== 'unknown'`); the plain website is unaffected.
- No backend, leaderboard or payments in the MVP.
