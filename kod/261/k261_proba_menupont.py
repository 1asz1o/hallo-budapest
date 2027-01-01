import asyncio, json
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(channel='chrome', args=['--use-gl=swiftshader', '--enable-unsafe-swiftshader'])
        out = {}
        for l in ['', 'en/', 'de/', 'fr/']:
            pg = await b.new_page(viewport={'width': 1500, 'height': 950}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:150]))
            await pg.goto(f'http://localhost:8782/{l}index.html#eletkepek', timeout=90000); await pg.wait_for_timeout(7000)
            out[l or 'hu'] = await pg.evaluate("""(()=>{ const a=document.querySelector('a[data-v="eletkepek"]'); const ov=document.querySelector('header h2');
               return {menu: a? a.querySelector('span:not(.ico)').childNodes[0].textContent : null, cim: ov? ov.textContent : null,
                       fulek: [...document.querySelectorAll('header button, header .ful, header [data-ful]')].map(x=>x.textContent.trim()).filter(Boolean).slice(0,4)}; })()""")
            out[l or 'hu']['errs'] = errs[:3]
            if not l: await pg.screenshot(path='/tmp/t261_hu.png', clip={'x': 0, 'y': 0, 'width': 1500, 'height': 500})
            await pg.close()
        print(json.dumps(out, ensure_ascii=False, indent=1)); await b.close()
asyncio.run(main())
