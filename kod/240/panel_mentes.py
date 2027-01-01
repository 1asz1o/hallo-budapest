import asyncio, json, sys
from playwright.async_api import async_playwright
VIEWS=['varos','technika','haztulajdon','ingatlan-valtozasok','ipartopografia','valtozasok','cegek-terkep','cegek-valtozasok','cegek','bunos-varos','torteneti-terkepek','tervezett','forrasok','modszer']
JS=open(__import__('os').path.join(__import__('os').path.dirname(__file__),'panel_mentes.js')).read()
MISS=set()
async def stable(pg, prev=None, maxs=14):
    last=None; same=0
    for _ in range(int(maxs/0.5)):
        t = await pg.evaluate(JS)
        if t and t!=prev:
            if t==last: same+=1
            else: same=0
            if same>=3: return t
        last=t; await pg.wait_for_timeout(500)
    return last or ''
async def one(b, lang, v, res):
    pg = await b.new_page(viewport={'width':1500,'height':950})
    pg.on('response', lambda r: MISS.add(r.url.split('8765/')[1]) if r.status==404 else None)
    await pg.goto(f'http://localhost:8765/{lang}index.html#{v}'); await pg.wait_for_timeout(6000)
    t0 = await stable(pg)
    labs = await pg.evaluate("[...document.querySelectorAll('#evsel button')].filter(x=>x.offsetParent&&!x.classList.contains('fix')&&!x.disabled).map(x=>x.innerText)")
    act = await pg.evaluate("(document.querySelector('#evsel button.on')||{}).innerText||''")
    res[f'{v} | {act}'] = t0; prev=t0
    for k,l in enumerate(labs):
        if l==act: continue
        await pg.locator('#evsel button', has_text=l).filter(has_not=pg.locator('xx')).first.click()
        t = await stable(pg, prev); res[f'{v} | {l}'] = t; prev=t
    await pg.close()
async def main(lang):
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--use-gl=swiftshader','--enable-unsafe-swiftshader','--no-sandbox'])
        res={}; sem=asyncio.Semaphore(4)
        async def run(v):
            async with sem:
                try: await one(b, lang, v, res)
                except Exception as e: res[v+' | HIBA']=str(e)
                print(v, 'kész', flush=True)
        await asyncio.gather(*[run(v) for v in VIEWS])
        json.dump(res, open(f'/tmp/p2_{lang.strip("/") or "hu"}.json','w'), ensure_ascii=False, indent=0)
        json.dump(sorted(MISS),open('/tmp/miss404.json','w')); print(len(MISS),'404')
        await b.close()
asyncio.run(main(sys.argv[1] if len(sys.argv)>1 else ''))
