import asyncio, json
from playwright.async_api import async_playwright
INIT = """window.__ai=null; try{localStorage.setItem('hb-hazmod','racs'); localStorage.setItem('hb-racs','500');}catch(e){} window.claude={ use:async n=> n==='sample' ? (async (msgs,opts)=>{ window.__ai=JSON.parse(JSON.stringify(msgs)); return {text:'ok'}; }) : null };"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(channel='chrome', args=['--use-gl=swiftshader', '--enable-unsafe-swiftshader'])
        ctx = await b.new_context(viewport={'width': 1500, 'height': 950}); await ctx.add_init_script(INIT)
        pg = await ctx.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
        await pg.goto('http://localhost:8782/index.html#haztulajdon', timeout=90000); await pg.wait_for_timeout(8000)
        await pg.evaluate("(document.querySelector('#ctrl [data-racs=\"500\"]')||{click(){}}).click()"); await pg.wait_for_timeout(4000)
        pt = await pg.evaluate("""(()=>{ const fs=map.queryRenderedFeatures({layers:['haz']}); const f=fs.find(x=>x.properties.n>=30)||fs[0]; if(!f) return null; const ring=f.geometry.coordinates[0]; let x=0,y=0; ring.forEach(c=>{x+=c[0];y+=c[1];}); const q=map.project([x/ring.length,y/ring.length]); const r=map.getCanvas().getBoundingClientRect(); return {x:r.left+q.x,y:r.top+q.y,n:fs.length}; })()""")
        await pg.mouse.click(pt['x'], pt['y']); await pg.wait_for_timeout(1500)
        out = {'gomb': await pg.evaluate("!!document.querySelector('#win .aibtn')")}
        await pg.evaluate("document.querySelector('#win .aibtn').click()"); await pg.wait_for_timeout(1500)
        c = (await pg.evaluate("window.__ai"))[0]['content']; i = c.find('"cella":'); out['minta'] = c[i:i+120]; out['feladat'] = 'háztulajdon-cellát' in c; out['errs'] = errs[:3]
        print(json.dumps(out, ensure_ascii=False)); await b.close()
asyncio.run(main())
