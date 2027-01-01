import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page()
        for n in ['tanulmany1_feldolgozas', 'tanulmany2_besorolas']:
            await pg.goto(f'file:///home/claude/work/kiadas/pub/docs/{n}.html'); await pg.wait_for_timeout(800)
            await pg.pdf(path=f'/home/claude/work/kiadas/pub/docs/{n}.pdf', format='A4', margin=dict(top='18mm', bottom='18mm', left='16mm', right='16mm'), print_background=True)
        await b.close()
asyncio.run(main())
