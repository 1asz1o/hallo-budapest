import asyncio, json, sys
from playwright.async_api import async_playwright
DOCS = json.load(open('/tmp/k265_panelszoveg.json', encoding='utf-8'))
PUR = open('/tmp/dp/node_modules/dompurify/dist/purify.min.js').read()
INIT = """(()=>{ const docs=%s; const store={}; for(const k in docs) store['panelszoveg/'+k]=docs[k]; const subs=[];
 const snap=(c)=>({docs:Object.entries(store).filter(([id])=>id.startsWith(c+'/')).map(([id,v])=>({id:id.split('/')[1],data:()=>v}))});
 const db={ collection:c=>({ onSnapshot:(cb)=>{ subs.push([c,cb]); setTimeout(()=>cb(snap(c)),50); return ()=>{}; } }),
   doc:p=>({ set:async d=>{ store[p]=JSON.parse(JSON.stringify(d)); setTimeout(()=>subs.forEach(([c,cb])=>cb(snap(c))),10); }, delete:async()=>{ delete store[p]; } }) };
 const user={ isOwner:async()=>true, canEdit:async()=>true, can:async()=>true, id:async()=>'u1' };
 window.claude={ use:async n=>n==='db'?db:n==='user'?user:n==='sample'?(async()=>({text:'ok'})):null }; })();""" % json.dumps(DOCS, ensure_ascii=False)
async def probe(pg):
    try: return await asyncio.wait_for(pg.evaluate("({view:VIEW, edsec:document.querySelectorAll('#res .edsec').length, owner:document.body.classList.contains('ed-owner')})"), 15)
    except asyncio.TimeoutError: return 'LEFAGYOTT (15 s alatt nem válaszolt)'
async def main():
    lang = sys.argv[1] if len(sys.argv) > 1 else ''
    async with async_playwright() as p:
        b = await p.chromium.launch(channel='chrome', args=['--use-gl=swiftshader', '--enable-unsafe-swiftshader'])
        for hsh in ['', '#haztulajdon', '#ingatlan-valtozasok', '#technika', '#torteneti-terkepek']:
            ctx = await b.new_context(viewport={'width': 1500, 'height': 950}); await ctx.add_init_script(INIT)
            await ctx.route('**/dompurify@3.5.0/dist/purify.min.js', lambda r: r.fulfill(status=200, content_type='application/javascript', body=PUR))
            pg = await ctx.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
            try: await pg.goto(f'http://localhost:8782/{lang}index.html{hsh}', timeout=60000)
            except Exception as e: print(hsh, 'goto hiba', str(e)[:200]); await ctx.close(); continue
            await pg.wait_for_timeout(9000)
            print(lang or 'hu', hsh or '(nyito)', await probe(pg), errs[:3], flush=True)
            await ctx.close()
        await b.close()
asyncio.run(main())
