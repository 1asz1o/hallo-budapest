# 074 – 1917-es (kéthasábos) betűrendes névsor: tételbontás a Hungaricana pozicionált szövegrétegéből (a 066-os 1906-os bontó kéthasábos változata)
# Bemenet: 01_forras_pdf/1906-11_beturendes/*.pdf ; kimenet: tetelek_1917.json/.csv
import os, re, json, csv, sys
from pypdf import PdfReader

SRC = sys.argv[1] if len(sys.argv) > 1 else '/mnt/user-data/outputs/AI_BP_TELEFON/01_forras_pdf/1906-11_beturendes'
OUT = sys.argv[2] if len(sys.argv) > 2 else '.'
NUM = re.compile(r'^\s*(\d{1,3})\s*[-–—]\s*(\d{2})\s*$')
ROM = r'(?:X|IX|VIII|VII|VI|V|IV|III|II|I)'
LEAD = re.compile(r'(?:\s*[_—–]{1,}\s*|\s*(?:\.\s?){3,}|\s*[„"]\s*(?=[_—\.]))+')

def fold1(w):
    import unicodedata
    return unicodedata.normalize('NFD', w[:1].upper())[0] if w else ''

def page_items(pg):
    it = []
    def v(t, cm, tm, fd, fs):
        if not t.strip() or t.count('\n') > 4: return     # oldalszintű ismétlés (sok sort tartalmazó elem) le
        x, y = tm[4] * cm[0] + cm[4], tm[5] * cm[3] + cm[5]
        for k, part in enumerate(t.split('\n')):           # egy szövegelemben több sor is lehet
            if part.strip(): it.append([x, y - k * LINEH, part.replace('\xad', '\u00ad')])
    pg.extract_text(visitor_text=v)
    return it

NUMSTART = re.compile(r"^[\'*\"„.\s]*(?:(?P<kp>J[óo]zs[ée]f|Teréz|Ferencz|Lipót|Krisztina|Kőbánya|Újpest|Ujpest)\s+)?(\d)\s?(\d)?(\d)?\s*[-–—]\s*(\d)\s?(\d)(?=\D|$)\s*")

XNUM = 14     # a hasáb bal szélétől mért távolság (pt); a számok itt kezdődnek, a folytatósorok beljebb
P0, P1 = 10, 498
LINEH = 8.5     # sortávolság (pt) az egy elemben összefűzött sorok szétbontásához
def lines_of(items):
    """sorokba rendezés y szerint (±2.2 pt), soron belül x szerint; töredékek (iniciálé, szétesett számjegy) összevonása"""
    items = [i for i in items if not (len(i[2]) > 140 and len(re.findall(r'\d{1,2}\s?-\s?\d{2}', i[2])) >= 3)]  # oldalszintű ismétlés le
    rows = []
    for k, (x, y, t) in sorted(enumerate(items), key=lambda a: (-a[1][1], a[1][0], a[0])):
        for r in rows:
            if abs(r['y'] - y) <= 2.2:
                r['it'].append((x, k, t)); break
        else:
            rows.append({'y': y, 'it': [(x, k, t)]})
    out = []
    for r in rows:
        its = sorted(r['it'], key=lambda a: (a[0], a[1])); txt = ''; prev = None
        its = [(x, t) for x, k, t in its]
        for x, t in its:
            if prev is not None and len(prev.strip()) == 1 and (prev.strip().isdigit() or prev.strip().isupper()):
                txt = txt.rstrip() + t.lstrip()
            else:
                txt += ('' if not txt or txt.endswith(' ') else ' ') + t
            prev = t
        txt = re.sub(r'\s+', ' ', txt).strip()
        x0 = its[0][0]; num = None
        m = NUMSTART.match(txt)
        if m and x0 < XNUM and (txt[m.end():m.end()+1].isupper() or txt[m.end():m.end()+1] in '„"«\'(' ):
            num = (m['kp'] + ' ' if m['kp'] else '') + f"{m[2]}{m[3] or ''}{m[4] or ''}-{m[5]}{m[6]}"; txt = txt[m.end():]
        out.append({'y': r['y'], 'x': x0 if num is None else 55, 'num': num, 'txt': txt})
    return out

KTOK = r'[IVXivxlLuUüÜnNmMHDKBETtfF1íÍrY]{1,5}'
UTCA = re.compile(r'(\b[unlí][tl1Iií]c?z[aá]\b|utcz?a|utezá|kőrút|kőrut|körül|\búi\b|\bót\b|tere\b|kerület|városháza|uteza|ntcza|ulcza|utca|\but\b|\bút\b|\búl\b|tér\b|ter\b|körút|körut|korút|rakpart|\bsor\b|erdősor|\bköz\b|liget|p\.\s?u\.|pályaudvar|hegy|telep|park\b|udvar|kapu|fasor|\bu\.\s?\d|sétány|lejtő|dűlő|major|puszta|sziget|domb|árok|szél\b|határ)', re.I)
ADDR = re.compile(r'(?:^|(?<=[\s_\.\-—–™»•„"\'\)]))(' + KTOK + r')(?:\s?[\.,„:;]{1,3}\s?[\.,]?\s*(?=[^\W_])|\s+(?=[A-ZÁÉÍÓÖŐÚÜŰ]))')
HELY = re.compile(r'(Újpest|Kispest|Rákospalota|Erzsébetfalva|Pesterzsébet|Budafok|Promontor|Csepel|Rákosszentmihály|Rákoskeresztúr|Rákosliget|Cinkota|Mátyásföld|Pestszentlőrincz|Pestszentlőrinc|Soroksár|Békásmegyer|Budakeszi|Nagytétény|Albertfalva|Kőbánya|Zugló|Szentendre|Pomáz|Vácz|Gödöllő)\b')

def kerulet(tok):
    t = tok.strip('.,')
    if not t: return ''
    T = t.replace('í', 'i').replace('Í', 'I')
    if re.search(r'[Xx]', T) or T in ('DC',):
        return 'IX' if re.match(r'^[Il1iL]', T) and len(T) > 1 else ('IX' if T in ('DC',) else 'X')
    if re.match(r'^[Il1iLrtFf][Vv]$', T): return 'IV'
    w = {'m': 3, 'M': 3, 'u': 2, 'U': 2, 'ü': 2, 'Ü': 2, 'n': 2, 'N': 2, 'H': 2, 'D': 2, 'K': 2, 'E': 2, 'B': 2, 'T': 2}
    if T[0] in 'Vv' or T == 'Y':
        k = sum(w.get(ch, 1) for ch in T[1:])
        return 'V' + 'I' * min(k, 3)
    k = sum(w.get(ch, 1) for ch in T)
    if k <= 3: return 'I' * k
    return ''

def split_addr(s):
    s = re.sub(r'\(\d\)\s*', ' ', s)                      # 1917: zárójeles díjövezet-jel „(1)”
    s = s.replace('­ ', '').replace('­', '').replace('™', ' ')
    s = re.sub(r'(?<=[a-záéíóöőúüű])-\s+(?=[a-záéíóöőúüű])', '', s)                 # sorvégi elválasztás
    best = None
    for m in ADDR.finditer(s):
        rest = s[m.end():]
        if UTCA.search(rest[:60]) or re.match(r'(Városliget|Margitsziget|Népliget|Angyalföld|Kőbánya|Rákos|Svábhegy|Zugliget|Kelenföld|Ferenczváros|Józsefváros)', rest):
            pre = s[:m.start()]
            if not pre.strip(): continue
            best = (m, rest)
    hm = None
    for h in HELY.finditer(s):
        if h.start() > 5: hm = h
    if best and (not hm or hm.start() < best[0].start()):
        m, rest = best; name = s[:m.start()]; ker = kerulet(m[1]); cim = rest
    elif hm:
        name = s[:hm.start()]; ker = ''; cim = s[hm.start():]
    else:
        parts = LEAD.split(s)
        if len(parts) > 1 and len(parts[-1]) < 45 and UTCA.search(parts[-1]):
            name = ' '.join(parts[:-1]); ker = ''; cim = parts[-1]
        else:
            name = s; ker = ''; cim = ''
    name = LEAD.sub(' ', name)
    name = re.sub(r'\s+', ' ', name).strip(' ,.;—_-•»«„')
    cim = re.sub(r'\s+', ' ', cim).strip(' ,;_')
    return name, ker, cim

def colmin(its, col, MID):
    xs = sorted(x - (MID if col else 0) for x, y, t in its if (x < MID) == (col == 0))
    return xs[max(0, len(xs) // 50)] if xs else 0           # a hasáb bal széle (2. percentilis)

def parse_pages(pdfdir):
    pages = []
    for f in sorted(os.listdir(pdfdir)):
        if not f.endswith('.pdf'): continue
        a = int(re.findall(r'p(\d+)-', f)[0])
        for i, pg in enumerate(PdfReader(os.path.join(pdfdir, f)).pages):
            pages.append((a + i, pg))
    return sorted(pages, key=lambda p: p[0])

def main():
    tetelek = []; stat = {}; fej = None
    for n, pg in parse_pages(SRC):
        if n < P0 or n > P1: continue
        szakasz = 'budapest'
        W = float(pg.mediabox.width); MID = W * 0.43     # a 2. hasáb számai már x≈185 pt-nál kezdődnek
        its = page_items(pg)
        if not its: continue
        topy = max(i[1] for i in its)
        fejsor = ' '.join(i[2] for i in its if i[1] >= topy - 2)
        hw = re.findall(r'[A-ZÁÉÍÓÖŐÚÜŰ][a-záéíóöőúüű]+', fejsor)
        rng = (fold1(hw[0]), fold1(hw[-1])) if hw else None
        cur = None
        # betűválasztó sorok („I.”) a lapot sávokra bontják: olvasási sorrend sávonként 1. hasáb, majd 2. hasáb
        div = sorted({round(y) for x, y, t in its if re.fullmatch(r'\s*[A-ZÁÉÍÓÖŐÚÜŰ]{1,2}\.?\s*', t) and W * 0.3 < x < W * 0.6 and y < topy - 2}, reverse=True)
        hat = [topy - 2] + div + [-1e9]
        sav = [(hat[i], hat[i + 1]) for i in range(len(hat) - 1)]
        for (yt, yb), col in [(b, c) for b in sav for c in (0, 1)]:
            ci = [[x - (MID if col else 0) - colmin(its, col, MID), y, t] for x, y, t in its if (x < MID) == (col == 0) and yb < y < yt]
            L = lines_of(ci)
            for l in L:
                if l['num']:
                    if cur: tetelek.append(cur)
                    cur = {'oldal': n, 'y': round(l['y'], 1), 'hasab': col + 1, 'szakasz': szakasz, 'szam': l['num'], 'fej': fej, 'rng': rng, 'sorok': [l['txt']], 'x': l['x']}
                else:
                    t = l['txt']
                    if not t: continue
                    if re.fullmatch(r'[A-ZÁÉÍÓÖŐÚÜŰ]{1,3}\.?', t.strip()): continue      # betűválasztó („I.”)
                    if cur is None or (t.rstrip().endswith(':') and len(t) < 80) or (l['x'] and l['x'] > 70 and t[:1].isupper() and not re.search(ROM + r'[\.,]+\s*[A-ZÁÉ]', t) and len(t) < 70):
                        if cur: tetelek.append(cur); cur = None
                        fej = t.strip(' .:')
                        continue
                    cur['sorok'].append(t)
        if cur: tetelek.append(cur)
        stat[n] = sum(1 for l in L if l['num'])
    # összecsúszott tételek szétvágása (cím után közvetlenül új hívószám)
    SPL = re.compile(r'(?<=[\d\.\w])\s*[•o\-\*„\'·]?\s+(\d{1,2})\s?-\s?(\d)\s?(\d)\s+(?=[A-ZÁÉÍÓÖŐÚÜ])')
    uj = []
    for t in tetelek:
        raw = ' '.join(t['sorok'])
        ms = [m for m in SPL.finditer(raw) if UTCA.search(raw[:m.start()][-60:])]
        if not ms:
            uj.append(t); continue
        prev = 0; szam = t['szam']
        for m in ms + [None]:
            seg = raw[prev:(m.start() if m else len(raw))]
            d = dict(t); d['sorok'] = [seg]; d['szam'] = szam; d['szetvagva'] = 1
            uj.append(d)
            if m: szam = f'{m[1]}-{m[2]}{m[3]}'; prev = m.end()
    tetelek = uj
    last_top = None; last_fej = None; aktiv = None
    for t in tetelek:
        raw = ' '.join(t['sorok'])
        name, ker, cim = split_addr(raw)
        t['nyers'] = raw; t['nev'] = name; t['kerulet'] = ker; t['cim'] = cim
        if t['fej'] != last_fej:            # új kifejezett csoportfej
            last_fej = t['fej']; aktiv = t['fej']
        sub = False
        anya = aktiv if aktiv else last_top
        if anya and name:
            fi = fold1(name)
            kivul = t['rng'] and not (t['rng'][0] <= fi <= t['rng'][1])
            birt = re.match(r'^(A|Az)\s', name) or re.match(r'^[A-ZÁÉÍÓÖŐÚÜŰ][a-záéíóöőúüű\-]+(ja|je|ája|éje|sága|sége|ága|ége|ztálya|tálya|ára|ére|ása|ése|ete|elye|ősége|lete|tépe|fiókja|raktára|irodája|lakása|gyára|telepe|üzlete)\b', name)
            romai = re.match(r'^(?:[IVX]+|Vili|VI1|Vll)\b\.?\s*(?:\(|[a-z]|sz\.|és)', name)
            sub = bool(kivul or romai or (birt and len(name.split()) <= 7))
        if sub:
            t['teljes_nev'] = anya + ' – ' + name
        else:
            t['teljes_nev'] = name; last_top = name; aktiv = None
        for k in ('sorok', 'rng'): t.pop(k, None)
    json.dump(tetelek, open(os.path.join(OUT, 'tetelek_1917.json'), 'w'), ensure_ascii=False, indent=0)
    with open(os.path.join(OUT, 'tetelek_1917.csv'), 'w', newline='', encoding='utf-8') as fh:
        w = csv.DictWriter(fh, fieldnames=['oldal', 'y', 'hasab', 'szakasz', 'szam', 'fej', 'teljes_nev', 'nev', 'kerulet', 'cim', 'nyers', 'x', 'szetvagva'], delimiter=';')
        w.writeheader(); [w.writerow(t) for t in tetelek]
    print('tételek', len(tetelek), 'budapest', sum(t['szakasz'] == 'budapest' for t in tetelek),
          'kerülettel', sum(bool(t['kerulet']) for t in tetelek), 'cím nélkül', sum(not t['cim'] for t in tetelek))

if __name__ == '__main__':
    main()
