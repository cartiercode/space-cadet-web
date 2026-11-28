# Telegram Mini App Setup

## 1. Create the bot
1. Open Telegram and talk to [@BotFather](https://t.me/BotFather).
2. Send `/newbot`.
3. Choose a display name (e.g. `Space Cadet Pinball`).
4. Choose a username (must end in `bot`, e.g. `SpaceCadetPinballBot`).
5. Copy the **bot token** (keep it secret).

## 2. Set the Mini App / Web App URL
After the site is live on GitHub Pages (`https://cartiercode.github.io/space-cadet-web/`):

```
/newgame
```
(or for Mini Apps)
```
/setmenubutton
```
Then set the URL to your Pages address.

Alternatively use:
```
/setwebapp
```

## 3. Optional high-score sharing
The game page already includes:
```html
<script src="https://telegram.org/js/telegram-web-app.js"></script>
```
You can also add:
```html
<script src="https://telegram.org/js/games.js"></script>
```
and call `TelegramGameProxy.shareScore()` when the player finishes a game.

## 4. Test
- Open the bot in Telegram.
- Tap the menu / Play button.
- The page should open fullscreen inside Telegram with user identity available via `Telegram.WebApp.initData`.

## Notes
- Site must be HTTPS (GitHub Pages is fine).
- Mobile touch controls are stubbed in `index.html` — wire them to the WASM input once the build is integrated.
