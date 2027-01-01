import asyncio, sys
from playwright.async_api import async_playwright
STUB="window.claude={use:async n=>n==='db'?{collection:()=>({onSnapshot:cb=>{cb({docs:[]});}}),doc:p=>({set:async d=>{},delete:async()=>{}})}:null};"
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(channel='chrome'); pg=await b.new_page(viewport={'width':1400,'height':1000}); await pg.add_init_script(script=STUB)
    await pg.route('https://cdn.jsdelivr.net/npm/dompurify@3.5.0/dist/purify.min.js', lambda r: r.fulfill(path='/tmp/dp/node_modules/dompurify/dist/purify.min.js', content_type='application/javascript'))
    for L in ['','en/','de/','fr/']:
      for v in ['ipartopografia','valtozasok','haztulajdon','cegek']:
        await pg.goto(f'http://localhost:{sys.argv[1]}/{L}index.html#{v}',wait_until='load'); await pg.wait_for_timeout(4000)
        s=await pg.evaluate("()=>[...document.getElementById('res').children].slice(0,6).map(e=>e.tagName+(e.className?'.'+String(e.className).split(' ').join('.'):'')+(e.classList.contains('idosik')&&!e.classList.contains('forrasbev')?'['+(e.querySelector('.k')?.textContent||'')+']':'')).join(' > ')")
        print((L or 'hu/'), v, '|', s)
    await b.close()
asyncio.run(main())
