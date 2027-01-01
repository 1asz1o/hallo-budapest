#!/usr/bin/env python3
"""276 – tükörpróba: a jobb oldali panel szerkezete (bevezető, fejezetek, szakaszok, ábraszámok) nézetenként,
idősíkonként és nyelvenként; a mentett szövegjavítások (panelszoveg) alkalmazása a magyar lapon.

Használat: python3 k276_proba.py <port> <kimenet.json> <panelszoveg.txt> [nyelvek] [nézetek]
Csak olvas; a tükörben nincs adatbázis, ezért a mentett javításokat a próba maga adja át az oldalnak (OVR).
"""
import asyncio, json, sys
from playwright.async_api import async_playwright

PORT, OUT, DBF = sys.argv[1], sys.argv[2], sys.argv[3]
LANGS = (sys.argv[4] if len(sys.argv) > 4 else 'hu,en,de,fr').split(',')
NEZ = sys.argv[5].split(',') if len(sys.argv) > 5 else None
PFX = {'hu': '', 'en': 'en/', 'de': 'de/', 'fr': 'fr/'}
DPUR = '/tmp/dp/node_modules/dompurify/dist/purify.min.js'
OVR = {}
for line in open(DBF, encoding='utf-8'):
    i = line.find('{')
    if i < 0: continue
    try: d = json.loads(line[i:])
    except Exception: continue
    OVR[d['id']] = d['data']

ALLAPOT = [
    ('haztulajdon', [("HAZEV='%s'; await viewHaz(); await brandUpd();" % y, y) for y in ['1926', '1931', '1933', '1938', '1942']]),
    ('ingatlan-valtozasok', [("h42m='%s'; await viewIngValt(); await brandUpd();" % m, m) for m in ['valt', 'v26', 'v31', 'i38']]),
    ('cegek', [("await viewCegek();", '1925–35')]),
    ('ipartopografia', [("await setEv(%s); await viewIpar(); await brandUpd();" % y, str(y)) for y in [1917, 1929, 1948, 1949]]
                       + [("IPABR='dbscan'; await viewIpar(); await brandUpd();", 'dbscan'), ("IPABR='tipus'; await viewIpar(); await brandUpd();", 'tipus')]),
    ('valtozasok', [("VCFORR='sz'; await viewValt(); await brandUpd();", 'sz'), ("VCFORR='tel'; await viewValt(); await brandUpd();", 'tel')]),
    ('cegek-terkep', [("CEG21MOD='racs'; CEGEV='%s'; await viewCegTerkep(); await brandUpd();" % y, y) for y in ['1906', '1921', '1936', '1941', '1949']]
                     + [("CEG21MOD='pont'; CEGEV='1921'; await viewCegTerkep(); await brandUpd();", '1921pont')]),
    ('cegek-valtozasok', [("CEGPAR='%s'; await viewCegValt(); await brandUpd();" % q, q) for q in ['1929→1936', '1906→1950', '1920–44']]),
]

GYUJT = r"""() => {
  const r=document.getElementById('res'); if(!r) return null;
  const out=[]; let fej=null;
  for(const x of r.children){
    const ims=[...(x.tagName==='IMG'?[x]:x.querySelectorAll('img'))].map(im=>(im.getAttribute('src')||'').startsWith('data:')?'data:'+(im.alt||'').slice(0,40):(im.getAttribute('src')||'').split('/').pop());
    const lab=[...(x.hasAttribute('data-edabra')?[x]:[]),...x.querySelectorAll('[data-edabra]')].map(e=>e.getAttribute('data-edabra'));
    const d={t:x.tagName.toLowerCase(), c:x.className||'', x:(x.tagName==='H3'||x.tagName==='H4'||x.tagName==='H2')?x.textContent.trim().slice(0,90):'', img:ims, lab, n:x.textContent.length};
    if(x.tagName==='H4'&&x.hasAttribute('data-edabra')) d.hlab=x.getAttribute('data-edabra');
    if(x.tagName==='H4'&&x.dataset.nrm) d.nrm=x.dataset.nrm;
    out.push(d);
  }
  const top=[...document.querySelectorAll('#evsel button.on')].map(b=>b.textContent.trim());
  const ctrl=document.getElementById('ctrl'); const sel=[...(ctrl?ctrl.querySelectorAll('select#iva,select#ivb'):[])].map(s=>s.value);
  return {o:out, top, sel, h2:(r.querySelector(':scope>h2')||{}).textContent};
}"""


async def main():
    res = {}
    async with async_playwright() as p:
        br = await p.chromium.launch(channel='chrome', args=['--use-gl=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        for l in LANGS:
            res[l] = {}
            for view, states in ALLAPOT:
                if NEZ and view not in NEZ: continue
                pg = await br.new_page(viewport={'width': 1500, 'height': 950})
                # a mentett javítások: a lap saját adatbázis-útján (window.claude.use('db')), helyi DOMPurifyjal
                docs = [d for k, d in OVR.items() if k.startswith(l + '__')]
                await pg.add_init_script(script="window.__k276docs=" + json.dumps(docs, ensure_ascii=False) + ";"
                    "window.claude={use:async n=>n==='db'?{collection:()=>({onSnapshot:cb=>{ window.__k276cb=cb; cb({docs:window.__k276docs.map(v=>({data:()=>v}))}); }})}:null};")
                await pg.route('https://cdn.jsdelivr.net/npm/dompurify@3.5.0/dist/purify.min.js', lambda r: r.fulfill(path=DPUR, content_type='application/javascript'))
                errs = []
                pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)[:300]))
                pg.on('console', lambda m: m.type == 'error' and errs.append('console: ' + m.text[:300]))
                await pg.goto(f'http://localhost:{PORT}/{PFX[l]}index.html#{view}', wait_until='load', timeout=90000)
                await pg.wait_for_timeout(3500)
                res[l][view] = {}
                for js, nev in states:
                    try:
                        await pg.evaluate(f"(async()=>{{ {js} }})()")
                        await pg.wait_for_timeout(1500)
                        d = await pg.evaluate(GYUJT)
                        d['edsec'] = await pg.evaluate("()=>[...document.querySelectorAll('#res div.edsec')].map(e=>{ let h=e.previousElementSibling; while(h&&h.tagName!=='H4'&&h.tagName!=='H3') h=h.previousElementSibling; return h?h.textContent.trim():null; })")
                        res[l][view][nev] = d
                        print(l, view, nev, 'elem:', len(d['o']), 'címke:', sum(len(x['lab']) for x in d['o']), 'felső:', d['top'], d['sel'], 'mentett:', d['edsec'])
                    except Exception as e:
                        res[l][view][nev] = {'hiba': str(e)[:300]}
                        print(l, view, nev, 'HIBA', str(e)[:200])
                res[l][view]['_hibak'] = errs
                if errs: print('   hibák:', errs[:3])
                await pg.close()
        await br.close()
    json.dump(res, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


asyncio.run(main())
