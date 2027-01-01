# 210 – a jobb oldali panel (#res) szövegeinek kigyűjtése nézetenként, szerkeszthető formára
# A sablonszövegből (template literal) olvasható szöveg lesz: a HTML-címkékből címsor/felsorolás/bekezdés,
# a program által beírt értékekből («…») jelölő, a feltételes szövegrészekből [ha …: …] blokk.
import re, json, html
JS = open('/home/claude/h/site.js', encoding='utf-8').read()

def tpl_vege(s, i):
    """s[i] == '`' ; visszaadja a záró backtick indexét (beágyazott ${ } és belső sablonok kezelésével)"""
    j = i + 1
    while j < len(s):
        c = s[j]
        if c == '\\': j += 2; continue
        if c == '`': return j
        if c == '$' and s[j + 1:j + 2] == '{':
            j = kif_vege(s, j + 2) + 1; continue
        j += 1
    raise ValueError
def kif_vege(s, i):
    """s[i] a ${ utáni első karakter; visszaadja a záró } indexét"""
    d = 1; j = i
    while j < len(s):
        c = s[j]
        if c in '\'"':
            q = c; j += 1
            while s[j] != q:
                j += 2 if s[j] == '\\' else 1
            j += 1; continue
        if c == '`': j = tpl_vege(s, j) + 1; continue
        if c == '{': d += 1
        elif c == '}':
            d -= 1
            if d == 0: return j
        j += 1
    raise ValueError

def rovid(e):
    e = re.sub(r'\s+', ' ', e).strip()
    e = re.sub(r"\.toLocaleString\('hu-HU'\)|\.toFixed\(\d\)|esc\(|tA\(|\)$", '', e)
    return e if len(e) <= 28 else e[:26] + '…'

def tpl_szoveg(t):
    """sablon belseje → szöveg; ${kif} → «kif» vagy [ha …: …] a beágyazott sablonokkal"""
    out = []; j = 0
    while j < len(t):
        if t[j] == '\\' : out.append(t[j + 1]); j += 2; continue
        if t[j] == '$' and t[j + 1:j + 2] == '{':
            k = kif_vege(t, j + 2); e = t[j + 2:k]
            belso = []
            p = 0
            while True:
                b = e.find('`', p)
                if b < 0: break
                v = tpl_vege(e, b); belso.append(tpl_szoveg(e[b + 1:v])); p = v + 1
            belso = [x for x in belso if re.search(r'[A-Za-zÁ-űá-ű]{3}', x)]
            if belso:
                felt = re.sub(r'\s+', ' ', e[:e.find('`')]).strip().rstrip('?(').strip()
                out.append('[ha ' + rovid(felt) + ': ' + ' | különben: '.join(belso) + ']')
            else:
                out.append('«' + rovid(e) + '»')
            j = k + 1; continue
        out.append(t[j]); j += 1
    return ''.join(out)

def html_md(h):
    h = re.sub(r'<h2[^>]*>(.*?)</h2>', r'\n\n## \1\n\n', h, flags=re.S)
    h = re.sub(r'<h[34][^>]*>(.*?)</h[34]>', r'\n\n### \1\n\n', h, flags=re.S)
    h = re.sub(r'<li[^>]*>', '\n- ', h); h = re.sub(r'</li>', '', h)
    h = re.sub(r'<(?:p|div|br|tr|ul|ol)[^>]*>', '\n', h)
    h = re.sub(r'<(?:b|strong)>(.*?)</(?:b|strong)>', r'**\1**', h, flags=re.S)
    h = re.sub(r'<(?:i|em)>(.*?)</(?:i|em)>', r'*\1*', h, flags=re.S)
    h = re.sub(r'<t[dh][^>]*>', ' | ', h)
    h = re.sub(r'<[^>]+>', '', h)
    h = html.unescape(h)
    h = re.sub(r'[ \t]+', ' ', h); h = re.sub(r'\n\s*\n\s*\n+', '\n\n', h)
    return h.strip()

fn = [(m.start(), m.group(1)) for m in re.finditer(r'(?:async\s+)?function\s+(\w+)\s*\(', JS)]
def fuggveny(nev):
    for k, (p, n) in enumerate(fn):
        if n == nev:
            return JS[p: fn[k + 1][0] if k + 1 < len(fn) else len(JS)]
NEZET = [('Telefonkönyvek', 'Térkép és kereső', 'viewVaros'), ('Telefonkönyvek', 'Technikatörténet', 'viewTech'),
         ('Ingatlantulajdon', 'Háztulajdon 1933', 'viewHaz'), ('Ingatlantulajdon', 'Háztulajdon 1926', 'viewHaz26'), ('Ingatlantulajdon', 'Háztulajdon 1931', 'viewHaz31'),
         ('Ingatlantulajdon', 'Háztulajdon 1938', 'viewHaz38'), ('Ingatlantulajdon', 'Háztulajdon 1942', 'viewHaz42'), ('Ingatlantulajdon', 'Változások', 'viewIngValt'),
         ('Ipar', 'Ipartopográfia', 'viewIpar'), ('Ipar', 'Változások – szaknévsorok', 'viewValtSz'), ('Ipar', 'Változások – telefonkönyvek', 'viewValt'),
         ('Cégek', 'Cégállomány (áttekintés)', 'viewCegek'), ('Cégek', 'Cégek térképe', 'viewCegTerkep'), ('Cégek', 'Cégmutató 1921 pontjai', 'viewCeg21Pont'),
         ('Cégek', 'Közjegyzői okiratok', 'viewCegKj'), ('Cégek', 'Változások', 'viewCegValt'),
         ('Bűnügy', 'Bűnös város', 'viewBunos'), ('Közös', 'Történeti térképek', 'viewTort'), ('Közös', 'Források', 'viewForrasok'),
         ('Közös', 'Módszer', 'viewModszer'), ('Közös', 'Utcanevek', 'viewUtcanevek'), ('Közös', 'Tervezett', 'viewTervezett')]
ki = []
for blokk, nev, f in NEZET:
    src = fuggveny(f)
    if not src: continue
    reszek = []
    def utasitas(st):
        j = st; d = 0; dar = []
        while j < len(src):
            c = src[j]
            if c in '\'"':
                q = c; k = j + 1
                while k < len(src) and src[k] != q: k += 2 if src[k] == '\\' else 1
                lit = src[j + 1:k]
                if len(re.findall(r'[A-Za-zÁ-űá-ű]{3,}', lit)) >= 4 and '<' not in lit[:1]: dar.append(lit)
                elif '<' in lit and re.search(r'[A-Za-zÁ-űá-ű]{4,}', lit): dar.append(lit)
                j = k + 1; continue
            if c == '`':
                e = tpl_vege(src, j); dar.append(tpl_szoveg(src[j + 1:e])); j = e + 1; continue
            if c in '([{': d += 1
            elif c in ')]}':
                d -= 1
                if d < 0: break
            elif c == ';' and d == 0: break
            j += 1
        return dar, j
    for m in re.finditer(r"(?:\b(?:r|res|p)|getElementById\(['\"]res['\"]\))\.innerHTML\s*[+]?=\s*", src):
        dar, j = utasitas(m.end())
        if not any(re.search(r'[A-Za-zÁ-űá-ű]{4,} [A-Za-zÁ-űá-ű]{4,}', x) for x in dar):
            for v in dict.fromkeys(re.findall(r'\b([A-Z]\w{1,12})\b', src[m.end():j])):
                for dm in re.finditer(r'(?:const|let)\s+' + v + r'\s*=\s*', src):
                    d2, _ = utasitas(dm.end()); dar += ['\n\n'] + d2
        txt = html_md('\n'.join(dar))
        if len(re.findall(r'[A-Za-zÁ-űá-ű]{4,}', txt)) >= 12 and txt not in reszek: reszek.append(txt)
    ki.append(dict(blokk=blokk, nezet=nev, fuggveny=f, szoveg=reszek))
json.dump(ki, open('/home/claude/h/210_fulszovegek.json', 'w'), ensure_ascii=False, indent=1)
for x in ki: print(x['blokk'], x['nezet'], [len(s) for s in x['szoveg']])
