import asyncio, sys, json
from playwright.async_api import async_playwright
CFG = [("HAZMOD='racs'; RACS=200; HAZEV='1933'; viewHaz()", '1933'), ("HAZMOD='racs'; RACS=500; HAZEV='1942'; viewHaz()", '1942')]
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(channel='chrome', args=['--use-gl=swiftshader', '--enable-unsafe-swiftshader'])
        for l in sys.argv[1].split(','):
            for js, ev in CFG:
                ctx = await b.new_context(viewport={'width': 1500, 'height': 1000}); pg = await ctx.new_page(); errs=[]
                pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
                await pg.goto(f'http://localhost:8782/{"" if l=="hu" else l+"/"}index.html#haztulajdon', timeout=90000); await pg.wait_for_timeout(6000)
                await pg.evaluate(f"(async()=>{{ {js}; }})()"); await pg.wait_for_timeout(4000)
                r = await pg.evaluate("""(()=>[...document.querySelectorAll('#res img[data-k270]')].map(im=>({w:im.naturalWidth, h:im.naturalHeight, li:(im.closest('li')||{}).querySelector?im.closest('li').querySelector('b').textContent:null, cap:(im.nextElementSibling||{}).textContent?.slice(0,60)})))()""")
                if l=='hu':
                    el = await pg.query_selector('#res img[data-k270]')
                    if el:
                        li = await el.evaluate_handle("e=>e.closest('li')")
                        await li.as_element().screenshot(path=f'/tmp/k270_{ev}.png')
                print(l, ev, json.dumps(r, ensure_ascii=False), errs[:2], flush=True); await ctx.close()
        await b.close()
asyncio.run(main())
