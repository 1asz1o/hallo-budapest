#!/usr/bin/env python3
"""281 – tükörpróba: az Ipartopográfia fül hat évén, négy nyelven az „Alapadatok” keret eltűnt, a letöltési sor
(3 hivatkozás) megvan, a forrásleírás lenyíló része az alcím alatt áll, az ábrák számozottak, hibaüzenet nincs.
Használat: python3 k281_proba.py <port> <kimenet json>"""
import asyncio, json, sys
from playwright.async_api import async_playwright
PORT, OUT = sys.argv[1:3]
DPUR = '/tmp/dp/node_modules/dompurify/dist/purify.min.js'
STUB = "window.claude={use:async n=>n==='db'?{collection:()=>({onSnapshot:cb=>{cb({docs:[]});}}),doc:p=>({set:async d=>{},delete:async()=>{}})}:null};"
PFX = {'hu': '', 'en': 'en/', 'de': 'de/', 'fr': 'fr/'}
REGI = {'hu': 'Alapadatok', 'en': 'Base data', 'de': 'Grunddaten', 'fr': 'Données de base'}
EVEK = [1917, 1929, 1936, 1947, 1948, 1949]
JS = """(regi)=>{ const r=document.getElementById('res'); const tx=r.innerText;
  const dl=[...r.querySelectorAll('p.muted')].filter(p=>p.querySelectorAll('a[download]').length===3&&/elofizetok_\\d{4}\\.json/.test(p.innerHTML)&&/dbscan_\\d{4}\\.json/.test(p.innerHTML));
  const kids=[...r.children]; const h2=kids.findIndex(e=>e.tagName==='H2'); const fb=kids.findIndex(e=>e.matches('details.forrasbev'));
  return {regi:tx.includes(regi), letoltes:dl.length, hrefs:dl.length?[...dl[0].querySelectorAll('a')].map(a=>a.getAttribute('href')):[],
          forras_h2_utan: fb===h2+1, abraszam:r.querySelectorAll('[data-edabra]').length, van106: tx.includes('106'), van496: tx.includes('496')}; }"""
async def main():
    out = {}; rossz = 0
    async with async_playwright() as p:
        br = await p.chromium.launch(channel='chrome')
        for l in PFX:
            pg = await br.new_page(viewport={'width': 1500, 'height': 950})
            await pg.add_init_script(script=STUB)
            await pg.route('https://cdn.jsdelivr.net/npm/dompurify@3.5.0/dist/purify.min.js', lambda r: r.fulfill(path=DPUR, content_type='application/javascript'))
            errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
            await pg.goto(f'http://localhost:{PORT}/{PFX[l]}index.html#ipartopografia', wait_until='load', timeout=90000); await pg.wait_for_timeout(4500)
            for ev in EVEK:
                gomb = pg.locator(f'button:text-is("{ev}")').first
                if await gomb.count(): await gomb.click(); await pg.wait_for_timeout(2500)
                o = await pg.evaluate(JS, REGI[l]); o['hibak'] = list(errs); errs.clear()
                ok = (not o['regi']) and o['letoltes'] == 1 and o['forras_h2_utan'] and o['abraszam'] >= 16 and not o['hibak'] and str(ev) in ''.join(o['hrefs'])
                rossz += not ok; o['ok'] = ok; out[f'{l}/{ev}'] = o
                print(l, ev, 'OK' if ok else 'HIBA', o)
            await pg.close()
        await br.close()
    json.dump(out, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1); print('hibás:', rossz)
asyncio.run(main())
