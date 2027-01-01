import asyncio, json, sys
from playwright.async_api import async_playwright
PORT = int(sys.argv[1]); SEED = json.loads(sys.argv[2]) if len(sys.argv) > 2 else []
PUR = open('/tmp/dp/node_modules/dompurify/dist/purify.min.js').read()
INIT = """(()=>{ const seed=%s; const store={}; seed.forEach(d=>store[d.id]=d.data); const subs=[];
 const snap=()=>({docs:Object.entries(store).map(([id,v])=>({id,data:()=>v}))}); const notify=()=>subs.forEach(cb=>cb(snap()));
 window.__store=store; window.__errs=[];
 const db={ collection:p=>({ onSnapshot:(cb)=>{ subs.push(cb); setTimeout(()=>cb(snap()),50); return ()=>{}; } }),
   doc:p=>({ set:async d=>{ const n=new Blob([JSON.stringify(d)]).size; if(n>262144){ const e={code:'invalid_argument',message:'document over 256 KiB ('+n+' bytes)'}; window.__errs.push(e); throw e; } store[p.split('/')[1]]=JSON.parse(JSON.stringify(d)); setTimeout(notify,10); },
                   delete:async()=>{ delete store[p.split('/')[1]]; setTimeout(notify,10); } }) };
 const user={ isOwner:async()=>true, canEdit:async()=>true, can:async()=>true, id:async()=>'u1' };
 window.claude={ use:async n=>n==='db'?db:n==='user'?user:null }; })();""" % json.dumps(SEED)
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(channel='chrome', args=['--use-gl=swiftshader', '--enable-unsafe-swiftshader'])
        ctx = await b.new_context(viewport={'width': 1500, 'height': 950})
        await ctx.add_init_script(INIT)
        await ctx.route('**/dompurify@3.5.0/dist/purify.min.js', lambda r: r.fulfill(status=200, content_type='application/javascript', body=PUR))
        pg = await ctx.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
        await pg.goto(f'http://localhost:{PORT}/{__import__('os').environ.get('LP','')}index.html#cegek', timeout=90000); await pg.wait_for_timeout(8000)
        out = {}
        out['kep_elotte'] = await pg.evaluate("[...document.querySelectorAll('#res img[data-k259]')].map(i=>i.naturalWidth)")
        if not SEED:
            out['owner'] = await pg.evaluate("document.body.classList.contains('ed-owner')")
            await pg.evaluate("document.getElementById('edbtn').click()"); await pg.wait_for_timeout(1500)
            out['edit'] = await pg.evaluate("document.body.classList.contains('ed-szerk')")
            out['edbtn'] = await pg.evaluate("(()=>{const b=document.getElementById('edbtn'); return b?[b.offsetParent!==null,b.textContent]:null})()")
            out['modositas'] = await pg.evaluate("""(()=>{ const li=document.querySelector('#res ul[data-k259] li'); if(!li) return 'nincs li'; li.append(' TESZT260'); return li.textContent.slice(-40); })()""")
            if not out['edit']:
                print(json.dumps(out, ensure_ascii=False)); await b.close(); return
            await pg.evaluate("document.querySelector('#edbar .ok').click()"); await pg.wait_for_timeout(2500)
            out['toast'] = await pg.evaluate("[...document.querySelectorAll('.edtoast')].map(t=>t.textContent)")
            out['db_hibak'] = await pg.evaluate("window.__errs")
            st = await pg.evaluate("JSON.stringify(window.__store)")
            out['tarolt_bajt'] = len(st.encode()); out['meg_szerk'] = await pg.evaluate("document.body.classList.contains('ed-szerk')")
            out['seed'] = [{'id': k, 'data': v} for k, v in json.loads(st).items()]
        else:
            out['szoveg_benne'] = await pg.evaluate("document.querySelector('#res').innerText.includes('TESZT260')")
            out['kep_utana'] = await pg.evaluate("[...document.querySelectorAll('#res .edsec img')].map(i=>[i.naturalWidth, i.getAttribute('src').slice(0,30)])")
            out['h4_259'] = await pg.evaluate("document.querySelectorAll('#res h4[data-k259]').length")
        out['errs'] = errs[:5]
        if not SEED: json.dump(out.pop('seed'), open(f'/tmp/seed_{PORT}.json', 'w'))
        print(json.dumps(out, ensure_ascii=False))
        await b.close()
asyncio.run(main())
