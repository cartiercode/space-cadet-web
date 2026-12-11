"""M2 check: run index.html with a mock Telegram.WebApp and with the real SDK outside Telegram.
Usage: python3 tests/telegram_mock.py [base_url]   (default http://127.0.0.1:8770/)"""
import asyncio, json, sys
from playwright.async_api import async_playwright

BASE = sys.argv[1] if len(sys.argv) > 1 else 'http://127.0.0.1:8770/'
OUT = '/workspace/space-cadet/screenshots-keep/'

MOCK = r"""
(() => {
  const log = [];
  const handlers = {};
  const cmp = (a, b) => { const A=a.split('.').map(Number), B=b.split('.').map(Number); for (let i=0;i<Math.max(A.length,B.length);i++){const x=A[i]||0,y=B[i]||0; if(x!==y) return x-y;} return 0; };
  const W = {
    platform: 'ios', version: '8.0', isActive: true,
    safeAreaInset: {top: 47, bottom: 34, left: 0, right: 0},
    contentSafeAreaInset: {top: 46, bottom: 0, left: 0, right: 0},
    isVersionAtLeast: (v) => cmp('8.0', v) >= 0,
    ready: () => log.push('ready'), expand: () => log.push('expand'), close: () => log.push('close'),
    disableVerticalSwipes: () => log.push('disableVerticalSwipes'),
    enableClosingConfirmation: () => log.push('enableClosingConfirmation'),
    disableClosingConfirmation: () => log.push('disableClosingConfirmation'),
    setHeaderColor: (c) => log.push('setHeaderColor ' + c), setBackgroundColor: (c) => log.push('setBackgroundColor ' + c),
    setBottomBarColor: (c) => log.push('setBottomBarColor ' + c),
    BackButton: { visible: false, cb: null, show() { this.visible = true; log.push('BackButton.show'); }, hide() { this.visible = false; }, onClick(cb) { this.cb = cb; }, offClick() {} },
    HapticFeedback: { impactOccurred: (s) => log.push('haptic ' + s) },
    onEvent: (e, cb) => { (handlers[e] ||= []).push(cb); }, offEvent: () => {},
  };
  window.Telegram = { WebApp: W };
  window.__tg = { log, emit: (e) => (handlers[e] || []).forEach((cb) => cb()), back: () => W.BackButton.cb && W.BackButton.cb(), W };
})();
"""

async def tap(cdp, pg, x, y):
    await cdp.send('Input.dispatchTouchEvent', {'type': 'touchStart', 'touchPoints': [{'x': x, 'y': y, 'id': 1}]})
    await pg.wait_for_timeout(80)
    await cdp.send('Input.dispatchTouchEvent', {'type': 'touchEnd', 'touchPoints': []})
    await pg.wait_for_timeout(300)

async def center(pg, sel):
    r = await pg.locator(sel).bounding_box()
    return r['x'] + r['width'] / 2, r['y'] + r['height'] / 2

async def state(pg):
    return await pg.evaluate("() => ({paused: window.pinball._bliss_is_paused(), lang: JSON.parse(window.pinball.UTF8ToString(window.pinball._bliss_get_options())).language, audio: window.pinball.SDL2 && window.pinball.SDL2.audioContext ? window.pinball.SDL2.audioContext.state : null})")

async def main():
    results = []
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--use-gl=swiftshader', '--enable-unsafe-swiftshader'])
        # ---- inside (mock) Telegram ----
        ctx = await b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=2, is_mobile=True, has_touch=True)
        await ctx.route('https://telegram.org/js/telegram-web-app.js', lambda route: route.fulfill(status=200, content_type='application/javascript', body=MOCK))
        pg = await ctx.new_page()
        errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
        await pg.goto(BASE + 'index.html'); await pg.wait_for_timeout(8000)
        log = lambda: pg.evaluate("() => window.__tg.log.slice()")
        L = await log()
        results.append(('startup calls', L))
        geo = await pg.evaluate("() => { const a=document.getElementById('app').getBoundingClientRect(); return {appTop:a.top, appBottom:innerHeight-a.bottom, cls:document.body.className, hapticBtnVisible: !document.getElementById('bHaptic').hidden}; }")
        results.append(('layout insets (expect top 93 = 47+46, bottom 34)', geo))
        cdp = await ctx.new_cdp_session(pg)
        results.append(('before first touch', await state(pg)))
        await tap(cdp, pg, *(await center(pg, '#bNew')))
        await pg.wait_for_timeout(1000)
        L = await log()
        results.append(('after New Game: closing confirmation', [x for x in L if 'Closing' in x]))
        results.append(('after first touch', await state(pg)))
        # flipper touch -> haptic
        await tap(cdp, pg, 80, 810)
        results.append(('after left flipper tap: haptics', [x for x in await log() if x.startswith('haptic')]))
        # haptics toggle off
        await tap(cdp, pg, *(await center(pg, '#bHaptic')))
        await tap(cdp, pg, 310, 810)
        results.append(('after toggle off + right flipper: haptics', [x for x in await log() if x.startswith('haptic')], await pg.evaluate("() => document.getElementById('bHaptic').textContent")))
        # back button pauses
        await pg.evaluate("() => window.__tg.back()")
        await pg.wait_for_timeout(300)
        results.append(('after BackButton press 1', await state(pg), (await log())[-2:]))
        await pg.screenshot(path=OUT + 'm2-telegram-mock-portrait-paused.png')
        # back again closes
        await pg.evaluate("() => window.__tg.back()")
        results.append(('after BackButton press 2', [x for x in await log() if x == 'close']))
        # resume, then Telegram deactivates
        await tap(cdp, pg, *(await center(pg, '#bPause')))
        await pg.wait_for_timeout(300)
        results.append(('after Resume', await state(pg), (await log())[-1]))
        await pg.evaluate("() => window.__tg.emit('deactivated')")
        await pg.wait_for_timeout(300)
        results.append(('after Telegram deactivated', await state(pg), (await log())[-1]))
        results.append(('page errors', errs))
        await ctx.close()

        # ---- plain web (real SDK, not in Telegram) ----
        ctx = await b.new_context(viewport={'width': 1280, 'height': 800})
        pg = await ctx.new_page()
        errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
        await pg.goto(BASE + 'index.html'); await pg.wait_for_timeout(8000)
        web = await pg.evaluate("() => ({platform: Telegram.WebApp.platform, cls: document.body.className, hapticBtnHidden: document.getElementById('bHaptic').hidden, appTop: document.getElementById('app').getBoundingClientRect().top})")
        await pg.mouse.click(*(await center(pg, '#bNew'))); await pg.wait_for_timeout(800)
        web.update(await state(pg))
        web['errors'] = errs
        results.append(('plain web', web))
        await pg.screenshot(path=OUT + 'm2-plain-web-desktop.png')
        await b.close()
    for r in results:
        print(json.dumps(r))

asyncio.run(main())
