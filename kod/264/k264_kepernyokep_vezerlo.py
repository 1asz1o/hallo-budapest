import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(channel='chrome', args=['--use-gl=swiftshader', '--enable-unsafe-swiftshader'])
        for js, ev in [("HAZMOD='racs'; RACS=200; HAZEV='1933'; viewHaz()", '1933'), ("HAZMOD='racs'; RACS=500; HAZEV='1942'; viewHaz()", '1942')]:
            ctx = await b.new_context(viewport={'width': 1500, 'height': 1100}); pg = await ctx.new_page()
            await pg.goto('http://localhost:8782/index.html#haztulajdon', timeout=90000); await pg.wait_for_timeout(6000)
            await pg.evaluate(f"(async()=>{{ {js}; }})()"); await pg.wait_for_timeout(4000)
            await pg.locator('#ctrl').screenshot(path=f'/tmp/k264c_{ev}.png'); await ctx.close()
        await b.close()
asyncio.run(main())
