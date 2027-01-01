import asyncio, json
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(channel='chrome', args=['--use-gl=swiftshader', '--enable-unsafe-swiftshader'])
        pg = await b.new_page(viewport={'width': 1500, 'height': 950}); errs=[]
        pg.on('pageerror', lambda e: errs.append(str(e)[:160]))
        await pg.goto('http://localhost:8771/index.html#varos', timeout=90000); await pg.wait_for_timeout(7000)
        await pg.evaluate("(()=>{const b=[...document.querySelectorAll('#evsel button')].find(x=>x.innerText.trim()==='1929'); if(b) b.click();})()"); await pg.wait_for_timeout(6000)
        await pg.evaluate("map.jumpTo({center:[19.06889,47.5095],zoom:16})"); await pg.wait_for_timeout(3000)
        print(await pg.evaluate("(()=>{const q=map.project([19.06889,47.5095]); return [...new Set(map.queryRenderedFeatures([q.x,q.y]).map(f=>f.layer.id))];})()"))
        # a pts-réteg kattintása közvetlenül (a házréteg nélkül): showEntry a kattintott elemekkel
        r = await pg.evaluate("""(()=>{const q=map.project([19.06889,47.5095]); const fs=map.queryRenderedFeatures([q.x,q.y],{layers:['pts']}); const ix=[...new Set(fs.map(f=>f.properties.i))]; showEntry(ix[0],false,ix.slice(1)); const c=document.querySelector('.maplibregl-popup-content'); return [ix.length, c.innerText.slice(0,900)];})()""")
        print(r[0]); print(r[1])
        await pg.evaluate("(()=>{const e=[...document.querySelectorAll('.maplibregl-popup [data-pi]')].find(x=>x.innerText.includes('Köpesdy')); if(e) e.click();})()"); await pg.wait_for_timeout(1000)
        print('---', (await pg.evaluate("document.querySelector('.maplibregl-popup-content').innerText"))[:200])
        await pg.screenshot(path='/tmp/pp250.png')
        print(errs)
        await b.close()
asyncio.run(main())
