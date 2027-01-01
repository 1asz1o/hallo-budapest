import asyncio, json, sys
from playwright.async_api import async_playwright
CFG = [("HAZMOD='racs'; RACS=200; HAZEV='1933'; viewHaz()", '1933'), ("HAZMOD='racs'; RACS=500; HAZEV='1942'; viewHaz()", '1942'),
       ("HAZMOD='racs'; RACS=500; HAZEV='1926'; viewHaz()", '1926'), ("HAZMOD='utca'; HAZEV='1931'; viewHaz()", '1931'),
       ("HAZEV='1938'; viewHaz()", '1938')]
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(channel='chrome', args=['--use-gl=swiftshader', '--enable-unsafe-swiftshader'])
        for l in sys.argv[1].split(','):
            for js, ev in CFG:
                ctx = await b.new_context(viewport={'width': 1500, 'height': 950}); pg = await ctx.new_page(); errs=[]
                pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
                await pg.goto(f'http://localhost:8782/{"" if l=="hu" else l+"/"}index.html#haztulajdon', timeout=90000); await pg.wait_for_timeout(6000)
                await pg.evaluate(f"(async()=>{{ {js}; }})()"); await pg.wait_for_timeout(4500)
                sz = await pg.evaluate("""(()=>{ const c=document.getElementById('ctrl'); const o=[]; let cur=null;
                   c.querySelectorAll('h3,h4.tema,.temaal,input[type=radio]').forEach(e=>{ if(e.tagName==='H3') o.push('['+e.textContent+']'); else if(e.tagName==='H4') o.push('#'+e.textContent); else if(e.classList.contains('temaal')) o.push('~'+e.textContent.slice(0,25)); else o.push(e.value+(e.checked?'*':'')); }); return o.join(' '); })()""")
                # utolsó rádió kattintása: újrafestés hibamentes-e
                await pg.evaluate("(()=>{ const r=[...document.querySelectorAll('#ctrl input[type=radio]')].filter(x=>!['hazmod','racs'].includes(x.name)); const x=r[r.length-1]; x.click(); })()"); await pg.wait_for_timeout(2500)
                if l=='hu' and ev in ('1933','1926'): await pg.screenshot(path=f'/tmp/k264_{ev}.png', clip={'x':1500-420,'y':0,'width':420,'height':950})
                print(l, ev, sz[:400], errs[:2]); await ctx.close()
        await b.close()
asyncio.run(main())
