import asyncio, sys
from playwright.async_api import async_playwright
PORT=sys.argv[1]
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(channel='chrome')
        c=await b.new_context(viewport={'width':1300,'height':900})
        init=open('/home/claude/k280/kod/k280_proba_a.py',encoding='utf-8').read()
        pg=await c.new_page()
        await pg.add_init_script(script="window.claude={use:async n=>n==='db'?{collection:()=>({onSnapshot:cb=>{cb({docs:[]});}}),doc:p=>({set:async d=>{},delete:async()=>{}})}:null};")
        await pg.route('https://cdn.jsdelivr.net/npm/dompurify@3.5.0/dist/purify.min.js', lambda r: r.fulfill(path='/tmp/dp/node_modules/dompurify/dist/purify.min.js', content_type='application/javascript'))
        for L,n in (('de/','3.3'),('','4.2'),('fr/','1.3')):
            await pg.goto(f'http://localhost:{PORT}/{L}index.html#ipartopografia',wait_until='load'); await pg.wait_for_timeout(5000)
            el=pg.locator('#res figure, #res .abra, #res img').filter(has=pg.locator(f'img[src*="{n}"]')) if False else None
            h=await pg.evaluate("""(k)=>{const h4=[...document.querySelectorAll('#res [data-edabra]')].find(e=>e.getAttribute('data-edabra').includes(' '+k+'.')||e.getAttribute('data-edabra').startsWith(k));
              if(!h4) return null; h4.scrollIntoView({block:'start'}); let e=h4.nextElementSibling, im=null; for(let i=0;i<8&&e&&!im;i++){im=e.tagName==='IMG'?e:e.querySelector('img'); e=e.nextElementSibling;}
              return h4.getAttribute('data-edabra')+' '+(im?im.naturalWidth+'x'+im.naturalHeight+' '+(im.getAttribute('src')||'').slice(0,22):'nincs kép');}""", n)
            print(L or 'hu', n, h)
            await pg.wait_for_timeout(1200)
            await pg.screenshot(path=f'/home/claude/k280/kep_{(L or "hu").strip("/")}.png')
        await b.close()
asyncio.run(main())
