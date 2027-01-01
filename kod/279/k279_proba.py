#!/usr/bin/env python3
"""279 – tükörpróba: a négy nyelv érintett nézetei hiba nélkül betöltenek, az új kifejezés megjelenik, a statisztikai „lift” eltűnt,
a módosított ábrák betöltődnek. Használat: python3 k279_proba.py <port> <panelszoveg jsonl> <kimenet json>"""
import asyncio, json, sys, re
from playwright.async_api import async_playwright
PORT, DBF, OUT = sys.argv[1:4]
DPUR = '/tmp/dp/node_modules/dompurify/dist/purify.min.js'
OVR = {}
for line in open(DBF, encoding='utf-8'):
    i = line.find('{')
    if i >= 0:
        d = json.loads(line[i:]); OVR[d['id']] = d['data']
PFX = {'hu': '', 'en': 'en/', 'de': 'de/', 'fr': 'fr/'}
UJ = {'hu': 'gyakorisági arány', 'en': 'frequency ratio', 'de': 'Häufigkeitsverhältnis', 'fr': 'rapport de fréquence'}
REGI = {'hu': r'cellaszám|a lift a megfigyelt|felirat a lift|ln\(lift', 'en': r'lift is the observed|the lift where|ln\(lift|value is the lift',
        'de': r'Lift ist die|den Lift an|ln\(Lift|der Lift,', 'fr': r'le lift est|le lift là|ln\(lift|est le lift'}
NEZ = ['haztulajdon', 'ipartopografia', 'cegek', 'cegek-terkep']
async def main():
    out = {}; rossz = 0
    async with async_playwright() as p:
        br = await p.chromium.launch(channel='chrome')
        for l in PFX:
            for v in NEZ:
                pg = await br.new_page(viewport={'width': 1500, 'height': 950})
                docs = [d for k, d in OVR.items() if k.startswith(l + '__')]
                await pg.add_init_script(script="window.__d=" + json.dumps(docs, ensure_ascii=False) + ";window.claude={use:async n=>n==='db'?{collection:()=>({onSnapshot:cb=>{cb({docs:window.__d.map(v=>({data:()=>v}))});}}),doc:p=>({set:async d=>{},delete:async()=>{}})}:null};")
                await pg.route('https://cdn.jsdelivr.net/npm/dompurify@3.5.0/dist/purify.min.js', lambda r: r.fulfill(path=DPUR, content_type='application/javascript'))
                errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
                await pg.goto(f'http://localhost:{PORT}/{PFX[l]}index.html#{v}', wait_until='load', timeout=90000); await pg.wait_for_timeout(4000)
                txt = await pg.evaluate("()=>{ const r=document.getElementById('res'); r.querySelectorAll('details').forEach(d=>d.open=true); return r.innerText; }")
                await pg.wait_for_timeout(800)
                imgs = await pg.evaluate("()=>[...document.querySelectorAll('#res img')].filter(i=>/054_abra3|halo_idoben_berotod/.test(i.src)).map(i=>[i.src.split('/').pop(),i.naturalWidth])")
                uj = txt.count(UJ[l]); regi = re.findall(REGI[l], txt, re.I)
                ok = not errs and not regi and all(w > 0 for _, w in imgs)
                rossz += not ok
                out[f'{l}/{v}'] = {'ok': ok, 'uj': uj, 'regi': regi, 'kepek': imgs, 'hibak': errs}
                print(l, v, 'OK' if ok else 'HIBA', 'új kifejezés:', uj, 'régi:', regi, 'képek:', imgs, errs[:2])
                await pg.close()
        await br.close()
    json.dump(out, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1); print('hibás:', rossz)
asyncio.run(main())
