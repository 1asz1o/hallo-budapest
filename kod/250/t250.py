import asyncio, json, sys
from playwright.async_api import async_playwright
P = 8771
NUM = {'': lambda x: f'{x:,}'.replace(',', '\u00a0'), 'en/': lambda x: f'{x:,}', 'de/': lambda x: f'{x:,}'.replace(',', '.'), 'fr/': lambda x: f'{x:,}'.replace(',', '\u202f')}
FORR = {'': ['84%-uk hívószám', '57%-ának száma', '11,1%-ra', '34,2%-ra', '43,0%-ra', '19 szakmai ágazat'],
        'en/': ['84% linked', '57% of the 27,325', '11.1%', '34.2%', '43.0%', '19 professional sectors'],
        'de/': ['84 % über', 'bei 57 % der 27.325', '11,1 %', '34,2 %', '43,0 %', '19 Berufsbranchen'],
        'fr/': ['84 % reliées', '57 % des 27 325', '11,1 %', '34,2 %', '43,0 %', '19 secteurs professionnels']}
OPEN = "(()=>{document.querySelectorAll('#res details.forrasbev, #res details.fkw, #res details.fkt').forEach(d=>d.open=true);})()"
IMGS = "[...document.querySelectorAll('#res details.fkt')].map(d=>{const i=d.querySelector('.fkimg img'); const c=d.querySelector('.fkimg'); return [d.querySelector('summary').innerText.slice(0,50), i?i.naturalWidth:null, c?c.innerText.slice(0,140):null];})"
def norm(t): return t.replace('\u00a0', ' ').replace('\u202f', ' ')
async def one(b, L, out):
    pg = await b.new_page(viewport={'width': 1500, 'height': 950}); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)[:160]))
    o = {}
    await pg.goto(f'http://localhost:{P}/{L}index.html#forrasok', timeout=90000); await pg.wait_for_timeout(5000)
    t = norm(await pg.evaluate('document.body.textContent'))
    o['forrasok_hiany'] = [x for x in FORR[L] if norm(x) not in t]
    for v, years in (('haztulajdon', ['1926', '1931', '1938', '1942']), ('cegek-terkep', ['1921'])):
        await pg.goto(f'http://localhost:{P}/{L}index.html#{v}', timeout=90000); await pg.wait_for_timeout(6000)
        for y in years:
            ok = await pg.evaluate(f"(()=>{{const b=[...document.querySelectorAll('#evsel button')].find(x=>x.innerText.trim()==='{y}'); if(b) b.click(); return [!!b,[...document.querySelectorAll('#evsel button')].map(x=>x.innerText.trim())];}})()"); await pg.wait_for_timeout(4000)
            if not ok[0]: o[f'{v}_{y}'] = ['NINCS GOMB', ok[1]]; continue
            await pg.evaluate(OPEN); await pg.wait_for_timeout(2500)
            o[f'{v}_{y}'] = [r for r in await pg.evaluate(IMGS) if r[1] is not None]
    await pg.goto(f'http://localhost:{P}/{L}index.html#ipartopografia', timeout=90000); await pg.wait_for_timeout(6000)
    for y, need in (('1917', [10812, 13013]), ('1936', [9496, 10884]), ('1929', [20336]), ('1949', [2639, 5318])):
        await pg.evaluate(f"(()=>{{const b=[...document.querySelectorAll('#evsel button')].find(x=>x.innerText.trim()==='{y}'); if(b) b.click();}})()"); await pg.wait_for_timeout(4500)
        t = norm(await pg.evaluate("(document.getElementById('res')||document.body).textContent"))
        o[f'ipar_{y}_hiany'] = [n for n in need if norm(NUM[L](n)) not in t]
    o['forro_json'] = await pg.evaluate("fetch('/data/forro_pontok_200.json').then(r=>r.json()).then(d=>Object.keys(d.ev).map(e=>[e,d.ev[e].n]))")
    await pg.goto(f'http://localhost:{P}/{L}index.html#valtozasok', timeout=90000); await pg.wait_for_timeout(7000)
    t = norm(await pg.evaluate("(document.getElementById('res')||document.body).textContent"))
    o['valt_ivbont'] = [n for n in (9496, 10570, 20336) if norm(NUM[L](n)) not in t]
    o['errs'] = errs[:5]; out[L or 'hu'] = o; await pg.close()
async def main():
    out = {}
    async with async_playwright() as p:
        b = await p.chromium.launch(channel='chrome', args=['--use-gl=swiftshader', '--enable-unsafe-swiftshader'])
        await asyncio.gather(*[one(b, L, out) for L in ['', 'en/', 'de/', 'fr/']])
        await b.close()
    json.dump(out, open('/tmp/t250.json', 'w'), ensure_ascii=False, indent=1)
asyncio.run(main())
