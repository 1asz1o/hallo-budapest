#!/usr/bin/env python3
"""276 – 1. szakasz: Háztulajdon, Ingatlantulajdon → Változások, Céghálók.

Fejezetréteg (bevezető, számozott fejezetek vezetővel, fejezet + sorszámos ábraszám), szakaszáthelyezések
(Céghálók → Ingatlantulajdon → Változások / Ipartopográfia; a Háztulajdon 1933-as szakaszai minden idősíkon),
a „Lakók és tőke” összevonása a fejezetvezetőkbe, egységes időválasztás az Ingatlantulajdon → Változásokon.

Használat: python3 honlap_fix276_1.py <forrás_mappa> <cél_mappa>
A forrás a közzétett 1798745910-ead2 változat négy lapja; a cél négy új lapot kap, a forrás nem változik.
"""
import json, os, re, shutil, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from k276_szovegek import CIMKE, BEV, FEJ, SZAKCIM, IV

SRC, DST = sys.argv[1], sys.argv[2]
LAPOK = {'hu': 'index.html', 'en': 'en/index.html', 'de': 'de/index.html', 'fr': 'fr/index.html'}
NAPLO = []


def log(*a):
    s = ' '.join(str(x) for x in a); NAPLO.append(s); print(s)


def egy(t, old, new, n=1):
    c = t.count(old)
    assert c == n, (c, old[:120])
    return t.replace(old, new)


def sablon(t, fv, kezd='r.innerHTML=`'):
    """A nézetfüggvény r.innerHTML sablonjának (eleje, vége) indexe."""
    i0 = t.index(fv)
    a = t.index(kezd, i0) + len(kezd)
    b = t.index('`;', a)
    assert '`' not in t[a:b]
    return a, b


def szakaszok(s):
    """A sablonszöveg <h4>-enkénti felosztása: (előtag, [(cím, szöveg)])."""
    pos = [m.start() for m in re.finditer(r'<h4[ >]', s)]
    elo = s[:pos[0]]
    out = []
    for i, p in enumerate(pos):
        q = pos[i + 1] if i + 1 < len(pos) else len(s)
        sz = s[p:q]
        cim = re.sub(r'<[^>]+>', '', re.match(r'<h4[^>]*>(.*?)</h4>', sz, re.S).group(1)).strip()
        out.append((cim, sz))
    return elo, out


def tiszta(sz):
    assert '${' not in sz and '\\' not in sz and '`' not in sz, sz[:200]
    return sz


HOT = re.compile(r'<img data-k270="1"[^>]*>\s*<p class="abraal" data-k270="1">.*?</p>', re.S)


def hot_ki(sz):
    m = HOT.search(sz); assert m, sz[:200]
    alt = re.search(r'alt="([^"]*)"', m.group(0)).group(1)
    return sz[:m.start()] + sz[m.end():], m.group(0), alt


def epit(l, t):
    C, F = CIMKE[l], FEJ
    # ---- Háztulajdon 1933 ----
    a, b = sablon(t, 'async function viewHaz(){')
    elo, S = szakaszok(t[a:b])
    assert len(S) == 12, len(S)
    T = [c for c, _ in S]
    fo, hotB, altB = hot_ki(S[0][1])
    li = [m for m in re.finditer(r'<li>.*?</li>', fo, re.S)]
    assert len(li) == 5, len(li)
    utolso = li[-1].group(0); assert '1929' in utolso and '1933' in utolso, utolso
    fo = fo[:li[-1].start()] + fo[li[-1].end():]
    log(l, 'Háztulajdon 1933 Fő: törölt ismétlő pont:', re.sub(r'<[^>]+>', '', utolso)[:110])
    lt, hotV, altV = hot_ki(S[3][1])
    mceg = re.search(r'<p class="muted">[^<]*<a href="#cegek">.*?</p>', lt, re.S); assert mceg
    nyari = S[11][1]
    mfor = list(re.finditer(r'<p class="muted">.*?</p>', nyari, re.S))[-1]
    assert '1933' in mfor.group(0)
    nyari_m = nyari[:mfor.start()] + nyari[mfor.end():]
    # viewHaz42: 1942-es forró pont
    # a viewHaz42 sablonja több részből áll (`+...+`)
    a42 = t.index('r.innerHTML=`', t.index('async function viewHaz42(){'))
    seg42 = t[a42:t.index('map.getContainer()', a42)]
    m42 = HOT.search(seg42); assert m42
    hot42 = m42.group(0); alt42 = re.search(r'alt="([^"]*)"', hot42).group(1)
    kapcs = re.findall(r'<h4[^>]*>(.*?)</h4>', seg42)[-1]
    log(l, 'Kapcsolódások cím:', kapcs, '| forró pont címek:', altB, '|', altV, '|', alt42)
    uj33 = elo + fo + f'<h4>{kapcs}</h4>' + mceg.group(0) + '\n   ' + mfor.group(0)
    # forrás nélküli backtick/escape ellenőrzés a mozgatott részeken
    for i in (1, 2, 4, 5, 6, 7, 8, 9, 10):
        tiszta(S[i][1])
    tiszta(nyari_m); tiszta(hotB); tiszta(hotV); tiszta(hot42)
    inj_haz = (S[8][1].replace('<h4>', '<h4 data-k276i="1">', 1) + S[10][1] + S[9][1]
               + f'<h4>{altB}</h4>{hotB}\n   ' + S[2][1] + f'<h4>{altV}</h4>{hotV}\n   ' + f'<h4>{alt42}</h4>{hot42}\n   '
               + S[4][1] + S[5][1] + S[6][1] + S[7][1] + S[1][1] + nyari_m)
    assert inj_haz.count('data-k276i') == 1
    t = t[:a] + uj33 + t[b:]
    # viewHaz42 forró pont törlése
    i42 = t.index('async function viewHaz42(){')
    j42 = t.index(hot42, i42)
    t = t[:j42] + t[j42 + len(hot42):]
    K256 = re.search(r"const K256=\{cim:'([^']*)'", t).group(1)
    K272 = re.search(r"const K272=\{cim:'([^']*)'", t).group(1)
    K257 = re.search(r"const K257=\{cim:'([^']*)'", t).group(1)

    # ---- Céghálók ----
    a, b = sablon(t, 'async function viewCegek(){')
    celo, CS = szakaszok(t[a:b])
    assert len(CS) == 15, len(CS)
    CT = [c for c, _ in CS]
    s14 = CS[14][1]
    mnev = list(re.finditer(r'<p[^>]*>.*?</p>', s14, re.S))[-1]
    assert ('0,95' in mnev.group(0)) or ('0.95' in mnev.group(0)), mnev.group(0)[:200]
    s14m = s14[:mnev.start()] + s14[mnev.end():]
    nev = SZAKCIM['nevek'][l]
    uj_ceg = (celo + CS[0][1] + CS[1][1] + CS[4][1] + CS[5][1] + CS[6][1] + CS[8][1] + CS[9][1] + CS[10][1] + s14m
              + f'<h4>{nev}</h4>' + mnev.group(0))
    for i in (2, 3, 7, 11, 12, 13):
        tiszta(CS[i][1])
    n004 = re.sub(r'<h4([^>]*)>.*?</h4>', lambda m: f'<h4{m.group(1)}>{SZAKCIM["n004"][l]}</h4>', CS[2][1], count=1, flags=re.S)
    inj_ipar = CS[11][1].replace('<h4>', '<h4 data-k276i="1">', 1) + CS[12][1] + CS[13][1]
    assert inj_ipar.count('data-k276i') == 1
    t = t[:a] + uj_ceg + t[b:]

    # ---- Ingatlantulajdon → Változások: „Az időzítés módszere” a P38-ból ----
    i0 = t.index('async function viewIngValt(){')
    p38a = t.index('const P38=`', i0) + len('const P38=`'); p38b = t.index('`;', p38a)
    p38 = t[p38a:p38b]
    hs = [m.start() for m in re.finditer(r'<h4[ >]', p38)]
    assert len(hs) == 4
    idoz = p38[hs[2]:hs[3]]; tiszta(idoz)
    Tidoz = re.sub(r'<[^>]+>', '', re.match(r'<h4[^>]*>(.*?)</h4>', idoz).group(1)).strip()
    t = t[:p38a] + p38[:hs[2]] + p38[hs[3]:] + t[p38b:]
    inj_iv = idoz.replace('<h4>', '<h4 data-k276i="1">', 1) + n004 + CS[3][1] + CS[7][1]
    assert inj_iv.count('data-k276i') == 1

    # ---- fejezettérképek ----
    def fej(view, kiosztas):
        out = []
        for n, ((c, v), s) in enumerate(zip(F[view][l], kiosztas), 1):
            out.append({'n': str(n), 'c': c, 'v': v, 's': s})
        return out
    B = BEV(l)

    def bev(view):
        x = B[view]
        return (f'<span class="bevc">{C["cim"]}</span><p><b>{C["q"]}</b> {x["q"]}</p><p><b>{C["f"]}</b> {x["f"]}</p>'
                f'<p><b>{C["m"]}</b> {x["m"]}</p><p><b>{C["e"]}</b> {x["e"]}</p><p class="muted"><b>{C["k"]}</b> {x["k"]}</p>')
    cfg = {'v': {}, 'inj': {}, 'r': {}}
    cfg['v']['haztulajdon'] = {'bev': bev('haztulajdon'), 'fo': C['fo'], 'fej': fej('haztulajdon', [
        [[T[8], ['1.1']], [K256, ['1.2', '1.3']], [T[10], ['1.4']]],
        [[T[9], ['2.1']], [altB, ['2.2']], [T[2], []], [altV, ['2.3']], [alt42, ['2.4']]],
        [[T[4], ['3.1']], [T[5], ['3.2']], [K272, ['3.3']]],
        [[T[6], ['4.1']], [T[7], ['4.2']]],
        [[T[1], ['5.1']], [T[11], ['5.2']]],
    ])}
    cfg['v']['ingatlan-valtozasok'] = {'bev': bev('ingatlan-valtozasok'), 'fo': C['fo'], 'fej': fej('ingatlan-valtozasok', [
        [[SZAKCIM['n004'][l], []]],
        [[Tidoz, []]],
        [[K257, ['3.1', '3.2']], [CT[3], ['3.3']], [CT[7], ['3.4']]],
    ])}
    cfg['v']['cegek'] = {'bev': bev('cegek'), 'fo': None, 'fej': fej('cegek', [
        [[CT[9], ['1.1']], [CT[10], ['1.2']], [CT[1], ['1.3']], [CT[14], ['1.4']]],
        [[CT[8], ['2.1', '2.2']], [CT[5], ['2.3']], [CT[6], ['2.4']]],
        [[CT[4], ['3.1', '3.2']]],
    ])}
    cfg['inj'] = {'haztulajdon': inj_haz, 'ingatlan-valtozasok': inj_iv, 'ipartopografia': inj_ipar}
    cfg['r'] = {CT[11]: 'reszl', CT[12]: 'reszl', CT[13]: 'reszl', nev: 'kapcs'}
    kulcstabla = []
    for view, v in cfg['v'].items():
        for f in v['fej']:
            for k, lab in f['s']:
                kulcstabla.append((l, view, f['n'] + '. ' + f['c'], k, ', '.join(lab)))

    # ---- JS-réteg ----
    js = ('/* 276: fülbevezető, számozott fejezetek vezetővel, fejezet + sorszámos ábraszám a fejezettérképből (nem a megjelenítés sorrendjéből); '
          'a címke data-edabra attribútum (a szerkesztő összevetése figyelmen kívül hagyja), így a mentett szövegjavítások érvényesek maradnak */\n'
          'const K276=' + json.dumps(cfg, ensure_ascii=False) + ';\n'
          "Object.entries(K276.r||{}).forEach(([k,v])=>{ NRM_R[k]=v; });\n"
          "const k276Kulcs=h=>(h.dataset.nrm||h.textContent).replace(/\\s+/g,' ').trim();\n"
          "const k276Cimke=n=>document.documentElement.lang==='hu'?`${n}. ${ABRA}.`:`${ABRA} ${n}.`;\n"
          "function k276Inject(res){ const h=K276.inj&&K276.inj[VIEW]; if(!h||!res||res.querySelector('[data-k276i]')) return false;\n"
          "  const t=document.createElement('template'); t.innerHTML=h;\n"
          "  t.content.querySelectorAll('img').forEach(im=>{ if(!im.getAttribute('onclick')) im.addEventListener('click',()=>{ if(!document.body.classList.contains('ed-szerk')&&typeof hbZoom==='function') hbZoom(im.src); }); });\n"
          "  res.append(t.content); return true; }\n"
          "function k276Szamoz(res,KF){ res.querySelectorAll('[data-edabra]').forEach(e=>e.removeAttribute('data-edabra'));\n"
          "  KF.forEach(({s})=>s.forEach(sec=>{ const a=(sec.k276&&sec.k276.a)||[]; if(!a.length) return;\n"
          "    const ims=sec.n.flatMap(x=>x.nodeType!==1?[]:x.tagName==='IMG'?[x]:[...x.querySelectorAll('img')]);\n"
          "    ims.forEach((im,i)=>{ if(!a[i]) return; const pv=im.previousElementSibling, nx=im.nextElementSibling;\n"
          "      const host=(ims.length===1&&pv===sec.h)?sec.h:(pv&&pv.matches('.abracim'))?pv:(nx&&nx.matches('.abraal,figcaption'))?nx:(ims.length===1?sec.h:null);\n"
          "      if(host) host.setAttribute('data-edabra',k276Cimke(a[i])); }); })); }\n")
    t = egy(t, 'function nrmRun(full){', js + 'function nrmRun(full){')
    t = egy(t, "if(k257Inject(res)) full=true; if(k272Inject(res)) full=true; if(k273Inject(res)) full=true;",
            "if(k257Inject(res)) full=true; if(k272Inject(res)) full=true; if(k273Inject(res)) full=true; if(k276Inject(res)) full=true;")
    t = egy(t,
            "  const intro=[], secs=[]; let cur=null;\n"
            "  for(const el of rest){ if(el.tagName==='H4'){ cur={h:el,n:[el]}; secs.push(cur); } else if(cur) cur.n.push(el); else intro.push(el); }\n"
            "  const G={mit:[],ev:[],fo:[],abra:[],korl:[],kapcs:[],reszl:[]};\n"
            "  for(const s of secs){ const t=(s.h.dataset.nrm||s.h.textContent).trim();",
            "  const K=K276.v[VIEW]; let bev=null, K_FS=[]; const fejN={}, rest2=K?[]:rest;   // 276: a bevezető és a fejezetfejek kivétele (a vezető mentett javítása velük marad)\n"
            "  if(K){ let fu=null; for(const el of rest){ if(el.classList.contains('bev276')){ bev=el; fu=null; continue; }\n"
            "    if(el.tagName==='H3'&&el.classList.contains('fej276')){ fu={h:el,n:[el]}; fejN[el.dataset.k276f]=fu; continue; }\n"
            "    if(el.tagName==='H4'||el.tagName==='H3') fu=null;\n"
            "    if(fu) fu.n.push(el); else rest2.push(el); } }\n"
            "  const intro=[], secs=[]; let cur=null;\n"
            "  for(const el of rest2){ if(el.tagName==='H4'){ cur={h:el,n:[el]}; secs.push(cur); } else if(cur) cur.n.push(el); else intro.push(el); }\n"
            "  const G={mit:[],ev:[],fo:[],abra:[],korl:[],kapcs:[],reszl:[]}, KM={}, KF=K?K.fej.map(f=>({f,s:[]})):[];\n"
            "  if(K) K.fej.forEach((f,i)=>f.s.forEach(([k,a],j)=>{ KM[k]={i,j,a}; }));\n"
            "  for(const s of secs){ const km=K&&KM[k276Kulcs(s.h)]; if(km){ s.k276=km; KF[km.i].s.push(s); continue; } const t=(s.h.dataset.nrm||s.h.textContent).trim();")
    t = egy(t,
            "  const fr=hbSzkEpit(['mit','ev','fo','reszl','abra','korl','kapcs'].flatMap(k=>G[k]));",
            "  if(K){ if(K.fo) G.fo.forEach(s=>{ if(!s.h.dataset.edh){ s.h.dataset.nrm=s.h.dataset.nrm||NRM_T.nev.fo; s.h.textContent=K.fo; } });\n"
            "    KF.forEach(({f,s})=>{ let u=fejN[f.n]; delete fejN[f.n]; if(!s.length){ if(u) u.n.forEach(x=>x.remove()); return; }\n"
            "      if(!u){ const h=document.createElement('h3'); h.className='fej276'; h.dataset.k276f=f.n; h.textContent=f.n+'. '+f.c; const p=document.createElement('p'); p.className='vez276'; p.innerHTML=f.v; u={h,n:[h,p]}; }\n"
            "      K_FS.push(u,...s.sort((x,y)=>x.k276.j-y.k276.j)); });\n"
            "    Object.values(fejN).forEach(u=>u.n.forEach(x=>x.remove())); }\n"
            "  const fr=hbSzkEpit(K?['mit','ev','fo'].flatMap(k=>G[k]).concat(K_FS,G.reszl,G.abra,G.korl,G.kapcs):['mit','ev','fo','reszl','abra','korl','kapcs'].flatMap(k=>G[k]));   // 254: alapsorrend, a szerző beállításaival; 276: fejezetek")
    t = egy(t, "  (ids.length?ids[ids.length-1]:h2).after(...fb, fr);\n",
            "  (ids.length?ids[ids.length-1]:h2).after(...fb, fr);\n"
            "  if(K){ if(!bev){ bev=document.createElement('div'); bev.className='bev276'; bev.innerHTML=K.bev; } h2.after(bev); k276Szamoz(res,KF); }\n")
    t = egy(t, "function abraSzam(r){ let n=0;", "function abraSzam(r){ if(K276.v[VIEW]) return; let n=0;")
    # ---- egységes időválasztás: felső sáv (mindkét év kiemelve) ----
    t = egy(t, "tema==='ingatlan'?(VIEW==='ingatlan-valtozasok'?(h42m==='i38'?'1938':VALTOZAS_KULON[h42m]||'1933+1942'):HAZEV)",
            "tema==='ingatlan'?(VIEW==='ingatlan-valtozasok'?(h42m==='i38'?'1933+1938+1942':h42m==='v26'?'1926+1933':h42m==='v31'?'1931+1933':'1933+1942'):HAZEV)")
    t = egy(t, "class=\"${x.ev===akt||(akt==='1933+1942'&&(x.ev==='1933'||x.ev==='1942'))?'on':''}",
            "class=\"${String(akt).split('+').includes(x.ev)?'on':''}")
    # ---- bal panel: Alsó / Felső ----
    m = re.search(r"<h3>([^<]*)</h3>\s*<div style=\"display:grid;grid-template-columns:1fr 1fr;gap:8px\">\s*<label class=\"muted\" style=\"font-size:11.5px\">([^<]*)<select id=\"vca\"", t)
    IDOH, ALSO = m.group(1), m.group(2)
    FELSO = re.search(r'<label class="muted" style="font-size:11.5px">([^<]*)<select id="vcb"', t).group(1)
    rx = re.compile(r"<div class=\"sect valtlista\"><h3>([^<]*)</h3>\$\{_r\(\['v26',H26M\.v26\]\)\}<h3>([^<]*)</h3>\$\{_r\(\['v31',H31M\.v31\]\)\}<h3>([^<]*)</h3>\$\{_r\(\['valt',VALTM\.valt\]\)\}<h3>([^<]*)</h3>\$\{Object\.entries\(VALTM\)\.filter\(\(\[k\]\)=>k!=='valt'\)\.map\(_r\)\.join\(''\)\}<p class=\"muted\">([^<]*)</p></div>`")
    mm = list(rx.finditer(t)); assert len(mm) == 1
    hA, hB, hC, hD, kat = mm[0].groups()
    ujctrl = (f'<div class="sect"><h3>{IDOH}</h3><div style="display:grid;grid-template-columns:1fr 1fr;gap:8px">'
              f'<label class="muted" style="font-size:11.5px">{ALSO}<select id="iva" style="width:100%;margin-top:2px">${{_po(_pr[0],[\'1926\',\'1931\',\'1933\'])}}</select></label>'
              f'<label class="muted" style="font-size:11.5px">{FELSO}<select id="ivb" style="width:100%;margin-top:2px">${{_po(_pr[1],[\'1933\',\'1942\'])}}</select></label></div>'
              f'<p class="muted" style="margin:6px 0 0">{IV[l]["megj"]}</p></div>'
              f'<div class="sect valtlista">${{_pr[0]===\'1926\'?`<h3>{hA}</h3>${{_r([\'v26\',H26M.v26])}}`:_pr[0]===\'1931\'?`<h3>{hB}</h3>${{_r([\'v31\',H31M.v31])}}`:`<h3>{hC}</h3>${{_r([\'valt\',VALTM.valt])}}<h3>{hD}</h3>${{Object.entries(VALTM).filter(([k])=>k!==\'valt\').map(_r).join(\'\')}}`}}<p class="muted">{kat}</p></div>`')
    t = t[:mm[0].start()] + ujctrl + t[mm[0].end():]
    i0 = t.index('async function viewIngValt(){')
    rr = re.compile(r"const _r=\(\[k,m\]\)=>`<label class=\"chk\"><input type=\"radio\" name=\"h42m\"[^\n]*?;")
    mr = rr.search(t, i0); assert mr and mr.start() < t.index('function', i0 + 30)
    t = t[:mr.end()] + " const _pr=h42m==='v26'?['1926','1933']:h42m==='v31'?['1931','1933']:['1933','1942'], _po=(v,L)=>L.map(e=>`<option value=\"${e}\" ${e===v?'selected':''}>${e}</option>`).join('');   /* 276: összevetett időhatárok */" + t[mr.end():]
    t = egy(t, "document.querySelectorAll('input[name=h42m]').forEach(i=>i.onchange=()=>{ const el=h42m; h42m=i.value; brandUpd(); temaEvsor('ingatlan'); viewIngValt(); });",
            "document.querySelectorAll('input[name=h42m]').forEach(i=>i.onchange=()=>{ const el=h42m; h42m=i.value; brandUpd(); temaEvsor('ingatlan'); viewIngValt(); });"
            " { const _iv=a=>{ h42m=a==='1926'?'v26':a==='1931'?'v31':(['v26','v31'].includes(h42m)?'valt':h42m); brandUpd(); temaEvsor('ingatlan'); viewIngValt(); };"
            " document.getElementById('iva').onchange=e=>_iv(e.target.value); document.getElementById('ivb').onchange=e=>_iv(e.target.value==='1942'?'1933':(_pr[0]==='1933'?'1931':_pr[0])); }")
    # ---- stílus ----
    css = ("#res .bev276{border-left:3px solid #3f7cc0;background:rgba(63,124,192,.07);padding:7px 10px 4px;margin:4px 0 10px;font-size:12.5px;line-height:1.5}\n"
           "#res .bev276 p{margin:0 0 5px}\n"
           "#res .bev276 .bevc{display:block;font-size:10.5px;text-transform:uppercase;letter-spacing:.07em;opacity:.75;margin-bottom:3px}\n"
           "#res h3.fej276{font-family:'Playfair Display',serif;font-size:17px;font-weight:700;margin:30px 0 4px;padding-top:10px;border-top:1px solid rgba(127,127,127,.35);text-transform:none;letter-spacing:0}\n"
           "#res p.vez276{margin:0 0 6px;opacity:.85}\n"
           "#res [data-edabra]::before{content:attr(data-edabra) \"\\00a0\";font-weight:700}\n")
    t = egy(t, "#res .idosik{", css + "#res .idosik{")
    return t, kulcstabla


def main():
    os.makedirs(DST, exist_ok=True)
    kt = []
    for l, p in LAPOK.items():
        t = open(os.path.join(SRC, p), encoding='utf-8').read()
        u, k = epit(l, t)
        os.makedirs(os.path.dirname(os.path.join(DST, p)) or DST, exist_ok=True)
        open(os.path.join(DST, p), 'w', encoding='utf-8').write(u)
        kt += k
        log(l, 'kész', len(t), '→', len(u))
    with open(os.path.join(DST, 'k276_kulcstabla_1.json'), 'w', encoding='utf-8') as f:
        json.dump(kt, f, ensure_ascii=False, indent=0)


main()
