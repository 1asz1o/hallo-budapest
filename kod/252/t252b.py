import asyncio, json
from playwright.async_api import async_playwright
async def main():
    out={}
    async with async_playwright() as p:
        b = await p.chromium.launch(channel='chrome', args=['--use-gl=swiftshader', '--enable-unsafe-swiftshader'])
        for L in ['', 'en/', 'de/', 'fr/']:
            for v in ['ipartopografia','cegek','haztulajdon']:
                pg = await b.new_page(viewport={'width': 1500, 'height': 950}); errs=[]
                pg.on('pageerror', lambda e: errs.append(str(e)[:160]))
                await pg.goto(f'http://localhost:8771/{L}index.html#{v}', timeout=90000); await pg.wait_for_timeout(6000)
                out[f'{L or "hu"} {v}'] = await pg.evaluate("[document.querySelectorAll('#res details.reszl').length, document.querySelectorAll('#res>h4').length, [...document.querySelectorAll('#res summary')].map(s=>s.innerText.slice(0,30)).filter(t=>/Részletesen|Detail|Ausführlich|En détail/i.test(t))]") + [errs[:2]]
                await pg.close()
        await b.close()
    for k,v in out.items(): print(k, v)
asyncio.run(main())
