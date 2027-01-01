# N033 – böngészőteszt: minden fő nézet betölt-e hiba nélkül, és a frissített szövegek látszanak-e (4 nyelv)
import asyncio, json
from playwright.async_api import async_playwright
NEZET=['terkep','haztulajdon','cegek','ipartopografia','bunos','modszer','halozat','idoretegek']
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); out={}
        for lang,url in (('hu','index.html'),('en','en/index.html'),('de','de/index.html'),('fr','fr/index.html')):
            pg=await b.new_page(viewport={'width':1400,'height':1000}); errs=[]
            pg.on('pageerror',lambda e: errs.append(str(e)[:200]))
            await pg.goto('http://localhost:8771/'+url); await pg.wait_for_timeout(5000)
            hrefs=await pg.evaluate("[...document.querySelectorAll('a[data-v]')].map(a=>a.dataset.v)")
            for v in hrefs:
                await pg.evaluate(f"location.hash='#{v}'"); await pg.wait_for_timeout(2500)
                if lang=='hu' and v in ('haztulajdon','cegek','bunos','ipartopografia','terkep'):
                    await pg.screenshot(path=f'/tmp/n033_{v}.png')
            out[lang]=dict(nezetek=len(hrefs),hibak=[e for e in errs if 'DOCTYPE' not in e])
            await pg.close()
        await b.close(); print(json.dumps(out,ensure_ascii=False,indent=1))
asyncio.run(main())
