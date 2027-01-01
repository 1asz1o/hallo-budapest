import asyncio, json
from playwright.async_api import async_playwright
SEED = json.load(open('/tmp/seed_all.json'))
PUR = open('/tmp/dp/node_modules/dompurify/dist/purify.min.js').read()
INIT = open('/tmp/t260.py').read().split('INIT = """')[1].split('""" % json.dumps(SEED)')[0] % json.dumps(SEED)
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(channel='chrome', args=['--use-gl=swiftshader', '--enable-unsafe-swiftshader'])
        ctx = await b.new_context(viewport={'width': 1500, 'height': 950}); await ctx.add_init_script(INIT)
        await ctx.route('**/dompurify@3.5.0/dist/purify.min.js', lambda r: r.fulfill(status=200, content_type='application/javascript', body=PUR))
        out = {}
        for v in ['haztulajdon', 'technika', 'torteneti-terkepek', 'ingatlan-valtozasok']:
            pg = await ctx.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:150]))
            await pg.goto(f'http://localhost:8782/index.html#{v}', timeout=90000); await pg.wait_for_timeout(8000)
            out[v] = {'alkalmazott_blokk': await pg.evaluate("[...document.querySelectorAll('[data-edk]')].map(e=>e.dataset.edk.slice(0,40))"), 'errs': errs[:3]}
            await pg.close()
        print(json.dumps(out, ensure_ascii=False, indent=1)); await b.close()
asyncio.run(main())
