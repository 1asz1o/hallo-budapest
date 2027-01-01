import asyncio, sys
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--use-gl=swiftshader', '--enable-unsafe-swiftshader', '--no-sandbox'])
        for lang in ['']:
            pg = await b.new_page(viewport={'width': 1400, 'height': 900}); errs = []
            pg.on('pageerror', lambda e: errs.append(str(e)+' '+(e.stack or '')[:400]))
            pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
            await pg.goto(f'http://localhost:8765/{lang}index.html'); await pg.wait_for_timeout(9000)
            await pg.fill('#q', 'Dreher'); await pg.wait_for_timeout(1500)
            n = await pg.eval_on_selector_all('#hits [data-r]', 'e=>e.length'); print(lang or 'hu', 'rt-találat', n)
            if n:
                await pg.click('#hits [data-r]'); await pg.wait_for_timeout(3500)
                print(' popup:', (await pg.eval_on_selector('.maplibregl-popup', 'e=>e.innerText'))[:600].replace('\n', ' | '))
                print(' rtp vis:', await pg.evaluate("map.getLayoutProperty('rtp','visibility')"), await pg.evaluate("JSON.stringify(map.getFilter('rtp'))"))
            await pg.fill('#q', 'Pallas'); await pg.wait_for_timeout(1200)
            print(' Pallas:', await pg.eval_on_selector_all('#hits [data-r]', 'e=>e.map(x=>x.innerText.replace(/\\n/g," / "))'))
            await pg.screenshot(path=f'/tmp/t229_{lang.strip("/") or "hu"}.png')
            print(' hibák:', errs[:5]); await pg.close()
        await b.close()
asyncio.run(main())
