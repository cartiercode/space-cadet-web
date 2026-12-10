import asyncio, json
from playwright.async_api import async_playwright
from PIL import Image, ImageChops
import numpy as np
OUT='/workspace/space-cadet/shots/m1/'
def diff(a,b,box):
    A=Image.open(a).convert('L').crop(box); B=Image.open(b).convert('L').crop(box)
    return int((np.array(ImageChops.difference(A,B))>40).sum())
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--use-gl=swiftshader','--enable-unsafe-swiftshader'])
        pg = await b.new_page(viewport={'width':1280,'height':800})
        errs=[]
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto('http://127.0.0.1:8770/index.html'); await pg.wait_for_timeout(7000)
        info = await pg.evaluate("""() => { const r=id=>{const e=document.getElementById(id).getBoundingClientRect(); return [e.left,e.top,e.width,e.height]}; const M=window.pinball; return {view:r('view'),bNew:r('bNew'),bPause:r('bPause'),lang:JSON.parse(M.UTF8ToString(M._bliss_get_options())).language, touchUI:getComputedStyle(document.getElementById('touch')).display}; }""")
        print('desktop', json.dumps(info))
        c=lambda r:(r[0]+r[2]/2,r[1]+r[3]/2)
        await pg.mouse.click(*c(info['bNew'])); await pg.wait_for_timeout(1500)
        await pg.screenshot(path=OUT+'desktop-1-newgame.png')
        vx,vy,vw,vh=info['view']
        px=vx+vw*(5/600); pw=vw*(350/600)
        FL=(int(px+pw*0.34), int(vy+vh*0.90), int(px+pw*0.48), int(vy+vh*0.99))
        FR=(int(px+pw*0.54), int(vy+vh*0.90), int(px+pw*0.70), int(vy+vh*0.99))
        await pg.keyboard.down('z'); await pg.wait_for_timeout(500); await pg.screenshot(path=OUT+'desktop-2-key-z.png'); await pg.keyboard.up('z'); await pg.wait_for_timeout(400)
        await pg.keyboard.down('/'); await pg.wait_for_timeout(500); await pg.screenshot(path=OUT+'desktop-3-key-slash.png'); await pg.keyboard.up('/'); await pg.wait_for_timeout(400)
        await pg.keyboard.down('Space'); await pg.wait_for_timeout(1300); await pg.screenshot(path=OUT+'desktop-4-space-held.png'); await pg.keyboard.up('Space')
        await pg.wait_for_timeout(1200); await pg.screenshot(path=OUT+'desktop-5-launched.png')
        base=OUT+'desktop-1-newgame.png'
        print('desktop key z : left', diff(base,OUT+'desktop-2-key-z.png',FL),'right',diff(base,OUT+'desktop-2-key-z.png',FR))
        print('desktop key / : left', diff(base,OUT+'desktop-3-key-slash.png',FL),'right',diff(base,OUT+'desktop-3-key-slash.png',FR))
        lane=(int(px+pw*0.85), int(vy+vh*0.4), int(px+pw), int(vy+vh))
        print('desktop plunger lane diff held:', diff(base,OUT+'desktop-4-space-held.png',lane))
        await pg.mouse.click(*c(info['bPause'])); await pg.wait_for_timeout(300)
        print('desktop pause', await pg.evaluate("() => [window.pinball._bliss_is_paused(), document.getElementById('bPause').textContent]"))
        await pg.mouse.click(*c(info['bPause'])); await pg.wait_for_timeout(300)
        print('desktop errors', errs)
        await b.close()
asyncio.run(main())
