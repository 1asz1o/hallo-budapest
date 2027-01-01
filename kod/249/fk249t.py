import asyncio, json, sys
from playwright.async_api import async_playwright
PORT = 8770
VIEWS = sys.argv[2].split(',') if len(sys.argv)>2 else ['varos', 'technika', 'haztulajdon', 'ingatlan-valtozasok', 'ipartopografia', 'valtozasok', 'cegek-terkep', 'cegek-valtozasok', 'cegek', 'bunos-varos']
LANG = sys.argv[1] if len(sys.argv) > 1 else ''
INFO = """(()=>{ const r=document.getElementById('res'); const w=r&&r.querySelector('.fkw');
 const top=r?[...r.children].map(c=>c.tagName+'.'+(c.getAttribute('class')||'').replace(/ /g,'.')).join(' '):'';
 return {sig:w?w.dataset.fk:null, items:w?[...w.querySelectorAll('details.fkt>summary')].map(s=>s.innerText):[],
   inHaz:!!(w&&w.closest('details.forrasbev:not(.fkb)')), nfkb:r?r.querySelectorAll('details.fkb').length:0, nfkw:r?r.querySelectorAll('.fkw').length:0,
   pos:(()=>{ if(!r||!w) return null; const b=w.closest('details.forrasbev'); const kids=[...r.children]; return [kids.indexOf(b), kids.length]; })(), top}; })()"""

async def one(b, v, res):
    pg = await b.new_page(viewport={'width': 1500, 'height': 950}); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)[:160]))
    pg.on('console', lambda m: errs.append('console:' + m.text[:160]) if m.type == 'warning' and 'fk' in m.text else None)
    await pg.goto(f'http://localhost:{PORT}/{LANG}index.html#{v}', timeout=90000); await pg.wait_for_timeout(6000)
    labs = await pg.evaluate("[...document.querySelectorAll('#evsel button')].filter(x=>x.offsetParent&&!x.classList.contains('fix')&&!x.disabled).map(x=>x.innerText)")
    act = await pg.evaluate("(document.querySelector('#evsel button.on')||{}).innerText||''")
    order = [act] + [l for l in labs if l != act]
    for l in order:
        if l != act:
            await pg.evaluate(f"[...document.querySelectorAll('#evsel button')].find(x=>x.innerText==={json.dumps(l)}).click()")
        await pg.wait_for_timeout(4500)
        res[f'{v} | {l}'] = await pg.evaluate(INFO)
    # első tétel megnyitása: kép betöltődik?
    await pg.evaluate("(()=>{const d=document.querySelector('#res details.forrasbev'); if(d) d.open=true; const w=document.querySelector('#res details.fkw'); if(w) w.open=true; const t=document.querySelector('#res details.fkt'); if(t) t.open=true;})()")
    await pg.wait_for_timeout(2500)
    res[f'{v} | _img'] = await pg.evaluate("(()=>{const i=document.querySelector('#res details.fkt[open] .fkimg img'); return i?[i.naturalWidth,i.naturalHeight]:document.querySelector('#res details.fkt[open]')?.innerText.slice(0,120)})()")
    res[f'{v} | _errs'] = errs
    await pg.close()

async def main():
    res = {}
    async with async_playwright() as p:
        b = await p.chromium.launch(channel='chrome', args=['--use-gl=swiftshader', '--enable-unsafe-swiftshader'])
        sem = asyncio.Semaphore(3)
        async def w(v):
            async with sem:
                try: await one(b, v, res)
                except Exception as e: res[f'{v} | HIBA'] = str(e)[:200]
        await asyncio.gather(*[w(v) for v in VIEWS])
        await b.close()
    json.dump(res, open(f'/tmp/fk249t_{LANG.strip("/") or "hu"}.json', 'w'), ensure_ascii=False, indent=1)
asyncio.run(main())
