#!/usr/bin/env python3
"""283 – előtte/utána próba: az Ipartopográfia fül panelje 4 nyelven × 6 évben. Kimenti a panel elemsorrendjét,
a látható szövegét, az idősík-keret látható szövegét, a számozott ábrák számát és a hibaüzeneteket.
Használat: python3 k283_proba.py <port> <kimenet json>"""
import asyncio, json, sys
from playwright.async_api import async_playwright
PORT, OUT = sys.argv[1:3]
DPUR = '/tmp/dp/node_modules/dompurify/dist/purify.min.js'
STUB = "window.claude={use:async n=>n==='db'?{collection:()=>({onSnapshot:cb=>{cb({docs:[]});}}),doc:p=>({set:async d=>{},delete:async()=>{}})}:null};"
PFX = {'hu': '', 'en': 'en/', 'de': 'de/', 'fr': 'fr/'}
EVEK = [1917, 1929, 1936, 1947, 1948, 1949]
JS = """()=>{ const r=document.getElementById('res'); r.querySelectorAll('details').forEach(d=>d.open=false);
  const vis=e=>!!(e.offsetWidth||e.offsetHeight||e.getClientRects().length);
  const kids=[...r.children].filter(vis).map(e=>e.tagName+(e.className?'.'+String(e.className).trim().split(/\\s+/).join('.'):''));
  const box=[...r.querySelectorAll(':scope>div.idosik:not(.forrasbev)')].map(e=>vis(e)?e.innerText:'');
  return {sorrend:kids.slice(0,6), szoveg:r.innerText, keret:box, abraszam:r.querySelectorAll('[data-edabra]').length}; }"""
async def main():
    out = {}
    async with async_playwright() as p:
        br = await p.chromium.launch(channel='chrome')
        for l in PFX:
            pg = await br.new_page(viewport={'width': 1500, 'height': 950})
            await pg.add_init_script(script=STUB)
            await pg.route('https://cdn.jsdelivr.net/npm/dompurify@3.5.0/dist/purify.min.js', lambda r: r.fulfill(path=DPUR, content_type='application/javascript'))
            errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
            await pg.goto(f'http://localhost:{PORT}/{PFX[l]}index.html#ipartopografia', wait_until='load', timeout=90000); await pg.wait_for_timeout(4500)
            for ev in EVEK:
                g = pg.locator(f'button:text-is("{ev}")').first
                if await g.count(): await g.click(); await pg.wait_for_timeout(2500)
                o = await pg.evaluate(JS); o['hibak'] = list(errs); errs.clear(); out[f'{l}/{ev}'] = o
            await pg.close()
        await br.close()
    json.dump(out, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1); print('kész', len(out))
asyncio.run(main())
