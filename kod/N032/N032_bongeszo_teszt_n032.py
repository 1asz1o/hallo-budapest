import asyncio, sys
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); 
        for lang in ['','en/','de/','fr/']:
            pg=await b.new_page(viewport={'width':1400,'height':900})
            errs=[]; pg.on('pageerror',lambda e: errs.append(str(e)))
            await pg.goto(f'http://localhost:8767/{lang}index.html#haztulajdon'); await pg.wait_for_timeout(6000)
            out=[]
            for ev in ['1926','1931','1933','1942']:
                await pg.evaluate(f"HAZEV='{ev}'; viewHaz()"); await pg.wait_for_timeout(2500)
                n=await pg.evaluate("(typeof H42!=='undefined'&&H42&&H42.features)?H42.features.length:-1")
                out.append(f'{ev}:{n}')
            await pg.evaluate("location.hash='#ingatlan-valtozasok'"); await pg.wait_for_timeout(2500)
            for m in ['valt','v26','v31','i38']:
                await pg.evaluate(f"h42m='{m}'; viewIngValt? viewIngValt(): null") if False else None
                r=await pg.evaluate(f"""(()=>{{ const el=[...document.querySelectorAll('input[name=h42m]')].find(i=>i.value==='{m}'); if(el){{el.checked=true; el.dispatchEvent(new Event('change'));}} return !!el; }})()""")
                await pg.wait_for_timeout(2500)
                n=await pg.evaluate("(typeof H42!=='undefined'&&H42&&H42.features)?H42.features.length:-1")
                txt=await pg.evaluate("document.getElementById('res').innerText.slice(0,160).replace(/\\n/g,' ')")
                out.append(f'{m}:{r}:{n}')
            await pg.evaluate("location.hash='#modszer'"); await pg.wait_for_timeout(1500)
            mod=await pg.evaluate("(document.getElementById('res').innerText.match(/(A helymeghatározás alapelve|Principle of location|Grundsatz der Verortung|Principe de localisation)[^\\n]{0,120}/)||['NINCS'])[0]")
            print(lang or 'hu', ' '.join(out)); print('   módszer:', mod)
            if lang=='':
                await pg.evaluate("location.hash='#haztulajdon'"); await pg.wait_for_timeout(2000)
                await pg.evaluate("HAZEV='1931'; viewHaz()"); await pg.wait_for_timeout(2500)
                bev=await pg.evaluate("(document.getElementById('res').innerText.match(/Hely:[^\\n]{0,200}/)||['NINCS'])[0]")
                print('   bevezető:', bev)
                tab=await pg.evaluate("[...document.querySelectorAll('table.forrastab tr')].map(r=>r.innerText.replace(/\\t/g,' | ').slice(0,140)).join('\\n')")
                print(tab)
                await pg.screenshot(path='/tmp/n032_haz31.png')
            print('   oldalhibák:', [e for e in errs][:3], len(errs))
            await pg.close()
        await b.close()
asyncio.run(main())
