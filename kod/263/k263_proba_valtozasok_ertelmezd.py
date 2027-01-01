import asyncio, json, sys
from playwright.async_api import async_playwright
INIT = """window.__ai=null; window.claude={ use:async n=> n==='sample' ? (async (msgs,opts)=>{ window.__ai=JSON.parse(JSON.stringify(msgs)); return {text:'ok'}; }) : null };"""
CFG = [  # (nezet, előkészítő JS, réteg)
 ('ingatlan-valtozasok', "HAZMOD='racs'; RACS=500; h42m='valt'; viewIngValt()", 'h42'),
 ('ingatlan-valtozasok', "HAZMOD='utca'; h42m='valt'; viewIngValt()", 'h42-u'),
 ('ingatlan-valtozasok', "HAZMOD='racs'; RACS=500; h42m='v26'; viewIngValt()", 'h42'),
 ('ingatlan-valtozasok', "HAZMOD='utca'; h42m='v31'; viewIngValt()", 'h42-u'),
 ('haztulajdon', "HAZMOD='racs'; RACS=500; HAZEV='1942'; viewHaz()", 'h42'),
 ('haztulajdon', "HAZMOD='utca'; HAZEV='1926'; viewHaz()", 'h42-u'),
 ('haztulajdon', "HAZEV='1938'; viewHaz()", 'h42'),
]
LANGS = sys.argv[1].split(',')
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(channel='chrome', args=['--use-gl=swiftshader', '--enable-unsafe-swiftshader'])
        out = []
        for l in LANGS:
            for nez, js, layer in CFG:
                if l != 'hu' and nez == 'haztulajdon': continue
                ctx = await b.new_context(viewport={'width': 1500, 'height': 950}); await ctx.add_init_script(INIT)
                pg = await ctx.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
                await pg.goto(f'http://localhost:8782/{"" if l=="hu" else l+"/"}index.html#{nez}', timeout=90000); await pg.wait_for_timeout(7000)
                await pg.evaluate(f"(async()=>{{ {js}; }})()"); await pg.wait_for_timeout(5000)
                pt = await pg.evaluate(f"""(()=>{{ const fs=map.queryRenderedFeatures({{layers:['{layer}']}}); const f=fs.find(x=>(+x.properties.n||0)>=20)||fs[0]; if(!f) return null;
                    const g=f.geometry; let c; if(g.type==='Polygon'){{ const r=g.coordinates[0]; let x=0,y=0; r.forEach(q=>{{x+=q[0];y+=q[1];}}); c=[x/r.length,y/r.length]; }} else if(g.type==='MultiPolygon'){{ const r=g.coordinates[0][0]; let x=0,y=0; r.forEach(q=>{{x+=q[0];y+=q[1];}}); c=[x/r.length,y/r.length]; }} else if(g.type==='LineString') c=g.coordinates[Math.floor(g.coordinates.length/2)]; else c=g.coordinates[0][Math.floor(g.coordinates[0].length/2)];
                    const q=map.project(c); const r=map.getCanvas().getBoundingClientRect(); return {{x:r.left+q.x,y:r.top+q.y}}; }})()""")
                r = {'nyelv': l, 'nezet': nez, 'beall': js.split(';')[:3]}
                if pt:
                    await pg.mouse.click(pt['x'], pt['y']); await pg.wait_for_timeout(1500)
                    r['gomb'] = await pg.evaluate("!!document.querySelector('#win .aibtn')")
                    if r['gomb']:
                        await pg.evaluate("document.querySelector('#win .aibtn').click()"); await pg.wait_for_timeout(1200)
                        ai = await pg.evaluate("window.__ai"); c = ai[0]['content'] if ai else ''
                        i = c.find('"egyseg"'); r['szelet'] = c[i:i+230]
                        r['mutato_csoport'] = c.count('"percentilis_a_varosban"')
                        r['panel'] = await pg.evaluate("(document.querySelector('#aisub')||{}).textContent||null")
                else: r['pont'] = None
                r['errs'] = errs[:3]; out.append(r); await ctx.close()
        for r in out: print(json.dumps(r, ensure_ascii=False))
        await b.close()
asyncio.run(main())
