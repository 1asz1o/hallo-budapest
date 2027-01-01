import asyncio, sys
from playwright.async_api import async_playwright
STUB="window.claude={use:async n=>n==='db'?{collection:()=>({onSnapshot:cb=>{cb({docs:[]});}}),doc:p=>({set:async d=>{},delete:async()=>{}})}:null};"
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(channel='chrome'); pg=await b.new_page(viewport={'width':1400,'height':1000}); await pg.add_init_script(script=STUB)
    await pg.route('https://cdn.jsdelivr.net/npm/dompurify@3.5.0/dist/purify.min.js', lambda r: r.fulfill(path='/tmp/dp/node_modules/dompurify/dist/purify.min.js', content_type='application/javascript'))
    await pg.goto(f'http://localhost:{sys.argv[1]}/index.html#ipartopografia',wait_until='load'); await pg.wait_for_timeout(5000)
    await pg.evaluate("()=>{const p=[...document.querySelectorAll('#res p.muted')].find(p=>p.querySelectorAll('a[download]').length===3); if(p) p.scrollIntoView({block:'center'});}")
    await pg.wait_for_timeout(800); await pg.screenshot(path='kep_letoltes.png')
    await pg.evaluate("()=>document.getElementById('res').scrollTo(0,0)"); await pg.wait_for_timeout(500); await pg.screenshot(path='kep_teteje.png')
    await b.close()
asyncio.run(main())
