import asyncio, sys
from playwright.async_api import async_playwright
DPUR='/tmp/dp/node_modules/dompurify/dist/purify.min.js'
async def main():
    async with async_playwright() as p:
        br=await p.chromium.launch(channel='chrome')
        for L in ['','en/']:
            for v in ['haztulajdon','ingatlan-valtozasok','cegek-terkep','cegek','technika','varos']:
                pg=await br.new_page(viewport={'width':1500,'height':950}); errs=[]
                pg.on('pageerror',lambda e: errs.append(str(e)[:160]))
                await pg.add_init_script(script="window.claude={use:async n=>n==='db'?{collection:()=>({onSnapshot:cb=>{cb({docs:[]});}}),doc:p=>({set:async d=>{},delete:async()=>{}})}:null};")
                await pg.route('https://cdn.jsdelivr.net/npm/dompurify@3.5.0/dist/purify.min.js', lambda r: r.fulfill(path=DPUR, content_type='application/javascript'))
                await pg.goto(f'http://localhost:{sys.argv[1]}/{L}index.html#{v}',wait_until='load'); await pg.wait_for_timeout(4000)
                n=await pg.evaluate("document.querySelectorAll('#res [data-edabra]').length")
                print(L or 'hu', v, 'ábraszám', n, 'hiba', errs[:2]); await pg.close()
        await br.close()
asyncio.run(main())
