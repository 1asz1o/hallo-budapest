import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch()
        for lang in ['','en/','de/','fr/']:
            pg=await b.new_page(viewport={'width':1400,'height':900}); miss=[]
            pg.on('response',lambda r: miss.append(r.url) if r.status>=400 else None)
            await pg.goto(f'http://localhost:8767/{lang}index.html#modszer'); await pg.wait_for_timeout(5000)
            mod=await pg.evaluate("(document.body.innerText.match(/(A helymeghatározás alapelve|Principle of location|Grundsatz der Verortung|Principe de localisation)[^\\n]{0,160}/)||['NINCS'])[0]")
            print(lang or 'hu', mod); print('  hiányzó:', sorted(set(u.split('8767/')[1] for u in miss))[:12])
            await pg.close()
        await b.close()
asyncio.run(main())
