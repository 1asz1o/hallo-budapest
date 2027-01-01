import asyncio, json
from playwright.async_api import async_playwright
VIEWS = ['varos','technika','haztulajdon','ingatlan-valtozasok','ipartopografia','valtozasok','cegek-terkep','cegek-valtozasok','cegek','bunos-varos','torteneti-terkepek']
Q = """(()=>{ const R=NRM_R, res=document.getElementById('res'); if(!res) return null;
  return {det:res.querySelectorAll(':scope>details.reszl').length,
          h4:[...res.querySelectorAll(':scope>h4')].map(h=>[ (h.dataset.nrm||h.textContent).trim(), R[(h.dataset.nrm||h.textContent).trim()]||'' ])}; })()"""
async def one(b, v, out):
    pg = await b.new_page(viewport={'width': 1500, 'height': 950}); errs=[]
    pg.on('pageerror', lambda e: errs.append(str(e)[:160]))
    await pg.goto(f'http://localhost:8771/index.html#{v}', timeout=90000); await pg.wait_for_timeout(6000)
    nev = await pg.evaluate(f"(document.querySelector('nav a[data-v=\"{v}\"] span:nth-child(2)')||{{}}).innerText||''")
    labs = await pg.evaluate("[...document.querySelectorAll('#evsel button')].filter(x=>x.offsetParent&&!x.disabled).map(x=>x.innerText.trim())")
    act = await pg.evaluate("(document.querySelector('#evsel button.on')||{}).innerText||''")
    r = {'nev': nev.split('\n')[0], 'evek': {}}
    for l in ([act] + [x for x in labs if x != act]) if labs else ['']:
        if l and l != act:
            await pg.evaluate(f"(()=>{{const b=[...document.querySelectorAll('#evsel button')].find(x=>x.innerText.trim()==={json.dumps(l)}); if(b) b.click();}})()")
        await pg.wait_for_timeout(4000)
        r['evek'][l or '-'] = await pg.evaluate(Q)
    r['errs'] = errs[:3]; out[v] = r; await pg.close()
async def main():
    out = {}
    async with async_playwright() as p:
        b = await p.chromium.launch(channel='chrome', args=['--use-gl=swiftshader', '--enable-unsafe-swiftshader'])
        sem = asyncio.Semaphore(3)
        async def w(v):
            async with sem:
                try: await one(b, v, out)
                except Exception as e: out[v] = {'HIBA': str(e)[:200]}
        await asyncio.gather(*[w(v) for v in VIEWS]); await b.close()
    json.dump(out, open('/tmp/t252.json', 'w'), ensure_ascii=False, indent=1)
asyncio.run(main())
