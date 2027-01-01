"""B003 – A BFL büntetőügy-letöltés feldolgozása.

Bemenet: bfl_bunteto_*.ndjson (egy rekord soronként: {id, meta{...}, p[{...}]})
Kimenet:  B003_ugy.csv, B003_ugy_szemely.csv, B003_stat.json

Használat: python B003_feldolgozas.py <bemeneti_mappa> <kimeneti_mappa>
"""
import csv, glob, json, os, re, sys
from collections import Counter

ROMAN = {'I': 1, 'II': 2, 'III': 3, 'IV': 4, 'V': 5, 'VI': 6, 'VII': 7, 'VIII': 8,
         'IX': 9, 'X': 10, 'XI': 11, 'XII': 12, 'XIII': 13, 'XIV': 14, 'XV': 15,
         'XVI': 16, 'XVII': 17, 'XVIII': 18, 'XIX': 19, 'XX': 20, 'XXI': 21, 'XXII': 22}

# vádosztályozás: sorrend számít (az első találat nyer)
KATEG = [
    ('nepbirosag_igazolas', r'81/1945|1440/1945|1080/1945|igazol|népbíró|háborús bűn|népellenes|1946\.?\s*vii|volksbund|kegyelmi|újrafelvétel'),
    ('politikai_1919', r'1919|tanácsköztársaság|forradalmi törvényszék|vörös ?őr|direktórium|házbizalmi|kommunis'),
    ('politikai', r'izgat|felforgat|kormányzó|királysért|nemzet megbecs|tüntet|sztrájk|lázad|lázít|hűtlenség|állam ?ellen|munkásmozg|röpirat|szervezkedés|politikai|tiltott közlés|tilos közlés|feldícsér|véderő ellen|választói jog'),
    ('sajto_becsulet', r'sajtó|rágal|becsületsért|hitelrontás'),
    ('gazdasagi', r'csalás|csalárd|sikkaszt|uzsora|csőd|bukás|adócsal|árdrágít|okirat.?hamis|pénzhamis|hamis pénz|vesztegetés|hűtlen kezel|zugirász|hitelsért|védjegy|jövedéki|külföldi követelés|valuta|árurejt|közellátás'),
    ('vagyon_elleni', r'lopás|rablás|orgazd|betörés|zsarol|jogtalan haszn|jogtalan elsajátít|tulajdon ellen|rongál'),
    ('szemely_elleni', r'emberöl|gyilkos|testi sért|személyes szabadság|magánlaksért|fenyeget|erőszak|közveszély|magzatelhajt'),
]
NEPB_SOROZAT = ('XXV.1.a', 'XXV.1.b', 'XXV.2.b')


def parse_addr(a):
    a = (a or '').strip()
    out = {'bp': 0, 'kerulet': '', 'utca': '', 'hazszam': '', 'cim_szint': 'nincs'}
    if not a:
        return out
    if not re.match(r'^(Budapest|Bp\b)', a, re.I):
        out['cim_szint'] = 'nem_budapest'
        return out
    out['bp'] = 1
    rest = re.sub(r'^(Budapest|Bp\.?)[,\s]*', '', a, flags=re.I)
    mk = re.match(r'([IVX]{1,5})\.?\s*(ker(?:\.|ület\b))?[,\s]*', rest)
    if mk and mk.group(1) in ROMAN and (mk.group(0).strip().endswith('.') or mk.group(2)):
        out['kerulet'] = ROMAN[mk.group(1)]
        rest = rest[mk.end():]
    ma = re.match(r'(\d{1,2})\.\s*(?:ker(?:\.|ület\b)\s*)?(?=[A-ZÁÉÍÓÖŐÚÜŰ])', rest)
    if not out['kerulet'] and ma and 1 <= int(ma.group(1)) <= 22:
        out['kerulet'] = int(ma.group(1))
        rest = rest[ma.end():]
    rest = re.sub(r'^ker(?:\.|ület\b)[,\s]*', '', rest, flags=re.I)
    mh = re.search(r'(?<![\w/])(\d+(?:\s*[-–]\s*\d+)?(?:/?[a-zA-Z](?![a-záéíóöőúüű]))?)\s*\.?', rest)
    if mh:
        out['utca'] = rest[:mh.start()].strip(' ,.')
        out['hazszam'] = re.sub(r'\s+', '', mh.group(1))
    else:
        out['utca'] = rest.strip(' ,.')
    if out['utca'] and out['hazszam']:
        out['cim_szint'] = 'hazszam'
    elif out['utca']:
        out['cim_szint'] = 'utca'
    elif out['kerulet']:
        out['cim_szint'] = 'kerulet'
    else:
        out['cim_szint'] = 'csak_budapest'
    return out


def kategoria(szoveg):
    s = szoveg.lower()
    for k, rx in KATEG:
        if re.search(rx, s):
            return k
    return 'egyeb' if s.strip() else 'ismeretlen'


def main(inp, outd):
    os.makedirs(outd, exist_ok=True)
    recs, dup, files = {}, 0, sorted(glob.glob(os.path.join(inp, 'bfl_bunteto_*.ndjson')))
    for f in files:
        with open(f, encoding='utf-8') as fh:
            for line in fh:
                line = line.strip()
                if not line:
                    continue
                r = json.loads(line)
                if r['id'] in recs:
                    dup += 1
                    continue
                recs[r['id']] = r
    ugy_rows, szem_rows = [], []
    for rid in sorted(recs):
        r = recs[rid]; m = r['meta']
        jelzet = m.get('Levéltári jelzet', '')
        parts = [x.strip() for x in jelzet.split(' - ')]
        sorozat = parts[1] if len(parts) > 1 else ''
        try:
            ev = int(m.get('Évszám', '')[:4])
        except ValueError:
            ev = ''
        jogcimek = [p.get('Jogcím', '') for p in r['p'] if p.get('Jogcím')]
        leiras = m.get('Ügyleírás', '')
        kat = kategoria(' '.join(jogcimek) + ' ' + leiras + ' ' + m.get('Megjegyzés', ''))
        # a népbíróság és a népügyészség sorozataiban a paragrafus-számos / fellebbezési tételek is ide tartoznak
        if sorozat in NEPB_SOROZAT and kat in ('egyeb', 'ismeretlen', 'politikai_1919', 'politikai'):
            kat = 'nepbirosag_igazolas'
        if kat == 'nepbirosag_igazolas' and ev != '' and ev < 1945:
            kat = 'egyeb'      # 1945 előtt a 'kegyelmi', 'igazol' stb. nem népbírósági ügy
        ugy_rows.append({
            'id': rid, 'jelzet': jelzet, 'sorozat': sorozat, 'ev': ev,
            'ugyszam': m.get('Ügyszám', ''), 'ugytipus': m.get('Ügytípus', ''),
            'leiras': leiras, 'megjegyzes': m.get('Megjegyzés', ''),
            'kategoria': kat, 'n_szemely': len(r['p']),
            'url': f'https://archives.hungaricana.hu/hu/lear/Bunteto/{rid}/'})
        for i, p in enumerate(r['p']):
            a = parse_addr(p.get('Lakhely/telephely', ''))
            kor = p.get('Életkor', '')
            try:
                szev = ev - int(re.match(r'\d+', kor).group()) if ev and kor else ''
            except (AttributeError, ValueError):
                szev = ''
            szem_rows.append({
                'id': rid, 'sorszam': i + 1, 'nev': p.get('Név', ''),
                'szerep': p.get('Szerepe az ügyben', ''),
                'szuletesi_hely': p.get('Születési hely', ''), 'eletkor': kor,
                'szuletesi_ev_becsult': szev,
                'foglalkozas': p.get('Státus/foglalkozás', ''), 'vallas': p.get('Vallás', ''),
                'lakcim_nyers': p.get('Lakhely/telephely', ''), **a,
                'jogcim': p.get('Jogcím', ''), 'ev': ev, 'kategoria': kat})
    for name, rows in (('B003_ugy.csv', ugy_rows), ('B003_ugy_szemely.csv', szem_rows)):
        with open(os.path.join(outd, name), 'w', newline='', encoding='utf-8-sig') as fh:
            w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
            w.writeheader(); w.writerows(rows)

    def per(ev):
        if ev == '': return 'ismeretlen'
        return '1945 előtt' if ev < 1945 else ('1945–1949' if ev < 1950 else '1950 után')
    stat = {
        'fajlok': len(files), 'rekord': len(recs), 'duplikatum': dup, 'szemely': len(szem_rows),
        'max_id': max(recs) if recs else None,
        'hianyzo_id_1_max': (max(recs) - len(recs)) if recs else None,
        'idoszak': Counter(per(u['ev']) for u in ugy_rows),
        'sorozat_idoszak': Counter(f"{u['sorozat']} | {per(u['ev'])}" for u in ugy_rows).most_common(40),
        'ev_1945_elott': sorted(Counter(u['ev'] for u in ugy_rows if u['ev'] != '' and u['ev'] < 1950).items()),
        'kategoria_1945_elott': Counter(u['kategoria'] for u in ugy_rows if u['ev'] != '' and u['ev'] < 1945),
        'kategoria_1945_49': Counter(u['kategoria'] for u in ugy_rows if u['ev'] != '' and 1945 <= u['ev'] < 1950),
        'cim_szint_1945_elott': Counter(s['cim_szint'] for s in szem_rows if s['ev'] != '' and s['ev'] < 1945),
        'cim_szint_1945_49': Counter(s['cim_szint'] for s in szem_rows if s['ev'] != '' and 1945 <= s['ev'] < 1950),
        'cim_szint_kategoria_1945_elott': {k: Counter(s['cim_szint'] for s in szem_rows if s['kategoria'] == k and s['ev'] != '' and s['ev'] < 1945)
                                           for k, _ in KATEG + [('egyeb', ''), ('ismeretlen', '')]},
        'szerep': Counter(s['szerep'] for s in szem_rows).most_common(15),
    }
    with open(os.path.join(outd, 'B003_stat.json'), 'w', encoding='utf-8') as fh:
        json.dump(stat, fh, ensure_ascii=False, indent=1, default=dict)
    print(json.dumps({k: stat[k] for k in ('fajlok', 'rekord', 'duplikatum', 'szemely', 'max_id', 'idoszak')}, ensure_ascii=False, default=dict))


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
