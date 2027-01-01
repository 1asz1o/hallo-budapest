# 259 – a „Kik maradtak a csúcson? 1936–1950” rövid szakasz beillesztése a Céghálók fülre, a „Ki lakott drága és olcsó házakban?” rész után,
# link a részletes tanulmányra (PDF), a tétel törlése a Tervezett fülről.
# Használat: python3 honlap_fix259.py <be_mappa> <ki_mappa> <abra_mappa>
import base64, html, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from k259_szoveg import T, TERV_CIM, KOVETKEZO, PDF

BE, KI, ABRA = sys.argv[1], sys.argv[2], sys.argv[3]
OLDAL = {'hu': 'index.html', 'en': 'en/index.html', 'de': 'de/index.html', 'fr': 'fr/index.html'}
IMG = 'style="width:100%;border:1px solid #ddd;margin:4px 0;cursor:zoom-in" onclick="if(window.hbZoom)hbZoom(this.src)"'

def datauri(p): return 'data:image/png;base64,' + base64.b64encode(open(p, 'rb').read()).decode()

def szakasz(lang):
    t = T[lang]; q = lambda s: html.escape(s, quote=True)
    a1 = datauri(os.path.join(ABRA, f'259_abra1_elit_megmaradas_{lang}.png')); a2 = datauri(os.path.join(ABRA, f'259_abra2_agazat_kerulet_{lang}.png'))
    href = PDF if lang == 'hu' else '../' + PDF
    li = ''.join(f'<li><b>{b}</b> {x}</li>' for b, x in t['pont'])
    h = (f'<h4 data-k259="1">{t["cim"]}</h4>'
         f'<p data-k259="1">{t["intro"]}</p><ul data-k259="1">{li}</ul>'
         f'<p class="abracim" data-k259="1"><b>{t["a1cim"]}</b></p><img data-k259="1" src="{a1}" alt="{q(t["a1alt"])}" {IMG}><p class="abraal" data-k259="1">{t["a1al"]}</p>'
         f'<p class="abracim" data-k259="1"><b>{t["a2cim"]}</b></p><img data-k259="1" src="{a2}" alt="{q(t["a2alt"])}" {IMG}><p class="abraal" data-k259="1">{t["a2al"]}</p>'
         f'<p data-k259="1"><b><a href="{href}" target="_blank" rel="noopener">{t["link"]}</a></b></p>'
         f'<p class="muted" data-k259="1"><b>{t["forras"][0]}</b> {t["forras"][1]}</p>\n   ')
    assert '`' not in h and '${' not in h and '</script' not in h.lower()
    return t['cim'], h

os.makedirs(KI, exist_ok=True)
for lang, rel in OLDAL.items():
    s = open(os.path.join(BE, rel), encoding='utf-8').read(); n0 = len(s)
    assert 'data-k259' not in s, rel
    cim, h = szakasz(lang)
    nx = KOVETKEZO[lang]; assert s.count(nx) == 1, (rel, nx)
    s = s.replace(nx, h + nx)
    i = s.find('function nrmRun(full){'); assert i > 0 and s.count('function nrmRun(full){') == 1, rel
    s = s[:i] + f"/* 259: Kik maradtak a csúcson? – a Céghálók fül szakasza a Részletesen csoportban */\nNRM_R[{cim!r}]='reszl';\n" + s[i:]
    pat = re.compile(r'\n[ \t]*<div class="sect"[^>]*><h3 style="margin:0 0 6px">' + re.escape(TERV_CIM[lang]) + r'</h3>.*?</div>', re.S)
    m = pat.findall(s); assert len(m) == 1 and m[0].count('<div') == 1, (rel, len(m))
    s = pat.sub('', s)
    os.makedirs(os.path.dirname(os.path.join(KI, rel)) or KI, exist_ok=True)
    open(os.path.join(KI, rel), 'w', encoding='utf-8').write(s); print(rel, n0, '->', len(s))
