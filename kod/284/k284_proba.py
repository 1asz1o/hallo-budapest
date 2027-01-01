#!/usr/bin/env python3
"""284 – előtte/utána próba a Céghálók fülön, 4 nyelven: a panel látható szövege (a lenyíló részek kinyitva),
a számozott ábrák száma, hibaüzenetek. Használat: python3 k284_proba.py <port> <kimenet json>"""
import asyncio, json, sys
from playwright.async_api import async_playwright
PORT, OUT = sys.argv[1:3]
STUB = "window.claude={use:async n=>n==='db'?{collection:()=>({onSnapshot:cb=>{cb({docs:[]});}}),doc:p=>({set:async d=>{},delete:async()=>{}})}:null};"
PFX = {'hu': '', 'en': 'en/', 'de': 'de/', 'fr': 'fr/'}
async def main():
    out = {}
    async with async_playwright() as p:
        br = await p.chromium.launch(channel='chrome')
        for l in PFX:
            pg = await br.new_page(viewport={'width': 1500, 'height': 950}); await pg.add_init_script(script=STUB)
            await pg.route('https://cdn.jsdelivr.net/npm/dompurify@3.5.0/dist/purify.min.js', lambda r: r.fulfill(path='/tmp/dp/node_modules/dompurify/dist/purify.min.js', content_type='application/javascript'))
            errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
            await pg.goto(f'http://localhost:{PORT}/{PFX[l]}index.html#cegek', wait_until='load', timeout=90000); await pg.wait_for_timeout(5000)
            o = await pg.evaluate("()=>{ const r=document.getElementById('res'); r.querySelectorAll('details').forEach(d=>d.open=true); return {szoveg:r.innerText, abraszam:r.querySelectorAll('[data-edabra]').length, sorrend:[...r.children].slice(0,6).map(e=>e.tagName+'.'+e.className)}; }")
            await pg.wait_for_timeout(300); o['hibak'] = errs; out[l] = o; await pg.close()
        await br.close()
    json.dump(out, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1); print('kész', len(out))
asyncio.run(main())
