import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page(viewport={'width':1400,'height':1000})
        errs=[]; pg.on('pageerror',lambda e: errs.append(str(e)))
        await pg.goto('http://localhost:8767/index.html#haztulajdon'); await pg.wait_for_timeout(6000)
        await pg.evaluate("HAZEV='1942'; viewHaz()"); await pg.wait_for_timeout(3000)
        await pg.evaluate("document.querySelector('table.forrastab').scrollIntoView()"); await pg.wait_for_timeout(500)
        await pg.screenshot(path='/tmp/n032_tab.png')
        await pg.evaluate("document.querySelector('.forrasbev ol').scrollIntoView()"); await pg.wait_for_timeout(500)
        await pg.screenshot(path='/tmp/n032_szab.png')
        print([e for e in errs if 'DOCTYPE' not in e])
        await b.close()
asyncio.run(main())
