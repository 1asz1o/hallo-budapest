#!/usr/bin/env python3
"""276 – 2. szakasz: Ipartopográfia és Ipar → Változások.

Az 1. szakasz lapjaira épül: a K276 fejezettérképet bővíti (Ipartopográfia: hat fejezet, a „Tíz idősík együtt”
egyben, a Városrészek felemelkedése a záró fejezetben, a nagyüzemek körüli kisvállalkozások a Szomszédság
fejezetben; Ipar → Változások: bevezető), és a felső évsávot az Ipar → Változásokon is megjeleníti, a két
összevetett év kiemelésével.

Használat: python3 honlap_fix276_2.py <forrás_mappa (1. szakasz)> <cél_mappa>
"""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from k276_szovegek import CIMKE, BEV2, FEJ2

SRC, DST = sys.argv[1], sys.argv[2]
LAPOK = {'hu': 'index.html', 'en': 'en/index.html', 'de': 'de/index.html', 'fr': 'fr/index.html'}


def egy(t, old, new, n=1):
    c = t.count(old)
    assert c == n, (c, old[:120])
    return t.replace(old, new)


def epit(l, t):
    C = CIMKE[l]
    m = re.search(r'const K276=(\{.*?\});\n', t)
    cfg = json.loads(m.group(1))
    # Ipartopográfia szakaszcímei (a sablonból, az ábraszám-előtag nélkül)
    i = t.index('async function viewIpar(){'); j = t.index('abraSzam(r);', i)
    hs = [re.sub(r'<[^>]+>', '', x.group(1)).strip() for x in re.finditer(r'<h4[^>]*>(.*?)</h4>', t[i:j])]
    assert len(hs) == 19 and all('${' not in h for h in hs), hs
    K273 = re.search(r"const K273=\{cim:'([^']*)'", t).group(1)
    n054 = [re.sub(r'<[^>]+>', '', x).strip() for x in re.findall(r'<h4[^>]*>(.*?)</h4>', cfg['inj']['ipartopografia'])]
    assert len(n054) == 3
    B = BEV2(l)

    def bev(view):
        x = B[view]
        return (f'<span class="bevc">{C["cim"]}</span><p><b>{C["q"]}</b> {x["q"]}</p><p><b>{C["f"]}</b> {x["f"]}</p>'
                f'<p><b>{C["m"]}</b> {x["m"]}</p><p><b>{C["e"]}</b> {x["e"]}</p><p class="muted"><b>{C["k"]}</b> {x["k"]}</p>')
    kioszt = [
        [[hs[18], ['1.1']], [hs[15], ['1.2']], [hs[14], ['1.3']], [hs[16], ['1.4']], [hs[17], ['1.5']]],
        [[hs[4], ['2.1']], [hs[9], []], [hs[10], ['2.2']], [hs[11], ['2.3']], [hs[12], []]],
        [[hs[8], ['3.1']], [n054[0], ['3.2']], [n054[1], ['3.3']], [n054[2], ['3.4']]],
        [[hs[2], []], [hs[3], ['4.1']], [hs[5], ['4.2']], [hs[6], ['4.3']], [hs[7], ['4.4']]],
        [[hs[1], []], [hs[13], []]],
        [[K273, ['6.1']]],
    ]
    fej = [{'n': str(k), 'c': c, 'v': v, 's': s} for k, ((c, v), s) in enumerate(zip(FEJ2['ipartopografia'][l], kioszt), 1)]
    cfg['v']['ipartopografia'] = {'bev': bev('ipartopografia'), 'fo': None, 'fej': fej}
    cfg['v']['valtozasok'] = {'bev': bev('valtozasok'), 'fo': None, 'fej': []}
    for k in n054:
        cfg['r'].pop(k, None)
    t = t[:m.start(1)] + json.dumps(cfg, ensure_ascii=False) + t[m.end(1):]
    kt = [(l, 'ipartopografia', f['n'] + '. ' + f['c'], k, ', '.join(lab)) for f in fej for k, lab in f['s']]
    # ---- Ipar → Változások: a felső évsáv látszik, a két összevetett év kiemelve ----
    t = egy(t, "s.style.display=valt?'none':'';", "s.style.display='';")
    t = egy(t, "(valt&&VCSEL&&VCSEL.has(r.ev))", "(valt&&(VCFORR==='sz'?IVPAR:(VCPAR||[])).includes(r.ev))")
    t = egy(t, "(mozgo||valt)&&!(ip&&!IPAR_EVEK.includes(r.ev))?'':'fix'",
            "(mozgo||valt)&&!((ip||(valt&&VCFORR==='sz'))&&!IPAR_EVEK.includes(r.ev))?'':'fix'")
    t = egy(t, "if(VIEW==='valtozasok'){ if(VCSEL.has(ev)){ if(VCSEL.size>2) VCSEL.delete(ev); } else VCSEL.add(ev); viewValt(); brandUpd(); return; }",
            "if(VIEW==='valtozasok'){ const sz=VCFORR==='sz'; if(sz&&!IPAR_EVEK.includes(ev)) return; let [a,b]=sz?IVPAR:(VCPAR||[ev,ev]); "
            "if(ev<a) a=ev; else if(ev>b) b=ev; else if(ev!==a&&ev!==b){ if(ev-a<=b-ev) a=ev; else b=ev; } if(a>=b) return; "
            "if(sz) IVPAR=[a,b]; else VCPAR=[a,b]; viewValt(); brandUpd(); return; }   /* 276: a felső sáv az alsó / felső időhatárt állítja */")
    return t, kt


def main():
    os.makedirs(DST, exist_ok=True)
    kt = []
    for l, p in LAPOK.items():
        t = open(os.path.join(SRC, p), encoding='utf-8').read()
        u, k = epit(l, t)
        os.makedirs(os.path.dirname(os.path.join(DST, p)) or DST, exist_ok=True)
        open(os.path.join(DST, p), 'w', encoding='utf-8').write(u)
        kt += k
        print(l, 'kész', len(t), '→', len(u))
    json.dump(kt, open(os.path.join(DST, 'k276_kulcstabla_2.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)


main()
