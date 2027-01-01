# N004c – tőkeáramlás kerületi szinten: a magántulajdonos lakóhelye -> az ingatlan kerülete, 1933, 1938, 1942
# 1933: régi (1930 előtti) tízkerületes keret; 1938, 1942: új keret. A lakcím kerületét utcanév-gazetteer adja
# (az azonos keretű telefonkönyv utcái, csak egyetlen kerületben előforduló utcanévvel): 1933 -> 1929-es, 1938/1942 -> 1936-os telefonkönyv.
import json, re, collections
import pandas as pd, numpy as np
import importlib.util
spec = importlib.util.spec_from_file_location('a', '/home/claude/N004/N004a_osszekotes.py'); A = importlib.util.module_from_spec(spec); spec.loader.exec_module(A)
OUT = '/home/claude/N004/'; BASE = A.BASE
MAGAN33 = ['magánszemély', 'házaspár', 'tulajdonostársak', 'hagyaték']

def gazetteer(ev):
    T = A.load_tel(ev); g = collections.defaultdict(collections.Counter)
    for r in T.itertuples():
        if r.ker and r.utca: g[A.nstreet(r.utca)][r.ker] += 1
    out = {}
    for k, c in g.items():
        if len(k) < 4: continue
        top, n = c.most_common(1)[0]
        if n / sum(c.values()) >= 0.9 and n >= 2: out[k] = top      # gyakorlatilag egy kerületben
    return out

def lak_ker(s, gz, keys):
    s = str(s or '').strip(' .,')
    if not s or s.lower() in ('nan',): return 'ismeretlen'
    if re.match(r'^(ugyanott|u\.\s*o\.?|uo|ui o)$', s.lower()): return 'helyben'
    m = re.match(r'^([IVX]+)[.,]\s*(.*)', s)
    if m and m.group(1) in A.ROM: return m.group(1)
    m = re.match(r'^(.*?\D)\s*(\d+)', s)
    if not m: return 'kulso_vagy_ismeretlen'
    k = A.nstreet(m.group(1))
    if k in gz: return gz[k]
    if len(k) >= 5:
        r = A.process.extractOne(k, keys, scorer=A.fuzz.ratio, score_cutoff=90)
        if r: return gz[r[0]]
    return 'ismeretlen'

ST = {}
gz29, gz36 = gazetteer(1929), gazetteer(1936)
H33 = A.load_haz(1933); H33 = H33[H33.tip.isin(MAGAN33)].copy()
H42 = A.load_haz(1942); H42 = H42[H42.tip.isin(MAGAN33)].copy()
H33['lk'] = [lak_ker(s, gz29, list(gz29)) for s in H33.tulajdonos_lakcim]
H42['lk'] = [lak_ker(s, gz36, list(gz36)) for s in H42.tulajdonos_lakcim]
E = pd.read_csv(BASE + '12_ingatlan_cimtar/173_haztulajdonosok_1938.csv', sep=';', dtype=str)
E = E[E.tulajdonos_tipus == 'magan'].copy(); E['lk'] = E.lak_kerulet.fillna('ismeretlen')

def summary(df, hk, ev, ber=None):
    lk = df.lk
    kat = np.where(lk == 'helyben', 'helyben', np.where(lk == df[hk], 'kerületen belül', np.where(lk.isin(A.ROM), 'más kerület', 'nem helyezhető el')))
    df = df.assign(kat=kat)
    s = dict(n=len(df), kategoria=pd.Series(kat).value_counts().to_dict())
    loc = df[df.kat.isin(['helyben', 'kerületen belül', 'más kerület'])]
    s['mashol_lakik_kozul_masik_kerulet'] = round(float((loc.kat == 'más kerület').sum() / max((loc.kat != 'helyben').sum(), 1)), 3)
    s['lokalizalt_kozul_masik_kerulet'] = round(float((loc.kat == 'más kerület').mean()), 3)
    X = df[df.kat == 'más kerület']
    ex = X.groupby('lk').size(); im = X.groupby(hk).size()
    net = (ex.reindex(A.ROM).fillna(0) - im.reindex(A.ROM).fillna(0)).astype(int)
    s['netto_export_db'] = {k: int(v) for k, v in net.items() if ex.get(k, 0) or im.get(k, 0)}
    if ber is not None:
        exb = X.groupby('lk')[ber].sum(); imb = X.groupby(hk)[ber].sum()
        nb = (exb.reindex(A.ROM).fillna(0) - imb.reindex(A.ROM).fillna(0))
        s['netto_export_berjovedelem_pengo'] = {k: int(v) for k, v in nb.items() if exb.get(k, 0) or imb.get(k, 0)}
    s['aramlas'] = X.groupby(['lk', hk]).size().sort_values(ascending=False).head(25).reset_index().rename(columns={0: 'n'}).to_dict('records')
    belso = ['IV', 'V', 'VI', 'VII', 'VIII', 'IX']
    s['belso_kulso'] = dict(belsobol_kulsobe=int((X.lk.isin(belso) & ~X[hk].isin(belso)).sum()), kulsobol_belsobe=int((~X.lk.isin(belso) & X[hk].isin(belso)).sum()))
    return s
ST['1933'] = summary(H33.rename(columns={'kerulet': 'hk'}), 'hk', 1933, 'ber')
ST['1942'] = summary(H42.rename(columns={'kerulet': 'hk'}), 'hk', 1942, 'ber')
ST['1938'] = summary(E.rename(columns={'kerulet': 'hk'}), 'hk', 1938)
# összevethető részhalmaz: 1938 és 1942, csak az I–X. kerületi ingatlanok (az 1942-es kötet terjedelme)
E10 = E[E.kerulet.isin(A.ROM[:10])]
ST['1938_I_X'] = summary(E10.rename(columns={'kerulet': 'hk'}), 'hk', 1938)
ST['gazetteer'] = dict(utca_1929=len(gz29), utca_1936=len(gz36))
json.dump(ST, open(OUT + 'N004c_stat.json', 'w'), ensure_ascii=False, indent=1, default=int)
for k in ['1933', '1938', '1938_I_X', '1942']:
    s = ST[k]; print(k, s['n'], s['kategoria'], s['mashol_lakik_kozul_masik_kerulet'], s['lokalizalt_kozul_masik_kerulet'], s['belso_kulso'])
    print('   netto db', s['netto_export_db']); print('   netto ber', s.get('netto_export_berjovedelem_pengo'))
    print('   ', s['aramlas'][:8])
