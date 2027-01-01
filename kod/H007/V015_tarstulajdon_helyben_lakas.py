# V015 – Társtulajdon és helyben lakás 1926 / 1931 / 1933 / 1942 (válság-szál, 9. pont)
# Bemenet (12_ingatlan_cimtar): 177_haztulajdonosok_1926.csv, 174_hazjegyzek_1931.csv, 048_haztulajdonosok_1933.csv,
#   172_ingatlanok_1942.csv, 174c_palya_1931_1942.csv (1931↔1933 biztos kapcsolat)
# Mérés minden kötetre ugyanazzal a névszabállyal (a kötetenként eltérő típusbesorolás helyett):
#   egyéni / házaspár („és neje”, „és férje”) / társtulajdon („és tsa(i)”, „és (b.) társai”, „testvérek”, „örökösei”) / hagyaték
#   helyben lakik: lakcím = „ugyanott/uo.” vagy azonos utca (első 6 betű) + házszám
# Panel: az 1933-as házak, amelyek 1926-ban (biztos33), 1931-ben (174c biztos) és 1942-ben (172 haz1933) is kapcsolva vannak.
import pandas as pd, re, unicodedata, json, sys
P = (sys.argv[1] if len(sys.argv) > 1 else '/mnt/user-data/uploads/AI_BP_TELEFON/') + '12_ingatlan_cimtar/'
OUT = sys.argv[2] if len(sys.argv) > 2 else 'out/'
rd = lambda f, **k: pd.read_csv(P + f, sep=None, engine='python', dtype=str, **k)
V = {1926: rd('177_haztulajdonosok_1926.csv'), 1931: rd('174_hazjegyzek_1931.csv'),
     1933: rd('048_haztulajdonosok_1933.csv', encoding='utf-8-sig'), 1942: rd('172_ingatlanok_1942.csv')}
pal = rd('174c_palya_1931_1942.csv')
MAGAN = {'magan', 'maganszemely', 'hazaspar', 'tulajdonostarsak', 'hagyatek'}

def a(s):
    s = unicodedata.normalize('NFKD', str(s or '').lower()); return ''.join(c for c in s if not unicodedata.combining(c))
CEG = re.compile(r'\b(r\.?\s*-?\s*t\b|rt\b|bt\b|kft|gyar|ipar|szovetk|nyugdij|egyesulet|egylet|penztar|bank|takarek|intezet|tarsulat|tozsde|alap\b|alapitvany)')
def forma(n):
    s = a(n)
    if CEG.search(s): return 'cég (tévesen magán)'
    if re.search(r'hagyatek', s): return 'hagyaték'
    if re.search(r'\bes\s+(n\s*e\s*\W?\s*[ij1l]?\s*e\b|neje|nej[eu]|neie|nejc|ne\b|ferje|felesege|peje)', s): return 'házaspár'
    if re.search(r'\b(b\.\s*)?(tsa|tsai|tstai|isa|isai|tarsa|tarsai|tars)\b|testv|orokos|\bes\s+(fia|fiai|gyermek|leanya)', s): return 'társtulajdon'
    if re.search(r'\bes\s+[a-z]', s): return 'társtulajdon'      # „X Árpád és Béla”, „X-né és Y Margit”: több név
    return 'egyéni'
UO = re.compile(r'^\s*(ugyanott|u\.?\s*[io]\.?|ui\s*o|uo|u\.\s*o)\b')
from rapidfuzz import fuzz
def _uk(x): return re.sub(r'[^a-z]', '', re.sub(r'^\s*[ivx]+\.,?\s*', '', a(x)))[:8]
def _h(x): return (re.search(r'\d+', str(x or '')) or [None])[0]
def helyben(r, cimek=()):
    """cimek: további (utca, házszám) párok ugyanarra a házra (pl. a kapcsolt 1933-as cím)"""
    l = a(r.get('tulajdonos_lakcim'))
    if not l.strip() or l.strip() == 'nan': return None
    if UO.match(l): return True
    lu, lh = _uk(l), _h(l)
    for u, h in [(r.get('utca'), r.get('hazszam')), *cimek]:
        uu, hh = _uk(u), _h(h)
        if uu and hh and lh == hh and fuzz.ratio(lu, uu) >= 75: return True
    return False

R = {}
for ev, d in V.items():
    d = d[(d.tetel_tipus == 'ingatlan') & d.tulajdonos_tipus.isin(MAGAN) & d.tulajdonos_nev.notna()].copy()
    d['forma'] = d.tulajdonos_nev.map(forma); d = d[d.forma != 'cég (tévesen magán)']
    if 'tulajdonos_lakcim' in d: d['helyben'] = [helyben(r) for r in d.to_dict('records')]
    else: d['helyben'] = None
    V[ev] = d
    h = d.helyben.dropna()
    R[ev] = dict(magan_haz=len(d), **{f: round(float((d.forma == f).mean()), 3) for f in ('egyéni', 'házaspár', 'társtulajdon', 'hagyaték')},
                 lakcim_ismert=round(len(h) / len(d), 3) if len(d) else None, helyben=round(float(h.mean()), 3) if len(h) else None)
# panel
p31 = pal[pal.biztos == 'True'].drop_duplicates('haz1933').set_index('haz1933').haz1931
k26 = V[1926][V[1926].biztos33 == 'True'].dropna(subset=['haz1933']).drop_duplicates('haz1933').set_index('haz1933')
k31 = V[1931].drop_duplicates('haz_id').set_index('haz_id'); k33 = V[1933].drop_duplicates('haz_id').set_index('haz_id')
k42 = V[1942].dropna(subset=['haz1933'])
if 'kapcs_biztos' in k42: k42 = k42[k42.kapcs_biztos.astype(str) == 'True']   # H007: csak az 1:1 (biztos) 1942↔1933 kapcsolat
k42 = k42.drop_duplicates('haz1933').set_index('haz1933')
ids = [h for h in k33.index if h in k26.index and h in k42.index and h in p31.index and p31[h] in k31.index]
pan = {1926: k26.loc[ids].copy(), 1931: k31.loc[[p31[h] for h in ids]], 1933: k33.loc[ids], 1942: k42.loc[ids].copy()}
for ev in (1926, 1942):   # a kapcsolt 1933-as címet is elfogadjuk (1926: utcafejléc-hibák, 1942: átnevezések)
    pan[ev]['helyben'] = [helyben(r, [(c.utca, c.hazszam)]) for r, c in zip(pan[ev].reset_index().to_dict('records'), pan[1933].itertuples())]
R['panel_n'] = len(ids)
for ev, d in pan.items():
    h = d.helyben.dropna()
    R[f'panel_{ev}'] = dict({f: round(float((d.forma == f).mean()), 3) for f in ('egyéni', 'házaspár', 'társtulajdon', 'hagyaték')},
                            helyben=round(float(h.mean()), 3) if len(h) else None, lakcim_ismert=round(len(h) / len(d), 3))
# kerületenként (panel) – helyben lakás és társtulajdon
ker = pan[1933].kerulet.values
kt = []
for ev, d in pan.items():
    t = pd.DataFrame({'ker': ker, 'tars': (d.forma == 'társtulajdon').values, 'helyben': d.helyben.values})
    for k, g in t.groupby('ker'):
        kt.append(dict(ev=ev, kerulet=k, n=len(g), tarstulajdon=round(g.tars.mean(), 3),
                       helyben=round(g.helyben.dropna().astype(float).mean(), 3) if g.helyben.notna().any() else None))
pd.DataFrame(kt).to_csv(OUT + 'V015_keruletek_panel.csv', index=False)
# átmenetek a panelen: 1926→1933 helyben lakás azonos/eltérő tulajdonos mellett
T = pd.DataFrame({'h26': pan[1926].helyben.values, 'h33': pan[1933].helyben.values, 'h42': pan[1942].helyben.values,
                  'f26': pan[1926].forma.values, 'f33': pan[1933].forma.values, 'f42': pan[1942].forma.values})
x = T.dropna(subset=['h26', 'h33'])
R['atmenet_26_33_helyben'] = pd.crosstab(x.h26, x.h33).to_dict()
R['atmenet_26_33_forma'] = pd.crosstab(T.f26, T.f33).to_dict()
R['atmenet_33_42_forma'] = pd.crosstab(T.f33, T.f42).to_dict()
json.dump(R, open(OUT + 'V015_stat.json', 'w'), ensure_ascii=False, indent=1, default=str)
print(json.dumps(R, ensure_ascii=False, indent=1, default=str))
