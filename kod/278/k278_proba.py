#!/usr/bin/env python3
"""278 – tükörpróba: a „Röviden” keret szerkeszthető-e, menthető-e, és mentés után a helyén, egyszer jelenik-e meg
(nézetváltás után is); a fejezetfejek és -vezetők továbbra is szerkeszthetők; a többi mentett javítás érvényes marad.
Használat: python3 k278_proba.py <port> <panelszoveg jsonl> <kimenet json>
"""
import asyncio, json, sys
from playwright.async_api import async_playwright

PORT, DBF, OUT = sys.argv[1:4]
DPUR = '/tmp/dp/node_modules/dompurify/dist/purify.min.js'
OVR = {}
for line in open(DBF, encoding='utf-8'):
    i = line.find('{')
    if i >= 0:
        d = json.loads(line[i:]); OVR[d['id']] = d['data']
NEZ = {'haztulajdon': "HAZEV='1938'; await viewHaz(); await brandUpd();",
       'ingatlan-valtozasok': "h42m='v26'; await viewIngValt(); await brandUpd();",
       'cegek': "await viewCegek();",
       'ipartopografia': "await setEv(1929); await viewIpar(); await brandUpd();",
       'valtozasok': "VCFORR='tel'; await viewValt(); await brandUpd();",
       'cegek-terkep': "CEGEV='1936'; await viewCegTerkep(); await brandUpd();",
       'cegek-valtozasok': "CEGPAR='1906→1950'; await viewCegValt(); await brandUpd();"}
ALL = """()=>{ const r=document.getElementById('res'); return {bev:r.querySelectorAll('.bev276').length, fej:r.querySelectorAll('h3.fej276').length,
  proba:(r.innerText.match(/PRÓBA278/g)||[]).length, elso:((r.querySelector('.bev276')?.closest('div.edsec'))||r.querySelector('.bev276'))?.previousElementSibling?.tagName||'',
  szulo:(r.querySelector('.bev276')?.parentElement?.className)||'', edk:[...r.querySelectorAll('div.edsec')].map(e=>(e.dataset.edk||'').slice(0,40))}; }"""

async def oldal(br, view, docs):
    pg = await br.new_page(viewport={'width': 1500, 'height': 950})
    await pg.add_init_script(script="window.__d=" + json.dumps(docs, ensure_ascii=False) + ";window.__mentve=null;"
        "window.claude={use:async n=>n==='db'?{collection:()=>({onSnapshot:cb=>{ cb({docs:window.__d.map(v=>({data:()=>v}))}); }}),"
        "doc:p=>({set:async d=>{ window.__mentve={p,d}; }, delete:async()=>{}})}:null};")
    await pg.route('https://cdn.jsdelivr.net/npm/dompurify@3.5.0/dist/purify.min.js', lambda r: r.fulfill(path=DPUR, content_type='application/javascript'))
    errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
    await pg.goto(f'http://localhost:{PORT}/index.html#{view}', wait_until='load', timeout=90000)
    await pg.wait_for_timeout(4000)
    return pg, errs

async def main():
    out = {}; rossz = 0
    async with async_playwright() as p:
        br = await p.chromium.launch(channel='chrome', args=['--use-gl=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        for view, js in NEZ.items():
            kulcs = 'hu__' + view
            docs = [d for k, d in OVR.items() if k.startswith('hu__')]
            pg, errs = await oldal(br, view, docs)
            elotte = await pg.evaluate(ALL)
            # szerkesztés: a keret és egy fejezetvezető módosítása, mentés
            szerk = await pg.evaluate("""async()=>{ document.getElementById('edbtn').click(); await new Promise(r=>setTimeout(r,400));
              const r=document.getElementById('res'); const b=r.querySelector('.bev276'); const ed=b&&b.closest('[contenteditable=true]');
              const v=r.querySelector('p.vez276'); const ved=v&&v.closest('[contenteditable=true]'); const h3=r.querySelector('h3.fej276'); const fejSz=!!(h3&&h3.isContentEditable);
              if(b){ const pp=b.querySelector('p'); pp.innerHTML=pp.innerHTML+' PRÓBA278'; }
              if(v){ v.innerHTML=v.innerHTML+' PRÓBA278'; }
              document.querySelector('#edbar .ok').click(); await new Promise(r=>setTimeout(r,1200));
              return {bevSzerk:!!ed, vezSzerk:!!ved, fejSzerk:fejSz, mentve:window.__mentve&&window.__mentve.p,
                      kulcsok:window.__mentve?window.__mentve.d.s.map(x=>x.k):[]}; }""")
            mentett = await pg.evaluate("()=>window.__mentve&&window.__mentve.d")
            utana = await pg.evaluate(ALL)
            await pg.close()
            # újratöltés a mentett dokumentummal, majd nézetváltás
            docs2 = [d for k, d in OVR.items() if k.startswith('hu__') and k != kulcs] + ([mentett] if mentett else [])
            pg, errs2 = await oldal(br, view, docs2)
            ujra = await pg.evaluate(ALL)
            await pg.evaluate(f"(async()=>{{ {js} }})()"); await pg.wait_for_timeout(2000)
            valtas = await pg.evaluate(ALL)
            await pg.close()
            ok = (szerk['bevSzerk'] and (szerk['vezSzerk'] or elotte['fej'] == 0) and ujra['bev'] == 1 and valtas['bev'] == 1 and valtas['proba'] >= 1
                  and (ujra['proba'] == 2 or (elotte['fej'] == 0 and ujra['proba'] == 1)) and ujra['fej'] == elotte['fej'] and ujra['elso'] == 'H2' and not errs and not errs2)
            rossz += (not ok)
            out[view] = {'ok': ok, 'elotte': elotte, 'szerk': szerk, 'utana': utana, 'ujra': ujra, 'valtas': valtas, 'hibak': errs + errs2}
            print(view, 'OK' if ok else 'HIBA', json.dumps({'szerk': szerk, 'ujra': ujra, 'valtas': valtas, 'hibak': errs + errs2}, ensure_ascii=False)[:700])
        await br.close()
    json.dump(out, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('hibás:', rossz)

asyncio.run(main())
