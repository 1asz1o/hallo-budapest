import asyncio, json, sys
from playwright.async_api import async_playwright
DPUR='/tmp/dp/node_modules/dompurify/dist/purify.min.js'
docs=[]
for line in open('/home/claude/k278/panelszoveg_278.txt',encoding='utf-8'):
    if '{' in line:
        o=json.loads(line[line.find('{'):])
        if o['id'].startswith('hu__'): docs.append(o['data'])
async def main():
    async with async_playwright() as p:
        br=await p.chromium.launch(channel='chrome')
        pg=await br.new_page(viewport={'width':1500,'height':950})
        await pg.add_init_script(script="window.__d="+json.dumps(docs,ensure_ascii=False)+";window.claude={use:async n=>n==='db'?{collection:()=>({onSnapshot:cb=>{cb({docs:window.__d.map(v=>({data:()=>v}))});}}),doc:p=>({set:async d=>{},delete:async()=>{}})}:null};")
        await pg.route('https://cdn.jsdelivr.net/npm/dompurify@3.5.0/dist/purify.min.js', lambda r: r.fulfill(path=DPUR, content_type='application/javascript'))
        await pg.goto('http://localhost:8776/index.html#haztulajdon',wait_until='load'); await pg.wait_for_timeout(4000)
        for y in ['1926','1931','1933','1938','1942']:
            await pg.evaluate(f"(async()=>{{ HAZEV='{y}'; await viewHaz(); await brandUpd(); }})()"); await pg.wait_for_timeout(1500)
            print(y, await pg.evaluate("()=>[...document.querySelectorAll('#res div.edsec')].map(e=>(e.dataset.edk||'').slice(0,30))"))
        await br.close()
asyncio.run(main())
