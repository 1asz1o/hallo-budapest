import asyncio, sys
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(channel='chrome', args=['--use-gl=swiftshader', '--enable-unsafe-swiftshader'])
        for l in ['', 'en/']:
            for hsh in ['', '#haztulajdon', '#ingatlan-valtozasok', '#cegek-terkep']:
                ctx = await b.new_context(viewport={'width': 1500, 'height': 950}); pg = await ctx.new_page(); errs=[]; cons=[]
                pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
                pg.on('console', lambda m: m.type=='error' and cons.append(m.text[:200]))
                await pg.goto(f'http://localhost:8782/{l}index.html{hsh}', timeout=90000); await pg.wait_for_timeout(7000)
                st = await pg.evaluate("({view: typeof VIEW!=='undefined'?VIEW:null, loading: !!document.querySelector('#loading,.loading:not([hidden])'), ctrl:(document.getElementById('ctrl')||{}).innerText?.length||0, map: typeof map!=='undefined' && map.loaded && map.loaded()})")
                print(l or 'hu', hsh or '(nyito)', st, errs[:3], cons[:3])
                await ctx.close()
        await b.close()
asyncio.run(main())
