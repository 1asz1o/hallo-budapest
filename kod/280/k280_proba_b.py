# 280a próba: négy nyelv, Ipartopográfia (1929 és további évek) és Ipar → Változások: szerkezet, ábraszámok, régi szavak, hibák
import asyncio, json, sys, re
from playwright.async_api import async_playwright
PORT = sys.argv[1] if len(sys.argv) > 1 else '8780'
DPUR = '/tmp/dp/node_modules/dompurify/dist/purify.min.js'
TILOS = {'': ['konstelláció', 'felemelkedése és lecsúszása', 'státuszrang', 'Kiegészítő réteg:', 'Tíz idősík együtt', 'Rács nélküli sűrűségalapú klaszterezés', 'társadalmi rang'],
         'en/': ['constellation', 'rise and decline', 'status rank', 'Figyelem', 'Leggyakoribb', 'Ten time layers together', 'social standing'],
         'de/': ['Konstellation', 'Aufstieg und Abstieg', 'Statusrang', 'Figyelem', 'Leggyakoribb', 'Zehn Zeitschichten zusammen', 'soziale Rang'],
         'fr/': ['Constellation', 'Ascension et déclin', 'rang de statut', 'Figyelem', 'Leggyakoribb', 'Dix couches temporelles ensemble', 'rang social']}
JS = """()=>{ const r=document.getElementById('res'); const o={h:[],muted:[],tab:null,nolab:[],n:0};
  r.querySelectorAll(':scope>h3, :scope>h4').forEach(e=>o.h.push(e.tagName+(e.dataset.edabra?' ['+e.dataset.edabra+']':'')+' '+e.textContent.trim().slice(0,70)));
  r.querySelectorAll(':scope>p.muted').forEach(e=>o.muted.push(e.textContent.trim().slice(0,60)));
  const t=r.querySelector('p.tabcim280'); if(t) o.tab=getComputedStyle(t,'::before').content+' '+t.textContent.slice(0,60);
  o.rossz=[]; r.querySelectorAll('img').forEach(im=>{ if(!(im.complete&&im.naturalWidth>0)) o.rossz.push((im.getAttribute('src')||'').slice(0,40)); });
  r.querySelectorAll('img,svg[role=img]').forEach(im=>{ o.n++; const h=[im.previousElementSibling,im.nextElementSibling]; let ok=false; let e=im.previousElementSibling; while(e){ if(e.tagName==='H4'){ ok=!!e.dataset.edabra; break;} e=e.previousElementSibling; } if(!ok) o.nolab.push((im.getAttribute('src')||'').slice(0,50)); });
  o.txt=r.innerText; return o; }"""
async def main():
    out = {}; hibak = 0
    async with async_playwright() as p:
        br = await p.chromium.launch(channel='chrome')
        for L in ['', 'en/', 'de/', 'fr/']:
            for v, evek in [('ipartopografia', ['1929', '1917', '1949']), ('valtozasok', [None])]:
                pg = await br.new_page(viewport={'width': 1500, 'height': 950}); errs = []
                pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
                await pg.add_init_script(script="window.claude={use:async n=>n==='db'?{collection:()=>({onSnapshot:cb=>{cb({docs:[]});}}),doc:p=>({set:async d=>{},delete:async()=>{}})}:null};")
                await pg.route('https://cdn.jsdelivr.net/npm/dompurify@3.5.0/dist/purify.min.js', lambda r: r.fulfill(path=DPUR, content_type='application/javascript'))
                await pg.goto(f'http://localhost:{PORT}/{L}index.html#{v}', wait_until='load'); await pg.wait_for_timeout(4500)
                await pg.evaluate("()=>{document.querySelectorAll('#res img').forEach(i=>{i.loading='eager'; i.scrollIntoView();});}"); await pg.wait_for_timeout(2500)
                for ev in evek:
                    if ev and ev != '1929':
                        await pg.evaluate(f"(()=>{{const b=[...document.querySelectorAll('#evsel button')].find(x=>x.innerText.trim()==='{ev}'); if(b) b.click();}})()"); await pg.wait_for_timeout(3500)
                    o = await pg.evaluate(JS); t = o.pop('txt')
                    tilos = [w for w in TILOS[L] if w in t]
                    k = f'{L or "hu"} {v} {ev or ""}'
                    out[k] = dict(o, tilos=tilos, hibak=errs[:3])
                    if tilos or errs or o['nolab'] or o['rossz']: hibak += 1
                await pg.close()
        await br.close()
    json.dump(out, open('/home/claude/k280/kod/k280_proba_a.json', 'w'), ensure_ascii=False, indent=1)
    for k, o in out.items():
        print('==', k, '| képek', o['n'], '| nem tölt be', o['rossz'], '| szám nélkül', o['nolab'], '| régi szó', o['tilos'], '| hiba', o['hibak'])
    print('HIBÁS ESETEK:', hibak)
asyncio.run(main())
