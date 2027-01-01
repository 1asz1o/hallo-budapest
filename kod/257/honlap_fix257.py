# 257 – a „Házak a bérjövedelem-rangsorban 1933 és 1942 között” rövid szakasz beillesztése az Ingatlantulajdon: változások fülre
# (minden nézetben), link a részletes tanulmányra (PDF), a tétel törlése a Tervezett fülről.
# --alias: a byte-azonos kerülethatár-fájlok (1946, 1947, 1948 = 1945) helyett az 1945-ös töltődik be, így három fájlhely felszabadul.
# Használat: python3 honlap_fix257.py <be_mappa> <ki_mappa> <abra_mappa> [--alias]
import base64, html, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from k257_szoveg import T, TERV_CIM, PDF

BE, KI, ABRA = sys.argv[1], sys.argv[2], sys.argv[3]; ALIAS = '--alias' in sys.argv
OLDAL = {'hu': 'index.html', 'en': 'en/index.html', 'de': 'de/index.html', 'fr': 'fr/index.html'}
IMG = 'style="width:100%;border:1px solid #ddd;margin:4px 0;cursor:zoom-in" onclick="if(window.hbZoom)hbZoom(this.src)"'

def datauri(p): return 'data:image/png;base64,' + base64.b64encode(open(p, 'rb').read()).decode()

def szakasz(lang):
    t = T[lang]; q = lambda s: html.escape(s, quote=True)
    a1 = datauri(os.path.join(ABRA, f'257_abra1_ugyanazok_a_hazak_{lang}.png')); a2 = datauri(os.path.join(ABRA, f'257_abra2_felbontas_{lang}.png'))
    href = PDF if lang == 'hu' else '../' + PDF
    li = ''.join(f'<li><b>{b}</b> {x}</li>' for b, x in t['pont'])
    h = (f'<p data-k257="1">{t["intro"]}</p><ul data-k257="1">{li}</ul>'
         f'<p class="abracim" data-k257="1"><b>{t["a1cim"]}</b></p><img data-k257="1" src="{a1}" alt="{q(t["a1alt"])}" {IMG}><p class="abraal" data-k257="1">{t["a1al"]}</p>'
         f'<p class="abracim" data-k257="1"><b>{t["a2cim"]}</b></p><img data-k257="1" src="{a2}" alt="{q(t["a2alt"])}" {IMG}><p class="abraal" data-k257="1">{t["a2al"]}</p>'
         f'<p data-k257="1"><b><a href="{href}" target="_blank" rel="noopener">{t["link"]}</a></b></p>'
         f'<p class="muted" data-k257="1"><b>{t["forras"][0]}</b> {t["forras"][1]}</p>')
    assert '`' not in h and '${' not in h and '</script' not in h.lower()
    return t['cim'], h

def blokk(lang):
    cim, h = szakasz(lang)
    return ('/* 257: Házak a bérjövedelem-rangsorban 1933 és 1942 között – a Változások fül rövid szakasza (csak ≥5-ös összesítők, nevek nélkül) */\n'
            f'const K257={{cim:{cim!r},html:`{h}`}};\n'
            "NRM_R[K257.cim]='reszl';\n"
            "function k257Inject(res){ if(VIEW!=='ingatlan-valtozasok'||!res||res.querySelector('[data-k257]')) return false;\n"
            "  const t=document.createElement('template'); t.innerHTML='<h4 data-k257=\"1\"></h4>'+K257.html; t.content.firstChild.textContent=K257.cim; res.append(t.content); return true; }\n")

os.makedirs(KI, exist_ok=True)
for lang, rel in OLDAL.items():
    s = open(os.path.join(BE, rel), encoding='utf-8').read(); n0 = len(s)
    assert 'k257Inject' not in s and 'k256Inject' in s, rel
    i = s.find('function nrmRun(full){'); assert i > 0 and s.count('function nrmRun(full){') == 1, rel
    s = s[:i] + blokk(lang) + s[i:]
    old = "  if(k256Inject(res)) full=true;\n"; assert s.count(old) == 1, rel
    s = s.replace(old, old + "  if(k257Inject(res)) full=true;\n")
    cim = TERV_CIM[lang]
    pat = re.compile(r'\n[ \t]*<div class="sect"[^>]*><h3 style="margin:0 0 6px">' + re.escape(cim) + r'</h3>.*?</div>', re.S)
    m = pat.findall(s); assert len(m) == 1 and m[0].count('<div') == 1, (rel, len(m))
    s = pat.sub('', s)
    if ALIAS:
        pre = '' if lang == 'hu' else '../'
        a = "fetch(`" + pre + "data/keruletek_${ev}.json`)"; assert s.count(a) == 1, rel
        s = s.replace(a, "fetch(`" + pre + "data/keruletek_${({1946:1945,1947:1945,1948:1945})[ev]||ev}.json`)")   # 257: a 1946–1948-as fájl byte-azonos az 1945-össel
    os.makedirs(os.path.dirname(os.path.join(KI, rel)) or KI, exist_ok=True)
    open(os.path.join(KI, rel), 'w', encoding='utf-8').write(s); print(rel, n0, '->', len(s))
