# 250a – a szaknévsor–betűrendes kötés újrafuttatása a mostani térképi rétegekkel (1917, 1936, 1947, 1948, 1949)
# Szabályok kötetenként változatlanok (182b: 1917; 183b: 1936, 1947, 1948, 1949):
#   1917: központ + hívószám kulcs; több jelöltnél a névhasonlóság dönt (partial_ratio), névküszöb nincs
#   1936–1949: hívószám (1936: d-ddd-dd, 1945 után ddd-ddd); több jelöltnél névhasonlóság; elfogadás, ha partial_ratio >= 60
#   vagy a szaknévsori név üres; az első olyan szám dönt, amelyhez van jelölt
# Visszaírás (182b/183b szerint): a kötött tétel rovatmezője 'szaknévsor: <rovatok>', ágazata a kötött szaknévsori tételek
#   leggyakoribb nem besorolatlan ágazata; 1945 után ágazat nélküli kötésnél a becslés marad, jelölés nélkül.
# Visszaállítás: a korábban kötött, most nem kötött (vagy ágazat nélkül kötött) tételek ágazata és címkéje a 069-es
#   kulcsszavas becslés a névből (ahogy N033g az új pontoknál); a soha nem kötött tételek változatlanok.
# Bemenet: W/elofizetok_<ev>.json (élő), U/07_szaknevsor/<kötet>_szaknevsor_tetelek.csv; kimenet: W-ben felülírva,
#   OUT/<kötet>_szaknevsor_tetelek_250.csv (új kapcs_id), OUT/250a_stat.json
import json, re, csv, collections, unicodedata, os
from rapidfuzz import fuzz

U = '/mnt/user-data/uploads/AI_BP_TELEFON/'
W = '/home/claude/w250/site/data/'
OUT = '/home/claude/w250/out/'
os.makedirs(OUT, exist_ok=True)
src = open(U + '03_kod/069_agazat_1906.py').read().split("T = json.load")[0].replace('/home/claude/work/site/data/', W)
K69 = {}; exec(src, K69); besorol = K69['besorol']
fold = lambda s: re.sub(r'[^a-z]', '', unicodedata.normalize('NFKD', (s or '').lower()).encode('ascii', 'ignore').decode())
SZ = {1917: '182_BPTEL_1917', 1936: '183_BPTEL_1936', 1947: '197_BPTEL_1947', 1948: '184_BPTEL_1948', 1949: '184_BPTEL_1949'}

def tk(kp, sz):
    return (fold(kp or 'budapest') or 'budapest', re.sub(r'\D', '', sz or ''))
def tel_kulcs17(t):
    m = re.match(r'\s*([A-Za-zÁÉÍÓÖŐÚÜŰáéíóöőúüű]+)?\s*(\d{1,3}\s?-\s?\d{2})', t or '')
    return tk(m.group(1) if m and m.group(1) else '', m.group(2) if m else t) if t else None

def ivbont(S):
    AG = S['agazatok']; c = collections.Counter()
    for t in S['tetelek']:
        if t[6] is None or t[6] < 0: c['agazat_nelkul'] += 1; continue
        r = str(t[7] or '')
        if r.startswith('szaknévsor') and AG[t[6]] != 'Besorolatlan': c['szaknevsor'] += 1
        elif r == 'becsült: lakás': c['lakas'] += 1
        else: c['becsult'] += 1
    return dict(c)

STAT = {}
for ev, nev in SZ.items():
    S = json.load(open(W + f'elofizetok_{ev}.json')); T = S['tetelek']; AG = S['agazatok']
    elotte = ivbont(S)
    E = list(csv.DictReader(open(U + f'07_szaknevsor/{nev}_szaknevsor_tetelek.csv', encoding='utf-8-sig'), delimiter=';'))
    ID = [t[9] for t in T]
    # --- index a mostani rétegből ---
    IDX = collections.defaultdict(list)
    if ev == 1917:
        for i, t in enumerate(T):
            k = tel_kulcs17(t[5])
            if k: IDX[k].append(i)
    else:
        TELRE = r'\d{3}-\d{3}' if ev >= 1945 else r'\d-\d{3}-\d{2}'
        for i, t in enumerate(T):
            for x in re.findall(TELRE, t[5] or ''): IDX[x].append(i)
    # --- kötés ---
    kapcs = collections.Counter(); hozza = collections.defaultdict(list); uj_id = []; reteg_szam = 0
    for e in E:
        szamok = (e.get('szamok') or '').split()
        tal = None; van_jelolt = False
        for sz in szamok:
            L = IDX.get(tk(e.get('kozpont'), sz)) if ev == 1917 else IDX.get(sz)
            if not L: continue
            van_jelolt = True
            sc = {i: fuzz.partial_ratio(fold(e.get('nev'))[:20], fold(T[i][2])[:40]) for i in L}
            b = max(sc, key=sc.get)
            if ev == 1917 or sc[b] >= 60 or not fold(e.get('nev'))[:4]: tal = b
            else: kapcs['nev_elteres'] += 1
            break
        reteg_szam += van_jelolt
        kapcs['kapcsolt' if tal is not None else ('nem' if szamok else 'szam_nelkul')] += 1
        uj_id.append(ID[tal] if tal is not None else '')
        if tal is not None: hozza[tal].append(e)
    regi_kot = {i for i, t in enumerate(T) if str(t[7] or '').startswith('szaknévsor')}
    # --- visszaállítás: a korábban kötött tételek becslése ---
    for i in regi_kot:
        a, kw = besorol(T[i][2] or ''); T[i][6] = a; T[i][7] = ('becsült: ' + kw) if a >= 0 else ''
    # --- visszaírás ---
    jelolt = 0; agazattal = 0
    for i, L in hozza.items():
        ags = collections.Counter(e['agazat'] for e in L if e.get('agazat') and e['agazat'] != 'Besorolatlan')
        if ev >= 1945 and not ags: continue
        if ev == 1917:
            rv = sorted({e['rovat'] + (' – ' + e['alrovat'] if e.get('alrovat') else '') for e in L})
        else:
            rv = sorted({e['rovat_hatalyos'] for e in L if e.get('rovat_hatalyos')})
        T[i][7] = ('szaknévsor: ' + ' · '.join(rv))[:200]; jelolt += 1
        if ags:
            a = ags.most_common(1)[0][0]
            if a not in AG: AG.append(a)
            T[i][6] = AG.index(a); agazattal += 1
    uj_kot = {i for i, t in enumerate(T) if str(t[7] or '').startswith('szaknévsor')}
    json.dump(S, open(W + f'elofizetok_{ev}.json', 'w'), ensure_ascii=False, separators=(',', ':'))
    # --- új kötési tábla ---
    with open(OUT + f'{nev}_szaknevsor_tetelek_250.csv', 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.DictWriter(f, fieldnames=list(E[0].keys()) + ['kapcs_id_regi'], delimiter=';')
        w.writeheader()
        for e, k in zip(E, uj_id):
            r = dict(e); r['kapcs_id_regi'] = e.get('kapcs_id', ''); r['kapcs_id'] = k; w.writerow(r)
    hiv = sum(1 for e in E if (e.get('szamok') or '').strip())
    regi_ervenyes = sum(1 for e in E if e.get('kapcs_id') and e['kapcs_id'] in set(ID))
    STAT[ev] = dict(szaknevsor_tetel=len(E), hivoszammal=hiv, szam_a_retegben=reteg_szam,
                    szam_a_retegben_arany=round(reteg_szam / hiv, 3), kapcsolas=dict(kapcs),
                    kapcsolt_arany_hivoszamosbol=round(kapcs['kapcsolt'] / hiv, 3),
                    regi_kapcsolt=sum(1 for e in E if e.get('kapcs_id')), regi_kapcsolt_ervenyes_azonositoval=regi_ervenyes,
                    kapcs_id_valtozott=sum(1 for e, k in zip(E, uj_id) if (e.get('kapcs_id') or '') != k),
                    terkepi_tetel_jelolve_elotte=len(regi_kot), terkepi_tetel_jelolve_utana=len(uj_kot),
                    jelolve_es_agazattal=agazattal, csak_elotte=len(regi_kot - uj_kot), csak_utana=len(uj_kot - regi_kot),
                    alap_elotte=elotte, alap_utana=ivbont(S), terkepi_tetel=len(T))
    print(ev, {k: v for k, v in STAT[ev].items()})
json.dump(STAT, open(OUT + '250a_stat.json', 'w'), ensure_ascii=False, indent=1)
