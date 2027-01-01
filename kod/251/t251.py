import asyncio, json
from playwright.async_api import async_playwright
CIM = {'': 'Nyári és téli lakcímek', 'en/': 'Summer and winter addresses', 'de/': 'Sommer- und Winteradressen', 'fr/': 'Adresses d’été et d’hiver'}
async def main():
    out = {}
    async with async_playwright() as p:
        b = await p.chromium.launch(channel='chrome', args=['--use-gl=swiftshader', '--enable-unsafe-swiftshader'])
        for L, c in CIM.items():
            pg = await b.new_page(viewport={'width': 1500, 'height': 950}); errs = []
            pg.on('pageerror', lambda e: errs.append(str(e)[:160]))
            await pg.goto(f'http://localhost:8771/{L}index.html#tervezett', timeout=90000); await pg.wait_for_timeout(5000)
            h3 = await pg.evaluate("[...document.querySelectorAll('#page h3')].map(h=>h.innerText)")
            await pg.goto(f'http://localhost:8771/{L}index.html#haztulajdon', timeout=90000); await pg.wait_for_timeout(6000)
            t = await pg.evaluate("document.body.textContent")
            out[L or 'hu'] = {'tervezett_cimek': h3, 'nyari_terv_maradt': c in h3, 'haztulajdon_abra': ('243_nyari_lakcimek' in await pg.content()), 'errs': errs[:3]}
            await pg.close()
        await b.close()
    print(json.dumps(out, ensure_ascii=False, indent=1))
asyncio.run(main())
