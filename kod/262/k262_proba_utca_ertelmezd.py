import asyncio, json, os
from playwright.async_api import async_playwright
INIT = """window.__ai=null; window.claude={ use:async n=> n==='sample' ? (async (msgs,opts)=>{ window.__ai=JSON.parse(JSON.stringify(msgs)); return {text:'**Megfigyelés** teszt'}; }) : null };"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(channel='chrome', args=['--use-gl=swiftshader', '--enable-unsafe-swiftshader'])
        out = {}
        for l in ['', 'en/', 'de/', 'fr/']:
            ctx = await b.new_context(viewport={'width': 1500, 'height': 950}); await ctx.add_init_script(INIT)
            pg = await ctx.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
            await pg.goto(f'http://localhost:8782/{l}index.html#haztulajdon', timeout=90000); await pg.wait_for_timeout(8000)
            r = {}
            r['ai_on'] = await pg.evaluate("document.body.classList.contains('ai-on')")
            # cella: ellenőrzés, hogy továbbra is működik
            await pg.evaluate("document.querySelector('#ctrl [data-hazu]').click()"); await pg.wait_for_timeout(5000)
            pt = await pg.evaluate("""(()=>{ const fs=map.queryRenderedFeatures({layers:['haz-u']}); const f=fs.find(x=>x.properties.n>=20)||fs[0]; if(!f) return null;
                 const g=f.geometry; const c=g.type==='LineString'?g.coordinates[Math.floor(g.coordinates.length/2)]:g.coordinates[0][Math.floor(g.coordinates[0].length/2)];
                 const q=map.project(c); const r=map.getCanvas().getBoundingClientRect(); return {x:r.left+q.x, y:r.top+q.y, nev:f.properties.nev, n:fs.length}; })()""")
            r['pont'] = pt
            if pt:
                await pg.mouse.click(pt['x'], pt['y']); await pg.wait_for_timeout(1500)
                r['ablak_cim'] = await pg.evaluate("(document.querySelector('#win h2, #win h3, #win .t, #win header')||{}).textContent||null")
                r['gomb'] = await pg.evaluate("!!document.querySelector('#win .aibtn')")
                if r['gomb']:
                    await pg.evaluate("document.querySelector('#win .aibtn').click()"); await pg.wait_for_timeout(1500)
                    ai = await pg.evaluate("window.__ai")
                    c = ai[0]['content'] if ai else ''
                    r['kuldott'] = {'utca' in c and '"utca":' in c, 'mutatok' in c} if False else ['"utca":' in c, '"mutatok":' in c, '"kerulet_atlag":' in c, '"percentilis_a_varosban":' in c]
                    i = c.find('"utca":'); r['minta'] = c[i:i+160]
                    r['feladat'] = c[c.rfind(':', 0, c.rfind('?'))-60:][:200] if c else None
                    r['panel'] = await pg.evaluate("(document.querySelector('#aisub')||{}).textContent||null")
            r['errs'] = errs[:3]; out[l or 'hu'] = r
            await ctx.close()
        print(json.dumps(out, ensure_ascii=False, indent=1)); await b.close()
asyncio.run(main())
