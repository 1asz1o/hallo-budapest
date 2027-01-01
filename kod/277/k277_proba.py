#!/usr/bin/env python3
"""277 – tükörpróba: a pontosított szövegek és az újrarajzolt K257-ábrák megjelennek-e a négy nyelven;
a magyar lapon a mentett szövegjavítás (panelszoveg/hu__ingatlan-valtozasok) továbbra is érvényesül-e.
Használat: python3 k277_proba.py <port> <panelszoveg jsonl> <képernyőkép-mappa>
"""
import asyncio, json, sys
from playwright.async_api import async_playwright

PORT, DBF, SHOT = sys.argv[1:4]
PFX = {'hu': '', 'en': 'en/', 'de': 'de/', 'fr': 'fr/'}
DPUR = '/tmp/dp/node_modules/dompurify/dist/purify.min.js'
OVR = {}
for line in open(DBF, encoding='utf-8'):
    i = line.find('{')
    if i >= 0:
        d = json.loads(line[i:]); OVR[d['id']] = d['data']

VAN = {
 'hu': {'ingatlan-valtozasok': ['A tulajdonosváltás nem rontotta a ház helyét a bérjövedelem-rangsorban.', 'egyik intervallum sem zárja ki a nullát',
        'érdemben nem romlott jobban, mint a többi házé', 'A rangsorbeli helyváltozás felbontása', 'helye a bérjövedelem-rangsorban és lakóik összetétele',
        'A tulajdonosváltás a válság éveiben volt a legélénkebb', 'Hány ház tulajdonosa változott meg?', 'Mikor változott a házak tulajdonosa?',
        'A házak helye a bérjövedelem-rangsorban és lakóik, 1929–1942'],
        'haztulajdon': ['Kik voltak a házak tulajdonosai?', 'egynél több tulajdonosa volt'],
        'ipartopografia': []},
 'en': {'ingatlan-valtozasok': ['A change of owner did not worsen a house’s position in the rental-income ranking.', 'Decomposing the change in ranking position',
        'Position of the houses in the rental-income ranking and their residents, 1929–1942']},
 'de': {'ingatlan-valtozasok': ['Ein Eigentümerwechsel verschlechterte die Stellung eines Hauses in der Mietertragsrangliste nicht.', 'Zerlegung der Veränderung der Ranglistenstellung',
        'Stellung der Häuser in der Mietertragsrangliste und ihre Bewohner, 1929–1942']},
 'fr': {'ingatlan-valtozasok': ['Un changement de propriétaire n’a pas dégradé la position d’un immeuble dans le classement des revenus locatifs.',
        'Décomposition de la variation de la position dans le classement', 'Position des immeubles dans le classement des revenus locatifs et leurs habitants, 1929–1942']},
}
NINCS = {'hu': ['rangvesztés', 'gazdacsere', 'cserélt gazdát', 'cseréltek gazdát', 'csúsztak', 'A csúszás felbontása', 'rangváltozás', 'házak gazdái'],
         'en': ['loss of rank', 'Decomposing the fall', 'rank change'], 'de': ['Rangverlust', 'Zerlegung des Rückgangs', 'Rangänderung'],
         'fr': ['perte de rang', 'Décomposition du recul', 'variation du rang']}

async def main():
    out = {}; hibas = 0
    async with async_playwright() as p:
        br = await p.chromium.launch(channel='chrome', args=['--use-gl=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        for l, nezetek in VAN.items():
            for view, kell in nezetek.items():
                pg = await br.new_page(viewport={'width': 1500, 'height': 950})
                docs = [d for k, d in OVR.items() if k.startswith(l + '__')]
                await pg.add_init_script(script="window.__d=" + json.dumps(docs, ensure_ascii=False) + ";"
                    "window.claude={use:async n=>n==='db'?{collection:()=>({onSnapshot:cb=>{ cb({docs:window.__d.map(v=>({data:()=>v}))}); }})}:null};")
                await pg.route('https://cdn.jsdelivr.net/npm/dompurify@3.5.0/dist/purify.min.js', lambda r: r.fulfill(path=DPUR, content_type='application/javascript'))
                errs = []
                pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)[:300]))
                await pg.goto(f'http://localhost:{PORT}/{PFX[l]}index.html#{view}', wait_until='load', timeout=90000)
                await pg.wait_for_timeout(4000)
                if view == 'ipartopografia':
                    await pg.evaluate("(async()=>{ await setEv(1929); await viewIpar(); await brandUpd(); })()"); await pg.wait_for_timeout(2000)
                    kell = ['lejjebb kerülnek-e vele a szomszédos cellák is?', 'a VI. és a VII. kerületéi lejjebb', 'ötödök közötti visszaesése a szomszédos cellákra átterjedne']
                txt = await pg.evaluate("()=>{ const r=document.getElementById('res'); r.querySelectorAll('details').forEach(d=>d.open=true); return r.innerText; }")
                imgs = await pg.evaluate("()=>[...document.querySelectorAll('#res img')].filter(i=>/rangsorbeli|ranking position|Ranglistenstellung|position dans le classement|eltérése a többi háztól|Difference of each|Abweichung der|Écart de chaque|lépésenként|stepwise|schrittweise|pas à pas/.test(i.alt)).map(i=>[i.alt.slice(0,50),i.naturalWidth,i.naturalHeight,i.complete])")
                edsec = await pg.evaluate("()=>[...document.querySelectorAll('#res div.edsec')].map(e=>e.dataset.edk||'')")
                hiany = [k for k in kell if k not in txt]
                marad = [k for k in NINCS[l] if k in txt]
                ok = not hiany and not marad and not errs
                hibas += (not ok)
                out[f'{l}/{view}'] = {'ok': ok, 'hiany': hiany, 'marad': marad, 'kepek': imgs, 'mentett': edsec, 'hibak': errs[:5]}
                print(l, view, 'OK' if ok else 'HIBA', 'hiány:', hiany, 'marad:', marad, 'képek:', imgs, 'mentett:', edsec, errs[:2])
                if view == 'ingatlan-valtozasok':
                    h = pg.locator('#res h4', has_text={'hu': 'Házak a bérjövedelem-rangsorban', 'en': 'Houses in the rental-income ranking', 'de': 'Häuser in der Mietertragsrangliste', 'fr': 'Les immeubles dans le classement'}[l]).first
                    try:
                        await h.scroll_into_view_if_needed(); await pg.wait_for_timeout(500)
                        await pg.locator('#res').screenshot(path=f'{SHOT}/k277_{l}_ingatlan_valtozasok.png')
                    except Exception as e: print('  képernyőkép:', str(e)[:120])
                await pg.close()
        await br.close()
    json.dump(out, open(f'{SHOT}/k277_proba.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('hibás:', hibas)

asyncio.run(main())
