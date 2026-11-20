# 048 – Budapesti ingatlanok címtára 1933: szövegréteg -> tételek
import re, glob, json, collections, unicodedata, csv, sys
SRC = '/mnt/user-data/uploads/AI_BP_TELEFON/12_ingatlan_cimtar/szoveg/'
ROM = ['I','II','III','IV','V','VI','VII','VIII','IX','X']
RN = {r: i+1 for i, r in enumerate(ROM)}

def fold(s): return unicodedata.normalize('NFKD', (s or '').lower()).encode('ascii', 'ignore').decode()

# --- oldalak ---
pages = []
for f in sorted(glob.glob(SRC + 'ingatlan1933_*.txt')):
    cur = None
    for line in open(f, encoding='utf-8'):
        m = re.match(r'=====OLDAL (\d+)=====', line)
        if m: cur = int(m.group(1)); pages.append([cur, []]); continue
        pages[-1][1].append(line.rstrip('\n'))
pages.sort()
pages = [p for p in pages if 51 <= p[0] <= 818]

HDR = re.compile(r'^(I|II|III|IV|V|VI|VII|VIII|IX|X)\s?\.\s*([A-ZÁÉÍÓÖŐÚÜŰ^\'"][^\d]{2,60})$')
SUFX = r'(?:utca|ucca|u[ií]ca|atca|uíca|ut|út|tér|tere|k[öo]z|sor|fasor|krt|körút|rakpart|rkp|lejtő|l[eé]pcső|Iépcső|sétány|d[űü]lő|park|liget|árok|udvar|hegy|domb|kert|telep|sziget|határ|major|sugárút|ösvény)'
HDR2 = re.compile(r'^(I|II|III|IV|V|VI|VII|VIII|IX|X)\s?[\.,]\s*[!\^\'"»\*]?\s*([^\d,;—]{1,50}?[-\s\'’]' + SUFX + r')\b[\.,]?\s*(.*)$')
HN = re.compile(r'^([0-9SlIO]{1,4}(?:\s?/\s?[^\s,]{1,3})?(?:\s?[—–-]\s?[0-9SlIO]{1,4}(?:\s?/\s?[a-z])?)*)\s+(\S.*)$')
NOTSTART = re.compile(r'^(P\b|P\.|hold|öl|em\b|em\.|n\.?\s*öl|kat)', re.I)
RUNHEAD = re.compile(r'^[^\d,]{3,60}[-\s](utca|ut|út|tér|köz|sor|krt|körút|rakpart|lejtő|lépcső|sétány|fasor|dűlő|dülő|park|liget|tere|árok|udvar|hegy|ucca|u)\.?\s*[—–-]{1,2}\s*\S', re.I)

def hn_ok(tok):
    return bool(re.search(r'\d', tok)) or tok in ('S', 'I', 'II', 'SS', 'l', 'll')

def ocrnum(tok):
    return tok.replace('S', '3').replace('l', '1').replace('I', '1').replace('O', '0')

entries = []; heads = []
ker = None; street = None; cur = None; stat = collections.Counter()
def flush():
    global cur
    if cur and cur['sorok']: entries.append(cur)
    cur = None
for pg, lines in pages:
    for ln in lines:
        s = ln.strip()
        if not s: continue
        if 'kerület' in s and ' tb' not in s and len(s) < 90:
            m = re.search(r'\b(I|II|III|IV|V|VI|VII|VIII|IX|X)\s?\.\s*kerület', s)
            if m and (ker is None or RN[m.group(1)] >= RN[ker]): ker = m.group(1)
            stat['futofej_kerulet'] += 1; continue
        m = HDR2.match(s); rest = ''
        if m and not re.search(r'Telefon|szám|\bem\b|kerület|kerfilet|Lásd', s):
            rest = m.group(3).strip(' —–-')
        else:
            m = HDR.match(s) if ('Lásd' not in s and ',' not in s) else None
        if m:
            k2 = m.group(1)
            if ker is None or RN[k2] in (RN[ker], RN[ker] + 1):
                flush(); ker = k2
                street = re.sub(r'[\.\s_—–\-,]+$', '', m.group(2)).lstrip('^\'"!»*i ').strip()
                street = re.sub(r"['’]\s*[Uu]tca$", '-utca', street)
                heads.append(dict(kerulet=ker, utca=street, oldal=pg)); stat['utcafej'] += 1
                if not rest or re.fullmatch(r'[\d\s\.\'‘]{1,5}', rest): continue
                s = rest
        if RUNHEAD.match(s) and ' tb' not in s and 'Lásd' not in s:
            stat['futofej_utca'] += 1; continue
        if re.fullmatch(r'[\d\s_—–\-\.\|■!]{1,6}', s): stat['zaj'] += 1; continue
        m = HN.match(s)
        newent = False
        if m and hn_ok(m.group(1).split('/')[0].split('—')[0].strip()) and not NOTSTART.match(m.group(2)):
            if re.match(r'^[A-ZÁÉÍÓÖŐÚÜŰa-záéíóöőúüű\.\'„"(]', m.group(2)): newent = True
        dash = re.match(r'^[—–-]\s+([A-ZÁÉÍÓÖŐÚÜŰ].*)$', s)
        if newent or dash:
            flush()
            if street is None: stat['utca_elotti'] += 1
            hn = '' if dash else re.sub(r'\s', '', m.group(1))
            cur = dict(kerulet=ker, utca=street, oldal=pg, hazszam_ocr=hn, hazszam=ocrnum(hn), sorok=[(dash or m).group(1 if dash else 2)])
        elif cur is not None:
            if cur['sorok'][-1].endswith('-') and not cur['sorok'][-1].endswith(' -'):
                cur['sorok'][-1] = cur['sorok'][-1] + s
            else:
                cur['sorok'].append(s)
        else:
            stat['arva_sor'] += 1
flush()

# --- mezők ---
def norm(t):
    t = re.sub(r'\s+', ' ', t)
    t = re.sub(r'\bh\s?[i1lí]?\s?[s3S]\s?[zZa]\b\.?', 'hsz', t)
    t = re.sub(r'\b[öÖoO][li1I]\b\.?', 'öl', t)
    t = re.sub(r'\bt\s?[ií]?\s?[bhl][i1]?\b\)?\.?', 'tb', t)
    t = re.sub(r'\btb(?=\d)', 'tb ', t)
    t = re.sub(r'\bu\s?[\.,]\s?[oq0]\b\.?', 'u. o.', t)
    return t.strip()

TIPUS = [(r'\bcs\s?v\b', 'családi villa'), (r'\bcs\s?h\b', 'családi ház'), (r'\bb\s?v\b', 'bérvilla'),
         (r'(?:^|,)\s*v\s*[\.,]?\s*$', 'villa'), (r'(?:^|,)\s*[t\(]?\s*t\s*[\.,!]?\s*$', 'telek')]
def roman_floor(t):
    if re.search(r'f[eé]l\s*em', t): return 0.5
    m = re.findall(r'\b([IVX]{1,4}|[1lIH]{1,3})\s*em\b', t)
    if m:
        r = m[-1].replace('l', 'I').replace('1', 'I').replace('H', 'II')
        v = 0; prev = 0
        for ch in reversed(r):
            x = {'I': 1, 'V': 5, 'X': 10}[ch]; v = v - x if x < prev else v + x; prev = max(prev, x)
        return float(v)
    if re.search(r'\bfsz\b|földszint', t): return 0.0
    return None
def money(t, kind):
    pat = r'\ba\s?[a-z]?\s?%s\s?[i]?\s?b\b\.?\s*(\d[\d ]{0,6})\s*P' % ('m' if kind == 'amb' else 'k')
    return sum(int(x.replace(' ', '')) for x in re.findall(pat, t)) or None

OWNT = [
 ('fovaros', r'Közmunkák|Sz\.?\s?f[őoö]v|Közönsége|Székesfőv|Fővárosi?\b(?!.*rt)'),
 ('allam', r'Kincst|Magyar Állam|m\.\s?kir\.|Magy\.\s?kir|államvasut|M\.\s?Á\.\s?V|\bÁllam\b|honvéd|Postakincst'),
 ('egyhazi', r'egyház|plébán|hitközs|\bzárd|apátság|\brend\b|rendház|káptalan|püspök|templom|\bref\.|\bev\.|\brk\.|r\. k\.|izr\.|ferences|piarista|irgalmas|szerzetes|kolostor|egyházközs'),
 ('ceg', r'\br\.?\s?-?\s?t\b|\bRt\b|\brt\.|részvény|\bBank|Takarék|Biztosító|\bkft|\bgyár|Társulat|Vállalat|\bcég|Kereskedelmi|Ipari|\bTestvérek\b|utóda|& Co|és Társa\b|és Fia\b|és Fiai\b|Építő|Szövetkezet'),
 ('egyesulet', r'Egyesület|Egylet|Alap\b|Alapítvány|Intézet|Kórház|Társaság|Szövetség|Kaszinó|Club|Klub|Egyetem|Iskola|Akadémia|Múzeum|Menház|Árvaház|Kamara|Körzet'),
]
def owner_type(n):
    for k, p in OWNT:
        if re.search(p, n, re.I if k in ('egyhazi', 'egyesulet') else 0): return k
    if re.search(r'hagyaték|örökös|néhai|\bnéh\.', n, re.I): return 'hagyatek'
    if re.search(r'\bés\s+(tsai|tsa|társai|testv|test\b|gyermek|fiai|leánya)', n, re.I) or re.search(r'\bés\b.*\bés\b', n): return 'tulajdonostarsak'
    if re.search(r'\bés\s+neje\b|\bés\s+férje\b', n, re.I): return 'hazaspar'
    if ' és ' in n: return 'tulajdonostarsak'
    return 'maganszemely'

PREF = re.compile(r'^(?:(?:özv|dr|ifj|id|néhai|néh|kk|kisk|br|báró|gr|gróf|v|vitéz|lovag|özv\.?\s*dr|D r|dir)\.?,?\s+)+', re.I)
def person_key(n):
    n = PREF.sub('', n.strip(" .,'\"„")).strip()
    n = re.split(r'\s+és\s+|,|\(', n)[0]
    m = re.match(r"^([A-ZÁÉÍÓÖŐÚÜŰ][a-záéíóöőúüűA-Z\-']{2,})\s+([A-ZÁÉÍÓÖŐÚÜŰ][a-záéíóöőúüű]{2,})", n)
    if not m: return None
    return fold(m.group(1)) + '|' + fold(m.group(2))

rows = []; nolasd = 0
for i, e in enumerate(entries):
    raw = ' '.join(e['sorok']); t = norm(raw)
    r = dict(haz_id='H1933-%05d' % (i + 1), forras_id='INGC1933', ev=1933, oldal=e['oldal'], kerulet=e['kerulet'], utca=e['utca'],
             hazszam=e['hazszam'], eredeti=raw)
    L = re.match(r'^L\s?[aáä]\s?s\s?[il1]?\s?d\b\.?,?\s*(.+?)[\.,]?\s*$', t)
    if L:
        r.update(tetel_tipus='hivatkozas', lasd=L.group(1)); rows.append(r); continue
    m = re.search(r',?\s*\btb\b\.?\s*[\'\.,]?\s*(\d[\d]*)', t)
    pre = t[:m.start()] if m else t
    r['telekkonyvi_betet'] = m.group(1) if m else ''
    h = re.search(r'\bhsz\b\.?\s*[\.,]?\s*(\d+(?:\s?/\s?\d+)*)', t); r['helyrajzi_szam'] = re.sub(r'\s', '', h.group(1)) if h else ''
    hold = re.search(r'(\d+)\s*hold', t)
    if hold:
        o = re.search(r'hold\s+és\s+([\d]+(?:[.,]\s?\d+)?)', t); ol = float(o.group(1).replace(',', '.').replace(' ', '')) if o else 0.0
        area = int(hold.group(1)) * 1600 + ol
    else:
        o = re.search(r'\böl\b\.?\s*(\d+(?:[.,]\s?\d{1,2})?)', t); area = float(o.group(1).replace(',', '.').replace(' ', '')) if o else None
    r['terulet_negyszogol'] = area; r['terulet_m2'] = round(area * 3.5966, 1) if area else None
    rest = t[h.end():] if h else (t[m.end():] if m else '')
    r['emelet'] = roman_floor(rest)
    r['amb_pengo'] = money(rest, 'amb'); r['akb_pengo'] = money(rest, 'akb')
    tail = re.sub(r'\s+', ' ', rest).strip()
    typ = ''
    for p, lab in TIPUS:
        if re.search(p, tail): typ = lab; break
    if not typ:
        seg = [x.strip(' .') for x in tail.split(',') if x.strip(' .')]
        if seg and not re.search(r'\d|^(fsz|em|akb|amb|öl)', seg[-1]) and len(seg[-1]) > 3: typ = seg[-1]
    r['rendeltetes'] = typ
    # tulajdonos + lakcím
    parts = [x.strip() for x in re.split(r',\s*', pre.strip(' ,;')) if x.strip()]
    name = parts[0] if parts else ''
    j = 1
    while j < len(parts) and re.fullmatch(r'(és\s+)?(tsai|tsa|társai|testv\.?|test|neje)', parts[j].strip(' .'), re.I):
        name += ' ' + parts[j]; j += 1
    addr = ', '.join(parts[j:]).strip(' ,')
    if re.search(r'\s+u\s?[\.,-]?\s?[oöq0]\.?$', name) and not addr:
        name = re.sub(r'\s+u\s?[\.,-]?\s?[oöq0]\.?$', '', name); addr = 'u. o.'
    r['tulajdonos_nev'] = re.sub(r'^[\'"„;:\.]+', '', name).strip()
    r['tulajdonos_lakcim'] = 'ugyanott' if re.fullmatch(r'u\s?[\.,\-]?\s?[oöq0]\.?', addr.strip(' ,.')) or addr.startswith('u. o') else addr
    r['tulajdonos_tipus'] = owner_type(r['tulajdonos_nev'])
    r['no'] = int(bool(re.search(r'né\b|né,', r['tulajdonos_nev'])) or bool(re.search(r'\bözv\b', r['tulajdonos_nev'], re.I)))
    r['szemely_kulcs'] = person_key(r['tulajdonos_nev']) if r['tulajdonos_tipus'] in ('maganszemely', 'hazaspar', 'tulajdonostarsak', 'hagyatek') else None
    r['tetel_tipus'] = 'ingatlan' if m else 'hianyos'
    rows.append(r)

json.dump(dict(rows=rows, heads=heads, stat=stat), open('/home/claude/work/ing/ing1933.json', 'w'), ensure_ascii=False)
c = collections.Counter(r['tetel_tipus'] for r in rows)
print(len(pages), 'oldal', len(heads), 'utcafej', dict(stat), dict(c))
I = [r for r in rows if r['tetel_tipus'] == 'ingatlan']
for k in ['helyrajzi_szam', 'terulet_negyszogol', 'emelet', 'tulajdonos_nev', 'rendeltetes', 'szemely_kulcs']:
    print(k, round(100 * sum(1 for r in I if r.get(k) not in (None, '')) / len(I), 1))
print(collections.Counter(r['tulajdonos_tipus'] for r in I).most_common())
print(collections.Counter(r['rendeltetes'] for r in I).most_common(15))
print(collections.Counter(r['kerulet'] for r in I))
