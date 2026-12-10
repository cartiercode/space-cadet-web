import asyncio, sys, json
from playwright.async_api import async_playwright
from PIL import Image, ImageChops
import numpy as np
OUT='/workspace/space-cadet/shots/m1/'
URL='http://127.0.0.1:8770/index.html'

def diff(a,b,box=None):
    A=Image.open(a).convert('L'); B=Image.open(b).convert('L')
    if box: A=A.crop(box); B=B.crop(box)
    return int((np.array(ImageChops.difference(A,B))>40).sum())

async def run(name, kw, touch=True):
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--use-gl=swiftshader','--enable-unsafe-swiftshader','--autoplay-policy=no-user-gesture-required'])
        ctx = await b.new_context(**kw)
        pg = await ctx.new_page()
        logs=[]
        pg.on('console', lambda m: logs.append(m.text[:160]) if ('bliss' in m.text or 'rror' in m.text) and 'GL Driver' not in m.text else None)
        pg.on('pageerror', lambda e: logs.append('PAGEERROR '+str(e)))
        await pg.goto(URL); await pg.wait_for_timeout(7000)
        await pg.evaluate("""() => { window.__in=[]; const M=window.pinball; const o=M._bliss_input; M._bliss_input=(a,d)=>{ window.__in.push([a,d]); return o(a,d); }; }""")
        info = await pg.evaluate("""() => { const M=window.pinball; const o=JSON.parse(M.UTF8ToString(M._bliss_get_options())); const r=id=>{const e=document.getElementById(id).getBoundingClientRect(); return [e.left,e.top,e.width,e.height]}; return {lang:o.language, view:r('view'), hud:r('hud'), plunger:r('plunger'), bNew:r('bNew'), bPause:r('bPause'), padL:r('padL'), padR:r('padR'), vw:innerWidth, vh:innerHeight, portrait: document.getElementById('hud').style.display}; }""")
        print(name, json.dumps(info))
        cdp = await ctx.new_cdp_session(pg)
        async def touch_start(pts): await cdp.send('Input.dispatchTouchEvent', {'type':'touchStart','touchPoints':[{'x':x,'y':y,'id':i} for i,(x,y) in pts]})
        async def touch_end(): await cdp.send('Input.dispatchTouchEvent', {'type':'touchEnd','touchPoints':[]})
        async def touch_move(pts): await cdp.send('Input.dispatchTouchEvent', {'type':'touchMove','touchPoints':[{'x':x,'y':y,'id':i} for i,(x,y) in pts]})
        async def tap(x,y):
            await touch_start([(1,(x,y))]); await pg.wait_for_timeout(80); await touch_end(); await pg.wait_for_timeout(300)
        def center(r): return (r[0]+r[2]/2, r[1]+r[3]/2)
        await pg.screenshot(path=OUT+name+'-0-idle.png')
        # New Game by touch tap
        await tap(*center(info['bNew']))
        await pg.wait_for_timeout(1200)
        await pg.screenshot(path=OUT+name+'-1-newgame.png')
        vx,vy,vw_,vh_=info['view']
        lowL=(info['vw']*0.25, vy+vh_*0.9); lowR=(info['vw']*0.75, vy+vh_*0.9)
        # zone touch points: lower part of screen
        zoneY = info['vh']-40
        lp=(info['vw']*0.2, zoneY); rp=(info['vw']*0.8, zoneY)
        sc=2
        FL=(int((vx+vw_*0.34)*sc), int((vy+vh_*0.90)*sc), int((vx+vw_*0.48)*sc), int((vy+vh_*0.99)*sc))
        FR=(int((vx+vw_*0.54)*sc), int((vy+vh_*0.90)*sc), int((vx+vw_*0.70)*sc), int((vy+vh_*0.99)*sc))
        if name.startswith('landscape'):
            # playfield occupies the left ~58% of the canvas, centered in the view
            px=vx+vw_*(5/600); pw=vw_*(350/600)
            FL=(int((px+pw*0.34)*sc), int((vy+vh_*0.90)*sc), int((px+pw*0.48)*sc), int((vy+vh_*0.99)*sc))
            FR=(int((px+pw*0.54)*sc), int((vy+vh_*0.90)*sc), int((px+pw*0.70)*sc), int((vy+vh_*0.99)*sc))
        await touch_start([(1,lp)]); await pg.wait_for_timeout(500); await pg.screenshot(path=OUT+name+'-2-left.png'); await touch_end(); await pg.wait_for_timeout(500)
        await touch_start([(2,rp)]); await pg.wait_for_timeout(500); await pg.screenshot(path=OUT+name+'-3-right.png'); await touch_end(); await pg.wait_for_timeout(500)
        await touch_start([(1,lp),(2,rp)]); await pg.wait_for_timeout(500); await pg.screenshot(path=OUT+name+'-4-both.png'); await touch_end(); await pg.wait_for_timeout(500)
        # plunger: hold, release
        pc=center(info['plunger'])
        await pg.screenshot(path=OUT+name+'-5-before-plunge.png')
        await touch_start([(1,pc)]); await pg.wait_for_timeout(1500); await pg.screenshot(path=OUT+name+'-6-plunger-held.png'); await touch_end()
        await pg.wait_for_timeout(2500); await pg.screenshot(path=OUT+name+'-7-launched.png')
        await pg.wait_for_timeout(1500); await pg.screenshot(path=OUT+name+'-8-later.png')
        # nudges (touch buttons)
        nl=await pg.evaluate("() => [...document.querySelectorAll('#nudge .btn')].map(e=>{const r=e.getBoundingClientRect(); return [r.left,r.top,r.width,r.height]})")
        for r_ in nl:
            await touch_start([(1,center(r_))]); await pg.wait_for_timeout(150); await touch_end(); await pg.wait_for_timeout(250)
        await pg.screenshot(path=OUT+name+'-9-after-nudges.png')
        # pause
        await tap(*center(info['bPause'])); await pg.wait_for_timeout(300)
        pstate = await pg.evaluate("() => [window.pinball._bliss_is_paused(), document.getElementById('bPause').textContent]")
        await tap(*center(info['bPause'])); await pg.wait_for_timeout(300)
        pstate2 = await pg.evaluate("() => [window.pinball._bliss_is_paused(), document.getElementById('bPause').textContent]")
        print(name,'pause',pstate,'resume',pstate2)
        print(name,'input log', await pg.evaluate("() => JSON.stringify(window.__in)"))
        base=OUT+name+'-1-newgame.png'
        for k,f in [('left','-2-left'),('right','-3-right'),('both','-4-both')]:
            print(name,'diff newgame->'+k,'| left-flipper px:',diff(base,OUT+name+f+'.png',FL),'| right-flipper px:',diff(base,OUT+name+f+'.png',FR))
        lane=(int((vx+vw_*0.85)*sc), int((vy+vh_*0.55)*sc), int((vx+vw_*1.0)*sc), int((vy+vh_*1.0)*sc))
        if name.startswith('landscape'): lane=(int((px+pw*0.85)*sc), int((vy+vh_*0.55)*sc), int((px+pw)*sc), int((vy+vh_)*sc))
        print(name,'plunger lane px changed (held vs before):',diff(OUT+name+'-5-before-plunge.png',OUT+name+'-6-plunger-held.png',lane),'(launched vs before):',diff(OUT+name+'-5-before-plunge.png',OUT+name+'-7-launched.png',lane))
        print(name,'logs', [l for l in logs if 'favicon' not in l][:8])
        await b.close()

which=sys.argv[1]
cfgs={
 'portrait': dict(viewport={'width':390,'height':844}, device_scale_factor=2, is_mobile=True, has_touch=True),
 'landscape': dict(viewport={'width':844,'height':390}, device_scale_factor=2, is_mobile=True, has_touch=True),
}
asyncio.run(run(which, cfgs[which]))
