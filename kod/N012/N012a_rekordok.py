# N012a – egységes rekordtábla: minden személy- és szervezetrekord egy sémában
# források: telefonkönyvek 1906–1950 (honlapi táblák), háztulajdonosok 1926/1931/1933/1938/1942, közjegyzői résztvevők 1920–1944
# kimenet: rekordok.parquet (rec_id, forras, ev, nev, nkey, sur, giv, szervezet, ker, utca, hsz, haz1933, lat, lon, foglalkozas, agazat, ceg_kulcs, kapcsolt_haz, szerep)
import json, re, sys, unicodedata, collections
import pandas as pd, numpy as np
sys.path.insert(0, '/home/claude/N010'); from n010_common import load, EVEK, fold, nstreet, ORG, digits
F = '/mnt/user-data/uploads/AI_BP_TELEFON/'; OUT = '/home/claude/N012/out/'
TITLES = r'^(?:(?:özv|dr|ifj|id|néhai|vitéz|v|br|gr|b|gróf|báró|ifj\.|özv\.)\.?\s+)+'
def nkey_full(n):
    n = re.sub(r'[,(].*$', '', str(n or ''))                       # a vessző utáni foglalkozás / megjegyzés le
    n = re.sub(TITLES, '', n.strip(), flags=re.I)
    w = re.findall(r"[a-z]{2,}", fold(n))
    w = [x for x in w if x not in ('dr', 'ifj', 'id', 'ozv', 'nehai', 'vitez', 'br', 'gr')]
    return ' '.join(w[:2])
ROMS = ['XIV', 'XIII', 'XII', 'XI', 'X', 'IX', 'VIII', 'VII', 'VI', 'V', 'IV', 'III', 'II', 'I']
def parse_addr(s):
    s = str(s or '').strip()
    if not s or s.lower() == 'nan': return (None, None, None)
    s = re.sub(r'^budapest[,\s]*', '', s, flags=re.I)
    m = re.match(r'^([IVX]+)[.,]?\s+(.*)$', s); ker = None
    if m and m.group(1) in ROMS: ker, s = m.group(1), m.group(2)
    m = re.match(r'^(.*?\D)\s*(\d+)', s)
    if not m: return (ker, None, None)
    st = nstreet(m.group(1)); return (ker, st if len(st) >= 3 else None, int(m.group(2)))
R = []
# ---------- telefonkönyvek ----------
for y in EVEK:
    S = json.load(open(F + f'08_honlap/hallo-budapest/data/elofizetok_{y}.json')); M = S['mezok']; A = S['agazatok']
    for r in S['tetelek']:
        d = dict(zip(M, r))
        ker, st, hs = parse_addr(d['cim'])
        R.append(dict(rec_id=f'T{y}:{d["id"]}', forras='telefonkonyv', ev=y, nev=d['nev'], ker=ker, utca=st, hsz=hs, lat=d['lon'] and d['lat'], lon=d['lon'],
                      foglalkozas=d.get('jelleg') or '', agazat=A[d['agazat']] if isinstance(d['agazat'], int) and d['agazat'] >= 0 else '', tel=d['tel'], szerep='elofizeto'))
print('telefon', len(R))
# ---------- háztulajdonosok ----------
def owners(fn, ev, sep, hazcol, lakcol):
    H = pd.read_csv(F + fn, sep=sep, dtype=str)
    H = H[H.tetel_tipus == 'ingatlan'] if 'tetel_tipus' in H else H
    out = []
    for r in H.itertuples():
        nev = getattr(r, 'tulajdonos_nev')
        if not isinstance(nev, str): continue
        h33 = getattr(r, hazcol) if hazcol else None
        lak = getattr(r, lakcol) if lakcol else None
        hk, hs_, hh = r.kerulet, nstreet(r.utca) if isinstance(getattr(r, 'utca', None), str) else None, None
        if isinstance(getattr(r, 'hazszam', None), str):
            m = re.match(r'\d+', r.hazszam); hh = int(m.group()) if m else None
        if isinstance(lak, str) and re.match(r'^\s*(ugyanott|u\.\s*o)', lak, re.I): ker, st, hs = hk, hs_, hh
        else: ker, st, hs = parse_addr(lak)
        # többtulajdonosos sor: „X és Y” – a nevek szétbontása (a társtulajdonos is rekord)
        for i, part in enumerate(re.split(r'\s+és\s+(?!fia|társa|tsa|neje|férje)', nev)):
            out.append(dict(rec_id=f'H{ev}:{r.haz_id}:{i}', forras='haztulajdon', ev=ev, nev=part, ker=ker, utca=st, hsz=hs, foglalkozas='', agazat='',
                            kapcsolt_haz=(r.haz_id if ev == 1933 else (h33 if isinstance(h33, str) else None)), szerep='tulajdonos',
                            tulajdonos_tipus=getattr(r, 'tulajdonos_tipus', None)))
    return out
R += owners('12_ingatlan_cimtar/177_haztulajdonosok_1926.csv', 1926, ';', 'haz1933', 'tulajdonos_lakcim')
R += owners('12_ingatlan_cimtar/174_hazjegyzek_1931.csv', 1931, ';', 'haz1933', None)
R += owners('12_ingatlan_cimtar/048_haztulajdonosok_1933.csv', 1933, ';', None, 'tulajdonos_lakcim')
R += owners('12_ingatlan_cimtar/172_ingatlanok_1942.csv', 1942, ',', 'haz1933', 'tulajdonos_lakcim')
E = pd.read_csv(F + '12_ingatlan_cimtar/173_haztulajdonosok_1938.csv', sep=';', dtype=str)
for r in E.itertuples():
    if not isinstance(r.tulajdonos_nev, str): continue
    _, st, hs = parse_addr(r.lakcim)
    R.append(dict(rec_id=f'H1938:{r.id}', forras='haztulajdon', ev=1938, nev=r.tulajdonos_nev, ker=r.lak_kerulet if isinstance(r.lak_kerulet, str) else None, utca=st, hsz=hs,
                  foglalkozas='', agazat='', szerep='tulajdonos', tulajdonos_tipus=r.tulajdonos_tipus, haz_kerulet_1938=r.kerulet))
print('+tulajdonos', len(R))
# ---------- közjegyzői résztvevők ----------
K = pd.read_csv(F + '10_halozat/164_kj_kapcsolatok.csv', dtype=str)
for r in K.itertuples():
    if not isinstance(r.szemely, str): continue
    lak = r.lakhely if isinstance(r.lakhely, str) else ''
    bp = bool(re.match(r'^\s*budapest', lak, re.I)) or bool(re.match(r'^\s*[IVX]+\.', lak))
    ker, st, hs = parse_addr(lak) if bp else (None, None, None)
    R.append(dict(rec_id=f'K:{r.id}', forras='kozjegyzoi', ev=int(r.ev), nev=r.szemely, ker=ker, utca=st, hsz=hs, foglalkozas=r.statusz if isinstance(r.statusz, str) else '',
                  agazat='', ceg_kulcs=r.ceg_kulcs if isinstance(r.ceg_kulcs, str) else None, szerep='jegyzo', kulfoldi=(not bp and bool(lak))))
D = pd.DataFrame(R)
D['nkey'] = D.nev.map(nkey_full)
D['szervezet'] = D.nev.fillna('').str.contains(ORG) | D.get('tulajdonos_tipus', pd.Series(index=D.index, dtype=str)).isin(['ceg', 'kozuleti', 'egyhazi', 'fovaros', 'allam', 'egyesulet', 'kozt'])
D['sur'] = D.nkey.str.split().str[0]; D['giv'] = D.nkey.str.split().str[1]
D['dr'] = D.nev.fillna('').str.contains(r'\bdr\b', case=False)
for c in ['lat', 'lon']: D[c] = pd.to_numeric(D[c], errors='coerce')
D.to_pickle(OUT + 'N012_rekordok.pkl')
print(D.groupby(['forras']).size().to_dict(), 'szemely-rekord:', int((~D.szervezet & D.nkey.str.count(' ').eq(1)).sum()))
print('cím ismert:', D.groupby('forras').apply(lambda g: round(float(g.utca.notna().mean()), 3)).to_dict())
