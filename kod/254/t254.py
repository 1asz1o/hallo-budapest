# 254 – a szerkezet-szerkesztő próbája a helyi tükörben (http://localhost:8771), utánzott db-vel és tulajdonossal.
import asyncio, json, sys
from playwright.async_api import async_playwright
MOCK = r"""(()=>{ const KEY='mockdb'; const load=()=>{ try{ return JSON.parse(localStorage.getItem(KEY)||'{}'); }catch(e){ return {}; } };
 const save=o=>localStorage.setItem(KEY,JSON.stringify(o)); const subs=[];
 const snap=()=>({docs:Object.values(load()).map(v=>({data:()=>v}))}); const emit=()=>subs.forEach(cb=>cb(snap()));
 const db={ collection:n=>({ onSnapshot:cb=>{ subs.push(cb); setTimeout(()=>cb(snap()),50); return ()=>{}; } }),
   doc:p=>({ set:async v=>{ const o=load(); o[p]=JSON.parse(JSON.stringify(v)); save(o); setTimeout(emit,10); }, delete:async()=>{ const o=load(); delete o[p]; save(o); setTimeout(emit,10); } }) };
 window.claude={ use: async n=> n==='db'?db:(n==='user'?{isOwner:async()=>true}:null) }; })();"""
ALLAPOT = """(()=>{ const r=document.getElementById('res'); const top=[...r.children];
  return { felso: top.filter(x=>x.tagName==='H4'||x.matches('details.edcsuk,details.edblokk')).map(x=>x.tagName==='H4'?'h4:'+x.dataset.szk:(x.classList.contains('edblokk')?'blokk:'+x.querySelector(':scope>summary').textContent+'['+[...x.querySelectorAll(':scope>h4,:scope>details.edcsuk>h4')].map(h=>h.dataset.szk).join('|')+']':'csuk:'+x.querySelector(':scope>h4').dataset.szk+(x.open?'(nyitva)':''))),
    rejtett: [...r.querySelectorAll('h4.edrejt')].map(h=>[h.dataset.szk, getComputedStyle(h).display]),
    csik: r.querySelectorAll('.edszk').length }; })()"""
async def katt(pg, sel):
    await pg.evaluate(f"document.querySelector({json.dumps(sel)}).click()")
async def main(lang=''):
    out = {}; base = f'http://localhost:8771/{lang}index.html'
    async with async_playwright() as p:
        b = await p.chromium.launch(channel='chrome', args=['--use-gl=swiftshader', '--enable-unsafe-swiftshader'])
        ctx = await b.new_context(viewport={'width': 1500, 'height': 950})
        await ctx.add_init_script(MOCK)
        await ctx.route('**/dompurify@3.5.0/dist/purify.min.js', lambda r: r.fulfill(path='/tmp/dp/node_modules/dompurify/dist/purify.min.js', content_type='application/javascript'))
        pg = await ctx.new_page(); errs = []; out['hibak']=errs
        pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
        try:
          await lepesek(pg, base, out)
        except Exception as e:
          out['KIVETEL'] = str(e)[:300]
        await b.close()
    return out
async def lepesek(pg, base, out):
        await pg.goto(base + '#ipartopografia', timeout=90000); await pg.wait_for_timeout(7000)
        await pg.evaluate("localStorage.removeItem('mockdb')"); await pg.reload(); await pg.wait_for_timeout(7000)
        out['tulaj'] = await pg.evaluate("document.body.classList.contains('ed-owner')")
        out['0_alap'] = await pg.evaluate(ALLAPOT)
        await katt(pg, '#edbtn'); await pg.wait_for_timeout(500)
        out['1_szerk'] = await pg.evaluate(ALLAPOT)
        out['1_csikcimke'] = await pg.evaluate("document.querySelector('.edszk').innerText")
        # 1) a 2. szakasz fel; 2) a 3. csukható (nyitva); 3) a 4. rejtve; 4) az 5. és a 7. közös blokk „Próbablokk”; 5) a 6. csukható
        ks = await pg.evaluate("[...document.querySelectorAll('#res .edszk')].map(d=>d.dataset.k)")
        out['kulcsok'] = ks
        await pg.evaluate("document.querySelectorAll('#res .edszk')[1].querySelector('.fel').click()")
        async def strip(k, js):
            await pg.evaluate(f"(()=>{{ const d=[...document.querySelectorAll('#res .edszk')].find(x=>x.dataset.k==={json.dumps(k)}); {js} }})()")
        await strip(ks[2], "const c=d.querySelector('.cs'); c.checked=true; c.dispatchEvent(new Event('change',{bubbles:true})); const n=d.querySelector('.ny'); n.checked=true; n.dispatchEvent(new Event('change',{bubbles:true}));")
        await strip(ks[3], "const c=d.querySelector('.rj'); c.checked=true; c.dispatchEvent(new Event('change',{bubbles:true}));")
        for k in (ks[4], ks[7]):
            await strip(k, "const i=d.querySelector('.bl'); i.value='Próbablokk'; i.dispatchEvent(new Event('input',{bubbles:true})); i.dispatchEvent(new Event('change',{bubbles:true}));")
        await strip(ks[6], "const c=d.querySelector('.cs'); c.checked=true; c.dispatchEvent(new Event('change',{bubbles:true}));")
        out['2_elonezet_sorrend'] = await pg.evaluate("[...document.querySelectorAll('#res .edszk')].map(d=>d.dataset.k+(d.dataset.blokk?' ▣'+d.dataset.blokk:''))")
        out['2_rejtett_szerk'] = await pg.evaluate("[...document.querySelectorAll('#res h4.edrejt')].map(h=>[h.dataset.szk,getComputedStyle(h).opacity])")
        # szövegjavítás a blokkba kerülő szakaszban
        await pg.evaluate(f"(()=>{{ const d=[...document.querySelectorAll('#res .edszk')].find(x=>x.dataset.k==={json.dumps(ks[7])}); let n=d.nextElementSibling; while(n&&!n.classList.contains('edsec')) n=n.nextElementSibling; n.insertAdjacentHTML('afterbegin','<p>PRÓBASOR 254</p>'); }})()")
        await katt(pg, '#edbar .ok'); await pg.wait_for_timeout(1500)
        out['3_mentve'] = await pg.evaluate(ALLAPOT)
        out['3_db'] = await pg.evaluate("Object.values(JSON.parse(localStorage.getItem('mockdb')||'{}')).map(v=>({kulcs:v.lang+'__'+v.nezet, sz:v.sz, s:(v.s||[]).length}))")
        out['3_proba_lathato'] = await pg.evaluate("(()=>{ const p=[...document.querySelectorAll('#res p')].find(x=>x.textContent==='PRÓBASOR 254'); return p?!!p.closest('details.edblokk'):null; })()")
        await pg.reload(); await pg.wait_for_timeout(8000)
        out['4_ujratoltve'] = await pg.evaluate(ALLAPOT)
        out['4_proba'] = await pg.evaluate("(()=>{ const p=[...document.querySelectorAll('#res p')].find(x=>x.textContent==='PRÓBASOR 254'); return p?!!p.closest('details.edblokk'):null; })()")
        # évváltás után is megmarad?
        labs = await pg.evaluate("[...document.querySelectorAll('#evsel button')].filter(x=>x.offsetParent&&!x.disabled&&!x.classList.contains('on')).map(x=>x.innerText.trim())")
        ev = next((x for x in labs if '1938' in x), next((x for x in labs if '1929' in x), None))
        if ev:
            await pg.evaluate(f"(()=>{{const b=[...document.querySelectorAll('#evsel button')].find(x=>x.innerText.trim()==={json.dumps(ev)}); if(b) b.click();}})()")
            await pg.wait_for_timeout(6000); out['5_masik_ev'] = {'ev': ev, 'hash': await pg.evaluate('location.hash'), **(await pg.evaluate(ALLAPOT))}
        # újra szerkesztés: a csíkok a mentett állapotot mutatják, mégse
        await katt(pg, '#edbtn'); await pg.wait_for_timeout(500)
        out['6_szerk_ujra'] = await pg.evaluate("[...document.querySelectorAll('#res .edszk')].slice(0,9).map(d=>[d.dataset.k,d.querySelector('.cs').checked,d.querySelector('.ny').checked,d.querySelector('.rj').checked,d.querySelector('.bl').value])")
        out['6_edit'] = await pg.evaluate("[!!window.claude, document.body.classList.contains('ed-szerk'), document.querySelectorAll('#res .edsec').length, document.querySelectorAll('#res .edsec[contenteditable=true]').length]")
        # hivatkozás a sávból (prompt nélkül)
        await pg.evaluate("(()=>{ const e=document.querySelector('#res .edsec[contenteditable=true]'); const t=document.createTreeWalker(e,NodeFilter.SHOW_TEXT); let n; while((n=t.nextNode())&&n.textContent.trim().length<6); e.focus(); const r=document.createRange(); r.setStart(n,0); r.setEnd(n,5); const s=getSelection(); s.removeAllRanges(); s.addRange(r); document.dispatchEvent(new Event('selectionchange')); })()")
        await pg.wait_for_timeout(200)
        await pg.evaluate("[...document.querySelectorAll('#edbar .edt')].find(b=>b.dataset.c==='link').click()")
        await pg.wait_for_timeout(200)
        out['7_urlsor'] = await pg.evaluate("(()=>{ const r=document.querySelector('#edbar .edurl'); return r?getComputedStyle(r).display:null; })()")
        await pg.fill('#edbar .edurl input', 'https://example.org/proba254'); await katt(pg, '#edbar .edurl .uok'); await pg.wait_for_timeout(200)
        out['7_link'] = await pg.evaluate("!!document.querySelector('#res .edsec a[href=\"https://example.org/proba254\"]')")
        # visszaállítás: első kattintás csak kérdez
        await katt(pg, '#edbar .rv'); await pg.wait_for_timeout(200)
        out['8_rv1'] = await pg.evaluate("[document.querySelector('#edbar .rv').textContent, Object.keys(JSON.parse(localStorage.getItem('mockdb')||'{}')).length]")
        await katt(pg, '#edbar .no'); await pg.wait_for_timeout(7000)
        out['9_megse_utan'] = await pg.evaluate(ALLAPOT)
lang = sys.argv[1] if len(sys.argv) > 1 else ''
r = asyncio.run(main(lang))
json.dump(r, open(f'/tmp/t254{lang.strip("/")}.json', 'w'), ensure_ascii=False, indent=1)
print(json.dumps(r, ensure_ascii=False, indent=1)[:9000])
