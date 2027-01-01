import asyncio, json
from playwright.async_api import async_playwright
PUR = open('/tmp/dp/node_modules/dompurify/dist/purify.min.js').read()
def init(seed): return """(()=>{ const seed=%s; const store={}; seed.forEach(d=>store[d.id]=d.data); const subs=[];
 const snap=()=>({docs:Object.entries(store).map(([id,v])=>({id,data:()=>v}))}); const notify=()=>subs.forEach(cb=>cb(snap()));
 window.__store=store; window.__errs=[];
 const db={ collection:p=>({ onSnapshot:(cb)=>{ subs.push(cb); setTimeout(()=>cb(snap()),50); return ()=>{}; } }),
   doc:p=>({ set:async d=>{ const n=new Blob([JSON.stringify(d)]).size; if(n>262144){ const e={code:'invalid_argument',message:'over 256 KiB ('+n+')'}; window.__errs.push(e); throw e; } store[p.split('/')[1]]=JSON.parse(JSON.stringify(d)); setTimeout(notify,10); },
                   delete:async()=>{ delete store[p.split('/')[1]]; setTimeout(notify,10); } }) };
 const user={ isOwner:async()=>true, canEdit:async()=>true, can:async()=>true, id:async()=>'u1' };
 window.claude={ use:async n=>n==='db'?db:n==='user'?user:null }; })();""" % json.dumps(seed)
async def futas(b, seed):
    ctx = await b.new_context(viewport={'width': 1500, 'height': 1000}); await ctx.add_init_script(init(seed))
    await ctx.route('**/dompurify@3.5.0/dist/purify.min.js', lambda r: r.fulfill(status=200, content_type='application/javascript', body=PUR))
    pg = await ctx.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
    await pg.goto('http://localhost:8782/index.html#haztulajdon', timeout=90000); await pg.wait_for_timeout(8000)
    return ctx, pg, errs
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(channel='chrome', args=['--use-gl=swiftshader', '--enable-unsafe-swiftshader'])
        ctx, pg, errs = await futas(b, [])
        await pg.evaluate("document.getElementById('edbtn').click()"); await pg.wait_for_timeout(1500)
        print('szerk mód:', await pg.evaluate("document.body.classList.contains('ed-szerk')"))
        print(await pg.evaluate("""(()=>{ const im=document.querySelector('#res img[data-k270]'); const li=im.closest('li'); li.querySelector('b').after(' TESZT270'); return li.textContent.slice(0,60); })()"""))
        await pg.evaluate("document.querySelector('#edbar .ok').click()"); await pg.wait_for_timeout(2500)
        st = await pg.evaluate("JSON.stringify(window.__store)")
        print('db hibák:', await pg.evaluate("window.__errs"), '| tárolt bájt:', len(st.encode()), '| edimg jel benne:', 'data:,edimg-' in st, '| base64 benne:', 'base64,' in st, '| hibák:', errs)
        seed = [{'id': k, 'data': v} for k, v in json.loads(st).items()]
        await ctx.close()
        ctx, pg, errs = await futas(b, seed)
        r = await pg.evaluate("""(()=>{ const t=document.querySelector('#res').innerText.includes('TESZT270'); const ims=[...document.querySelectorAll('#res .edsec img')].map(i=>[i.naturalWidth, i.getAttribute('src').slice(0,25)]); return {t, ims}; })()""")
        print('újratöltés után:', r, errs)
        await ctx.close(); await b.close()
asyncio.run(main())
