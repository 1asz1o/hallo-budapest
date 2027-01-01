#!/usr/bin/env python3
"""276 – 3. szakasz: Cégállomány és Cégek → Változások.

A 2. szakasz lapjaira épül. Cégállomány: három fejezet (idősík-ábrák, korai részvénytársaságok minden idősíkon,
az 1941-es cégtelefonkönyv leírása egy helyen); az évpáronkénti változás ábrája innen lekerül. Cégek → Változások:
évpárok (térbeli átrendeződés, városi arányok) és a közjegyzői okiratok külön kapcsolóval; a Cégállomány idősík-ábrái
helyett hivatkozás. A felső évsáv itt is szabad alsó / felső évet állít. Az Ipartopográfián a cégtelefonkönyvről
rövid szöveg marad, a forrásleírás a Cégállományra kerül. A fejezet + sorszámos ábraszám az SVG-ábrákat is számozza.

Használat: python3 honlap_fix276_3.py <forrás_mappa (2. szakasz)> <cél_mappa>
"""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from k276_szovegek import CIMKE, BEV3, FEJ3, SZAKCIM3, C41ROVID, CVLINK, CVCTRL

SRC, DST = sys.argv[1], sys.argv[2]
LAPOK = {'hu': 'index.html', 'en': 'en/index.html', 'de': 'de/index.html', 'fr': 'fr/index.html'}


def egy(t, old, new, n=1):
    c = t.count(old)
    assert c == n, (c, old[:140])
    return t.replace(old, new)


def tiszta(sz):
    assert '${' not in sz and '\\' not in sz and '`' not in sz, sz[:200]
    return sz


def fv_vege(t, i):
    return min(x for x in [t.find('\nasync function ', i + 20), t.find('\nfunction ', i + 20)] if x > 0)


def epit(l, t):
    C = CIMKE[l]
    m = re.search(r'const K276=(\{.*?\});\n', t)
    cfg = json.loads(m.group(1))
    # ---- Ipartopográfia: az 1941-es szakasz rövid szövegre cserélve, az eredeti a Cégállományra ----
    i = t.index('async function viewIpar(){'); j = t.index('abraSzam(r);', i)
    a41 = re.search(r'<h4>([^<]*1941[^<]*)</h4>', t[i:j]); s41 = i + a41.start(); e41 = t.index('<h4', s41 + 4)
    sec41 = tiszta(t[s41:e41]); T41 = a41.group(1)
    t = t[:s41] + f'<h4>{T41}</h4>{C41ROVID[l]}\n   ' + t[e41:]
    c41 = sec41.replace(f'<h4>{T41}</h4>', f'<h4>{SZAKCIM3["c41src"][l]}</h4>', 1)
    # ---- CEGABRA_F ábrák ----
    i = t.index('const CEGABRA_F=['); seg = t[i + len('const CEGABRA_F=['):t.index('];', i)]
    figs = re.findall(r'`(.*?)`', seg, re.S); assert len(figs) == 4
    for f in figs: tiszta(f)
    PRE = re.compile(r'^(\d+\. ábra|Figure \d+|Abbildung \d+) – ')
    fs = []
    for f in figs:
        mb = re.search(r'<p class="abracim"><b>([^<]*)</b> \((<a [^>]*>PDF</a>)\)</p>', f)
        cim = PRE.sub('', mb.group(1)); pdf = mb.group(2)
        img = re.search(r'<img [^>]*>', f).group(0)
        img = re.sub(r'alt="[^"]*"', f'alt="{cim}"', img)
        cap = re.search(r'<p class="abraal">(.*?)</p>', f, re.S)
        fs.append(dict(cim=cim, pdf=pdf, img=img, cap=cap.group(1) if cap else None))
    # a 2. ábra felirata a Cégek → Változások „Mit mutat” szakaszából
    i = t.index('async function viewCegValt(){'); k = fv_vege(t, i)
    mi = re.search(r'<img src="([^"]*194_abra2_cegek_valtozas_sorozat\.png)"[^>]*>\s*<p class="abraal">(.*?)</p>', t[i:k], re.S)
    assert mi
    fs[1]['cap'] = mi.group(2)
    t = t[:i + mi.start()] + t[i + mi.end():]
    k = fv_vege(t, i)
    t = t[:i] + egy(t[i:k], '+cegAbra(2)+', '+') + t[k:]
    # évenkénti nagy térképek: a cegAbra szövege és útvonala szerint, statikusan
    ca = t[t.index('function cegAbra(kihagy)'):]
    lab = re.search(r'<p class="muted">([^<$]*)\$\{TEMA_EVEK\.cegek\.map', ca).group(1)
    zp = re.search(r"hbZoom\('([^']*)194_terkep_cegek_\$\{x\.ev\}\.png'\)", ca).group(1)
    evek = re.findall(r"ev:'(\d{4})'", t[t.index('  cegek:[{ev:'):t.index('  cegekv:[')])
    assert len(evek) == 12, evek
    evp = f'<p class="muted">{lab}' + ' · '.join(f'<a href="#" onclick="event.preventDefault();hbZoom(\'{zp}194_terkep_cegek_{e}.png\')">{e}</a>' for e in evek) + '</p>'

    def sec(f, extra='', jel=False):
        h = '<h4 data-k276i="1">' if jel else '<h4>'
        return f'{h}{f["cim"]}</h4>{f["img"]}<p class="abraal">{f["cap"]} ({f["pdf"]})</p>{extra}\n   '
    # ---- Cégállomány: korai részvénytársaságok minden idősíkon; a statikus ábrák helyett fejezetek ----
    i = t.index('async function viewCegTerkep(){')
    ka = "${CEGEV==='1906'?`<h4>"
    a = t.index(ka, i); b = t.index("`:''}", a)
    rt = tiszta(t[a + len("${CEGEV==='1906'?`"):b])
    t = t[:a] + t[b + len("`:''}"):]
    Trt = re.findall(r'<h4>(.*?)</h4>', rt); assert len(Trt) == 2
    k = fv_vege(t, i)
    t = t[:i] + egy(t[i:k], '+CEGABRA+', '+') + t[k:]
    inj_ct = sec(fs[0], evp, True) + sec(fs[3]) + rt + '\n   ' + c41
    inj_cv = sec(fs[1], '', True) + sec(fs[2], CVLINK[l])
    # ---- közjegyzői okiratok: szakaszcímek ----
    i = t.index('async function viewCegKj(){'); k = fv_vege(t, i)
    kj = [re.sub(r'<[^>]+>', '', x) for x in re.findall(r'<h4[^>]*>(.*?)</h4>', t[i:k])]
    assert len(kj) == 4, kj
    B = BEV3(l)

    def bev(view):
        x = B[view]
        return (f'<span class="bevc">{C["cim"]}</span><p><b>{C["q"]}</b> {x["q"]}</p><p><b>{C["f"]}</b> {x["f"]}</p>'
                f'<p><b>{C["m"]}</b> {x["m"]}</p><p><b>{C["e"]}</b> {x["e"]}</p><p class="muted"><b>{C["k"]}</b> {x["k"]}</p>')

    def fej(view, kioszt):
        return [{'n': str(n), 'c': c, 'v': v, 's': s} for n, ((c, v), s) in enumerate(zip(FEJ3[view][l], kioszt), 1)]
    cfg['v']['cegek-terkep'] = {'bev': bev('cegek-terkep'), 'fo': None, 'fej': fej('cegek-terkep', [
        [[fs[0]['cim'], ['1.1']], [fs[3]['cim'], ['1.2']]],
        [[Trt[0], ['2.1']], [Trt[1], ['2.2']]],
        [[SZAKCIM3['c41src'][l], []]],
    ])}
    cfg['v']['cegek-valtozasok'] = {'bev': bev('cegek-valtozasok'), 'fo': None, 'fej': fej('cegek-valtozasok', [
        [[fs[1]['cim'], ['1.1']], [fs[2]['cim'], ['1.2']]],
        [[kj[0], []], [kj[1], []], [kj[2], []], [kj[3], []]],
    ])}
    cfg['inj']['cegek-terkep'] = inj_ct
    cfg['inj']['cegek-valtozasok'] = inj_cv
    m = re.search(r'const K276=(\{.*?\});\n', t)
    t = t[:m.start(1)] + json.dumps(cfg, ensure_ascii=False) + t[m.end(1):]
    kt = [(l, v, f['n'] + '. ' + f['c'], s[0], ', '.join(s[1])) for v in ('cegek-terkep', 'cegek-valtozasok') for f in cfg['v'][v]['fej'] for s in f['s']]
    # ---- réteg: a közjegyzői nézetben nincs évpár-fejezet; SVG-ábrák számozása ----
    t = egy(t, "function k276Inject(res){ const h=K276.inj&&K276.inj[VIEW]; if(!h||!res||res.querySelector('[data-k276i]')) return false;",
            "function k276Inject(res){ const h=K276.inj&&K276.inj[VIEW]; if(!h||!res||res.querySelector('[data-k276i]')) return false; if(VIEW==='cegek-valtozasok'&&CEGPAR==='1920–44') return false;")
    t = egy(t, "const ims=sec.n.flatMap(x=>x.nodeType!==1?[]:x.tagName==='IMG'?[x]:[...x.querySelectorAll('img')]);",
            "const ims=sec.n.flatMap(x=>x.nodeType!==1?[]:x.matches('img,svg[role=\"img\"]')?[x]:[...x.querySelectorAll('img,svg[role=\"img\"]')]);")
    # ---- felső évsáv a Cégek → Változásokon: évek, a két összevetett év kiemelve ----
    t = egy(t, "const L=tema==='cegek'&&VIEW==='cegek-valtozasok'?TEMA_EVEK.cegekv:TEMA_EVEK[tema];", "const L=TEMA_EVEK[tema];")
    t = egy(t, "tema==='cegek'?(VIEW==='cegek-valtozasok'?CEGPAR:CEGEV)",
            "tema==='cegek'?(VIEW==='cegek-valtozasok'?(CEGPAR==='1920–44'?'':CEGPAR.split('→').join('+')):CEGEV)")
    t = egy(t, "if(tema==='cegek'){ if(VIEW==='cegek-valtozasok'){ CEGPAR=x.ev; viewCegValt(); } else { CEGEV=x.ev; viewCegTerkep(); } brandUpd(); return; }",
            "if(tema==='cegek'){ if(VIEW==='cegek-valtozasok'){ const p=(CEGPAR==='1920–44'?(window.K276CP||'1929→1936'):CEGPAR).split('→'); let a=p[0], b=p[1]; const y=x.ev; "
            "if(+y<+a) a=y; else if(+y>+b) b=y; else if(y!==a&&y!==b){ if(+y-+a<=+b-+y) a=y; else b=y; } if(+a>=+b) return; CEGPAR=a+'→'+b; viewCegValt(); } "
            "else { CEGEV=x.ev; viewCegTerkep(); } brandUpd(); return; }   /* 276: a felső sáv az alsó / felső évet állítja */")
    # ---- bal panel: szövegcsere és a közjegyzői okiratok kapcsolója ----
    X = CVCTRL[l]
    t = egy(t, X['regi'], X['uj'])
    kapcs = f'<div class="sect"><h3>{X["kjh"]}</h3><label class="chk"><input type="checkbox" id="cegkj" CHK> {X["kjl"]}</label></div>'
    t = egy(t, "`+cegKorHtml(k=>k==='j'||szakok)+cegRacsHtml(", kapcs.replace(' CHK', '') + "`+cegKorHtml(k=>k==='j'||szakok)+cegRacsHtml(")
    i = t.index('async function viewCegValt(){'); k = fv_vege(t, i)
    mb = re.search(r"document\.getElementById\('cpb'\)\.onchange=e=>\{[^\n]*?\};", t[i:k]); assert mb
    p = i + mb.end()
    t = t[:p] + " document.getElementById('cegkj').onchange=()=>{ window.K276CP=CEGPAR; CEGPAR='1920–44'; brandUpd(); viewCegValt(); };" + t[p:]
    i = t.index('async function viewCegKj(){'); k = fv_vege(t, i)
    q = t.index("  const r=document.getElementById('res'); r.style.display='block';", i); assert q < k
    t = t[:q] + ("  document.getElementById('ctrl').insertAdjacentHTML('afterbegin',`" + kapcs.replace('CHK', 'checked') + "`); "
                 "document.getElementById('cegkj').onchange=()=>{ CEGPAR=window.K276CP||'1929→1936'; brandUpd(); viewCegValt(); };   /* 276 */\n") + t[q:]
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
    json.dump(kt, open(os.path.join(DST, 'k276_kulcstabla_3.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)


main()
