import asyncio, json, sys
from playwright.async_api import async_playwright
P = 8770
async def main():
    out = {}
    async with async_playwright() as p:
        b = await p.chromium.launch(channel='chrome', args=['--use-gl=swiftshader', '--enable-unsafe-swiftshader'])
        for L in ['', 'en/', 'de/', 'fr/']:
            pg = await b.new_page(viewport={'width': 1500, 'height': 950}); errs = []
            pg.on('pageerror', lambda e: errs.append(str(e)[:150]))
            o = {}
            await pg.goto(f'http://localhost:{P}/{L}index.html#valtozasok', timeout=90000); await pg.wait_for_timeout(6000)
            o['valt_fejlec'] = await pg.evaluate("[...document.querySelectorAll('#res .idosik')].map(e=>e.innerText).join(' | ').slice(0,700)")
            o['valt_tabla'] = await pg.evaluate("[...document.querySelectorAll('#res td')].slice(0,6).map(e=>e.innerText)")
            await pg.goto(f'http://localhost:{P}/{L}index.html#cegek-terkep', timeout=90000); await pg.wait_for_timeout(6000)
            async def ind(): return await pg.evaluate("(()=>{const r=document.querySelector('input[name=cega]:checked'); return r?r.parentElement.innerText.trim():null})()")
            o['ceg_1929'] = await ind()
            await pg.evaluate("[...document.querySelectorAll('#evsel button')].find(x=>x.innerText==='1921').click()"); await pg.wait_for_timeout(3500)
            o['ceg_1921'] = await ind(); o['ceg_1921_mit'] = await pg.evaluate("(()=>{const h=[...document.querySelectorAll('#res h4')].find(h=>/Mit mutat|What does|Was zeigt|Que montre/.test(h.innerText)); return h&&h.nextElementSibling?h.nextElementSibling.innerText.slice(0,200):null})()")
            await pg.evaluate("[...document.querySelectorAll('#evsel button')].find(x=>x.innerText==='1936').click()"); await pg.wait_for_timeout(3500)
            o['ceg_1936'] = await ind()
            await pg.goto(f'http://localhost:{P}/{L}index.html#haztulajdon', timeout=90000); await pg.wait_for_timeout(6000)
            for y in ['1942', '1926']:
                await pg.evaluate(f"[...document.querySelectorAll('#evsel button')].find(x=>x.innerText==='{y}').click()"); await pg.wait_for_timeout(4500)
                o['haz_leg_' + y] = await pg.evaluate("(document.getElementById('mleg')||{}).innerText?.slice(0,160)")
                o['haz_blokk_' + y] = await pg.evaluate("(()=>{const d=document.querySelector('#res details.forrasbev'); return d?[d.querySelector('summary').innerText.slice(0,60), !!d.querySelector('table.forrastab'), !!d.querySelector('.fkw')]:null})()")
            await pg.goto(f'http://localhost:{P}/{L}index.html#forrasok', timeout=90000); await pg.wait_for_timeout(5000)
            o['forras_tabla'] = await pg.evaluate("[...document.querySelectorAll('#page td')].slice(0,6).map(e=>e.innerText).join(' | ')")
            o['errs'] = errs[:3]
            out[L or 'hu'] = o; await pg.close()
        await b.close()
    json.dump(out, open('/tmp/fx249t.json', 'w'), ensure_ascii=False, indent=1)
asyncio.run(main())
