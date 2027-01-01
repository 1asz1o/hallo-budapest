import asyncio, sys
from playwright.async_api import async_playwright
CFG = [('haztulajdon', "HAZMOD='racs'; RACS=200; HAZEV='1933'; viewHaz()", '1933'), ('haztulajdon', "HAZMOD='racs'; RACS=500; HAZEV='1942'; viewHaz()", '1942'),
       ('haztulajdon', "HAZMOD='racs'; RACS=500; HAZEV='1931'; viewHaz()", '1931'), ('ingatlan-valtozasok', "HAZMOD='racs'; RACS=500; h42m='valt'; viewIngValt()", 'valt')]
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(channel='chrome', args=['--use-gl=swiftshader', '--enable-unsafe-swiftshader'])
        for l in sys.argv[1].split(','):
            for nez, js, ev in CFG:
                ctx = await b.new_context(viewport={'width': 1500, 'height': 1100}); pg = await ctx.new_page(); errs=[]
                pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
                await pg.goto(f'http://localhost:8782/{"" if l=="hu" else l+"/"}index.html#{nez}', timeout=90000); await pg.wait_for_timeout(6000)
                await pg.evaluate(f"(async()=>{{ {js}; }})()"); await pg.wait_for_timeout(4000)
                sz = await pg.evaluate("""(()=>{ const o=[]; document.getElementById('ctrl').querySelectorAll('h3,h4.tema,label.chk').forEach(e=>{ if(e.tagName==='H3') o.push('['+e.textContent+']'); else if(e.tagName==='H4') o.push('#'+e.textContent); else { const i=e.querySelector('input'); if(i && !['hazmod','racs'].includes(i.name)) o.push(i.value+':'+e.textContent.trim().slice(0,32)); } }); return o.join(' | '); })()""")
                # utolsó mutató kiválasztása: újrafestés
                await pg.evaluate("(()=>{ const r=[...document.querySelectorAll('#ctrl input[type=radio]')].filter(x=>!['hazmod','racs'].includes(x.name)); r[r.length-1].click(); })()"); await pg.wait_for_timeout(2500)
                if l=='hu' and ev in ('1933','valt'): await pg.locator('#ctrl').screenshot(path=f'/tmp/k267_{ev}.png')
                print(l, ev, sz, errs[:2], flush=True); await ctx.close()
        await b.close()
asyncio.run(main())
