import asyncio, sys
from playwright.async_api import async_playwright
from PIL import Image, ImageDraw
OUT='/workspace/space-cadet/shots/m1/'
async def main(name, kw):
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--use-gl=swiftshader','--enable-unsafe-swiftshader'])
        ctx = await b.new_context(**kw); pg = await ctx.new_page()
        await pg.goto('http://127.0.0.1:8770/index.html'); await pg.wait_for_timeout(7000)
        cdp = await ctx.new_cdp_session(pg)
        info = await pg.evaluate("""() => { const r=id=>{const e=document.getElementById(id).getBoundingClientRect(); return [e.left,e.top,e.width,e.height]}; return {view:r('view'),plunger:r('plunger'),bNew:r('bNew')}; }""")
        c=lambda r:(r[0]+r[2]/2,r[1]+r[3]/2)
        async def ts(pt): await cdp.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':pt[0],'y':pt[1],'id':1}]})
        async def te(): await cdp.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]})
        await ts(c(info['bNew'])); await pg.wait_for_timeout(60); await te(); await pg.wait_for_timeout(1500)
        vx,vy,vw,vh=info['view']
        frames=[]
        async def snap(label):
            path=OUT+f'{name}-plunge-{label}.png'; await pg.screenshot(path=path); frames.append((label,path))
        await snap('a-ready')
        await ts(c(info['plunger'])); await pg.wait_for_timeout(1300); await snap('b-held')
        await te()
        for i in range(6):
            await pg.wait_for_timeout(250); await snap(f'c{i}-after')
        # sheet of view crops
        sc=2
        crops=[Image.open(pth).convert('RGB').crop((int(vx*sc),int(vy*sc),int((vx+vw)*sc),int((vy+vh)*sc))).resize((int(vw*0.55),int(vh*0.55))) for _,pth in frames]
        w,h=crops[0].size
        sheet=Image.new('RGB',(w*4,h*2))
        for i,(cr,(l,_)) in enumerate(zip(crops,frames)):
            sheet.paste(cr,((i%4)*w,(i//4)*h)); ImageDraw.Draw(sheet).text(((i%4)*w+4,(i//4)*h+4),l,fill=(255,255,0))
        sheet.save(OUT+f'{name}-plunge-sheet.png')
        await b.close()
cfg={'portrait':dict(viewport={'width':390,'height':844}, device_scale_factor=2, is_mobile=True, has_touch=True),'landscape':dict(viewport={'width':844,'height':390}, device_scale_factor=2, is_mobile=True, has_touch=True)}
asyncio.run(main(sys.argv[1], cfg[sys.argv[1]]))
