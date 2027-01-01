#!/usr/bin/env python3
"""276 – leltár: a jobb oldali panel szakaszai és ábrái nézetenként és idősíkonként, a helyi tükörből.

Használat: python3 k276_leltar.py <port> <kimeneti_json> [nyelvek, pl. hu,en]
A tükörben a lapok a közzétett változattal azonosak; csak olvas, semmit nem módosít.
"""
import asyncio, json, sys
from playwright.async_api import async_playwright

PORT, OUT = sys.argv[1], sys.argv[2]
LANGS = (sys.argv[3] if len(sys.argv) > 3 else 'hu').split(',')
PFX = {'hu': '', 'en': 'en/', 'de': 'de/', 'fr': 'fr/'}

GYUJT = r"""() => {
  const r = document.getElementById('res'); if (!r || r.style.display === 'none') return null;
  const out = []; let cur = null;
  const kep = el => [...(el.tagName === 'IMG' ? [el] : el.querySelectorAll('img'))].map(i => {
      const s = i.getAttribute('src') || ''; return s.startsWith('data:') ? 'data:' + (i.alt || '').slice(0, 70) : s.split('/').pop(); });
  for (const el of r.children) {
    if (el.classList.contains('edrejt')) continue;
    if (el.tagName === 'H2') { out.push({t: 'h2', x: el.textContent.trim()}); continue; }
    if (el.tagName === 'H4') { cur = {t: 'h4', x: el.textContent.replace(/\s+/g, ' ').trim(), k: Object.keys(el.dataset).filter(k => /^k\d+/.test(k)).join(','), img: [], cap: [], n: 0}; out.push(cur); continue; }
    if (el.matches('.idosik')) { out.push({t: 'idosik', x: el.textContent.replace(/\s+/g, ' ').trim().slice(0, 160)}); continue; }
    if (el.matches('details.forrasbev')) { out.push({t: 'forrasbev'}); continue; }
    if (el.tagName === 'DETAILS') { out.push({t: 'details', x: (el.querySelector('summary') || {}).textContent || ''}); }
    const tgt = cur || (out.length && out[out.length - 1].t === 'intro' ? out[out.length - 1] : (out.push({t: 'intro', img: [], cap: [], n: 0}), out[out.length - 1]));
    tgt.img.push(...kep(el));
    if (el.matches('p.abraal,p.abracim')) tgt.cap.push(el.textContent.replace(/\s+/g, ' ').trim().slice(0, 110));
    tgt.n += (el.textContent || '').length;
  }
  return out;
}"""

ALLAPOTOK = [
    ('haztulajdon', [("HAZEV='%s'; await viewHaz(); await brandUpd();" % y, y) for y in ['1926', '1931', '1933', '1938', '1942']]),
    ('ingatlan-valtozasok', [("h42m='%s'; await viewIngValt(); await brandUpd();" % m, m) for m in ['valt', 'v26', 'v31', 'i38']]),
    ('ipartopografia', [("await setEv(%s); await viewIpar(); await brandUpd();" % y, str(y)) for y in [1917, 1929, 1936, 1947, 1948, 1949]]),
    ('valtozasok', [("await viewValt();", 'alap')]),
    ('cegek-terkep', [("CEGEV='%s'; await viewCegTerkep(); await brandUpd();" % y, y) for y in ['1906', '1917', '1921', '1929', '1936', '1941', '1945', '1946', '1947', '1948', '1949', '1950']]),
    ('cegek-valtozasok', [("CEGPAR='%s'; await viewCegValt(); await brandUpd();" % q, q) for q in ['1906→1917', '1929→1936', '1936→1945', '1920–44']]),
    ('cegek', [("await viewCegek();", '1925–35')]),
]


async def main():
    eredmeny = {}
    async with async_playwright() as p:
        b = await p.chromium.launch(channel='chrome', args=['--use-gl=swiftshader', '--enable-unsafe-swiftshader'])
        for lang in LANGS:
            for nezet, allapotok in ALLAPOTOK:
                ctx = await b.new_context(viewport={'width': 1500, 'height': 950})
                pg = await ctx.new_page(); hibak = []
                pg.on('pageerror', lambda e: hibak.append(str(e)[:200]))
                await pg.goto(f'http://localhost:{PORT}/{PFX[lang]}index.html#{nezet}', timeout=120000)
                await pg.wait_for_timeout(9000)
                for js, cimke in allapotok:
                    try:
                        await pg.evaluate(f"(async()=>{{ {js} }})()")
                    except Exception as e:
                        hibak.append(f'{cimke}: {str(e)[:150]}')
                    await pg.wait_for_timeout(3500)
                    adat = await pg.evaluate(GYUJT)
                    eredmeny.setdefault(lang, {}).setdefault(nezet, {})[cimke] = adat
                    print(lang, nezet, cimke, 'szakasz:', sum(1 for x in (adat or []) if x['t'] == 'h4'), flush=True)
                eredmeny[lang][nezet]['_hibak'] = hibak
                await ctx.close()
        await b.close()
    json.dump(eredmeny, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


asyncio.run(main())
