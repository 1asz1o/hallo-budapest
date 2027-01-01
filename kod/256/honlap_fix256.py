# 256 – a „Közös tulajdon és családi hálók” szakasz beillesztése a Háztulajdon fülre (mind az öt idősík),
# és a tétel törlése a Tervezett fülről. Bemenet: az élő oldalak másolata (pub254), kimenet: pub256.
# Használat: python3 honlap_fix256.py <be_mappa> <ki_mappa> <abra_mappa>
import base64, html, os, re, shutil, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from k256_szoveg import T, TERV_CIM

BE, KI, ABRA = sys.argv[1], sys.argv[2], sys.argv[3]
OLDAL = {'hu': 'index.html', 'en': 'en/index.html', 'de': 'de/index.html', 'fr': 'fr/index.html'}
IMG = 'style="width:100%;border:1px solid #ddd;margin:4px 0;cursor:zoom-in" onclick="if(window.hbZoom)hbZoom(this.src)"'

def datauri(p):
    return 'data:image/png;base64,' + base64.b64encode(open(p, 'rb').read()).decode()

def szakasz(lang):
    t = T[lang]
    a1 = datauri(os.path.join(ABRA, f'256_abra1_kozos_tulajdon_{lang}.png'))
    a2 = datauri(os.path.join(ABRA, f'256_abra2_tulajdonosi_korok_{lang}.png'))
    q = lambda s: html.escape(s, quote=True)
    li = ''.join(f'<li><b>{b}</b> {x}</li>' for b, x in t['pont'])
    h = (f'<p data-k256="1">{t["intro"]}</p>'
         f'<ul data-k256="1">{li}</ul>'
         f'<p class="abracim" data-k256="1"><b>{t["a1cim"]}</b></p>'
         f'<img data-k256="1" src="{a1}" alt="{q(t["a1alt"])}" {IMG}>'
         f'<p class="abraal" data-k256="1">{t["a1al"]}</p>'
         f'<p class="abracim" data-k256="1"><b>{t["a2cim"]}</b></p>'
         f'<img data-k256="1" src="{a2}" alt="{q(t["a2alt"])}" {IMG}>'
         f'<p class="abraal" data-k256="1">{t["a2al"]}</p>'
         + ''.join(f'<p class="muted" data-k256="1"><b>{a}</b> {b}</p>' for a, b in (t['modszer'], t['korlat'], t['forras'])))
    assert '`' not in h and '${' not in h and '</script' not in h.lower()
    return t['cim'], h

def blokk(lang):
    cim, h = szakasz(lang)
    return ('/* 256: Közös tulajdon és családi hálók – a Háztulajdon fül szakasza minden idősíkon (csak ≥5-ös összesítők, nevek nélkül) */\n'
            f'const K256={{cim:{cim!r},html:`{h}`}};\n'
            "NRM_R[K256.cim]='reszl';\n"
            "function k256Inject(res){ if(VIEW!=='haztulajdon'||!res||res.querySelector('[data-k256]')) return false;\n"
            "  const t=document.createElement('template'); t.innerHTML='<h4 data-k256=\"1\"></h4>'+K256.html; t.content.firstChild.textContent=K256.cim; res.append(t.content); return true; }\n")

os.makedirs(KI, exist_ok=True)
for lang, rel in OLDAL.items():
    s = open(os.path.join(BE, rel), encoding='utf-8').read()
    n0 = len(s)
    assert 'k256Inject' not in s, rel
    # 1) a szakasz-blokk közvetlenül az nrmRun elé
    i = s.find('function nrmRun(full){'); assert i > 0 and s.count('function nrmRun(full){') == 1, rel
    s = s[:i] + blokk(lang) + s[i:]
    # 2) beillesztés az átrendezés elején (ha új szakasz került be, teljes átrendezés)
    old = "  if(!h2){ if(akt) akt.style.display=''; return; }\n"
    assert s.count(old) == 1, rel
    s = s.replace(old, old + "  if(k256Inject(res)) full=true;\n")
    # 3) a tétel törlése a Tervezett fülről
    cim = TERV_CIM[lang]
    pat = re.compile(r'\n[ \t]*<div class="sect"[^>]*><h3 style="margin:0 0 6px">' + re.escape(cim) + r'</h3>.*?</div>', re.S)
    m = pat.findall(s); assert len(m) == 1, (rel, len(m))
    assert m[0].count('<div') == 1, rel
    s = pat.sub('', s)
    os.makedirs(os.path.dirname(os.path.join(KI, rel)) or KI, exist_ok=True)
    open(os.path.join(KI, rel), 'w', encoding='utf-8').write(s)
    print(rel, n0, '->', len(s))
