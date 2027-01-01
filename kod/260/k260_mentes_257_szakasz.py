import asyncio, json, sys
from playwright.async_api import async_playwright
PORT = 8782; MODE = sys.argv[1]; SEED = json.load(open(sys.argv[2]))
PUR = open('/tmp/dp/node_modules/dompurify/dist/purify.min.js').read()
INIT = open('/tmp/t260.py').read().split('INIT = """')[1].split('""" % json.dumps(SEED)')[0] % json.dumps(SEED)
REP = [
 ("Egy korábbi elemzésünk szerint az orvosok és jogászok a legdrágább házakban 1933-as bérjövedelem szerint felülreprezentáltak voltak, 1942-es bérjövedelem szerint már nem. Most ugyanazt a 8&nbsp;724 házat követtük a két címtárban, és megnéztük, mi változott: a bérjövedelem, a tulajdonos, a környék és a kerület.",
  "Egy előzetes vizsgálat szerint (amelyben nem egyztettük a vizsgált házakat) az orvosok és jogászok a legdrágább házakban 1933-as bérjövedelem szerint felülreprezentáltak voltak, 1942-es bérjövedelem szerint már nem. Viszont ha ugyanazt a 8&nbsp;724 házat követjük a két címtárban, és megnézzük, mi változott, a bérjövedelem, a tulajdonos, a környék és a kerület alapján a következő eredményeket kapjuk:"),
 ("túlsúlya a legdrágább ötödben 1,09 → 1,07, illetve", "túlsúlya a legdrágább ötödben szinte változatlan: 1,09 → 1,07, illetve"),
 ("hogy a két régi összevetésben más-más házak", "hogy a régi összevetésben más-más házak"),
 ("házak nem csúsztak érdemben jobban.", "házak nem csúsztak le érdemben jobban."),
 ("sem 1938 előtt, sem utána, sem családon belül, sem más családhoz kerülve.", "sem 1938 előtt, sem utána."),
]
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(channel='chrome', args=['--use-gl=swiftshader', '--enable-unsafe-swiftshader'])
        ctx = await b.new_context(viewport={'width': 1500, 'height': 950})
        await ctx.add_init_script(INIT)
        await ctx.route('**/dompurify@3.5.0/dist/purify.min.js', lambda r: r.fulfill(status=200, content_type='application/javascript', body=PUR))
        pg = await ctx.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
        await pg.goto(f'http://localhost:{PORT}/index.html#ingatlan-valtozasok', timeout=90000); await pg.wait_for_timeout(9000)
        out = {'k257': await pg.evaluate("document.querySelectorAll('#res [data-k257]').length")}
        if MODE == 'ment':
            await pg.evaluate("document.getElementById('edbtn').click()"); await pg.wait_for_timeout(1500)
            out['edit'] = await pg.evaluate("document.body.classList.contains('ed-szerk')")
            out['csere'] = await pg.evaluate("""(rep)=>{ const p=document.querySelector('#res p[data-k257]'); const w=p&&p.closest('[contenteditable="true"]'); if(!w) return 'nincs blokk';
                let h=w.innerHTML; const ok=rep.map(([a,b])=>{ const n=h.split(a).length-1; h=h.split(a).join(b); return n; }); w.innerHTML=h; return {ok, imgs:w.querySelectorAll('img').length, cls:w.className}; }""", REP)
            await pg.evaluate("document.querySelector('#edbar .ok').click()"); await pg.wait_for_timeout(2500)
            out['toast'] = await pg.evaluate("[...document.querySelectorAll('.edtoast')].map(t=>t.textContent)")
            out['db_hibak'] = await pg.evaluate("window.__errs")
            st = json.loads(await pg.evaluate("JSON.stringify(window.__store)"))
            json.dump([{'id': k, 'data': v} for k, v in st.items()], open('/tmp/seed_k257.json', 'w'), ensure_ascii=False)
            d = st.get('hu__ingatlan-valtozasok')
            out['doc'] = {'bajt': len(json.dumps(d, ensure_ascii=False).encode()), 's': [(r['id'], r['k'], len(r['o']), len(r['uj'])) for r in d['s']], 'sz': d.get('sz'), 'v': d.get('v')} if d else None
        else:
            txt = await pg.evaluate("document.querySelector('#res').innerText")
            out['uj_szoveg'] = [s in txt for s in ['amelyben nem egyztettük', 'szinte változatlan: 1,09', 'nem csúsztak le érdemben', 'sem 1938 előtt, sem utána.', 'Részletes tanulmány az adatokkal']]
            out['regi_szoveg_maradt'] = ['Egy korábbi elemzésünk' in txt, 'sem családon belül' in txt]
            out['kepek'] = await pg.evaluate("[...document.querySelectorAll('#res .edsec img')].map(i=>[i.naturalWidth,i.clientWidth,document.getElementById('res').clientWidth])"); out['link'] = await pg.evaluate("(()=>{const a=document.querySelector('#res .edsec a[href*=tanulmany3]'); return a?[a.getAttribute('target'),a.href.slice(-40)]:null})()")
        out['errs'] = errs[:5]
        print(json.dumps(out, ensure_ascii=False))
        await b.close()
asyncio.run(main())
