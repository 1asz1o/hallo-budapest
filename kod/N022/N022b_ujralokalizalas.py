# N022b – a javított utcájú telefonkönyvi tételek újbóli helymeghatározása.
# Mai utcanév: a javított (kerület, korszak, utcakulcs) csoport már feloldott tételeinek egyértelmű (≥90%-os többségi) mai neve;
# koordináta: ugyanaz a pont() eljárás, mint N016-ban (házszámpont → legközelebbi azonos paritású házszám → utcaközép).
import pandas as pd, numpy as np, json, collections, os
os.chdir('/home/claude/N016')
src = open('/home/claude/N015/N015b_ocr_es_kerulet.py').read().split('# ---------- visszatartásos próba')[0]
exec(src.replace("A = pd.read_pickle('/home/claude/N014/out_feloldott.pkl')", "A = pd.read_pickle('/home/claude/N015/out_d.pkl')"))
exec(open('/home/claude/N016/N016a_javitasok.py').read().split('def kulcs(s)')[0].split("I = '/mnt")[1].join(["I = '/mnt", ""]) if False else '')
def pont(mai, h):
    if h == h and (mai, int(h)) in PT: return PT[(mai, int(h))] + ('hazszam',)
    if HN.get(mai):
        c = [x for x in HN[mai] if h == h and x % 2 == int(h) % 2] or list(HN[mai]); b = min(c, key=lambda x: abs(x - (int(h) if h == h else 0)))
        return PT[(mai, b)] + ('hazszam_kozeli',)
    if mai in CEN.index: return (CEN.at[mai, 'lat'], CEN.at[mai, 'lon'], 'utca_kozep')
    return (None, None, 'nincs_osm')
os.chdir('/home/claude/N022')
A = pd.read_pickle('/home/claude/N016/out_a.pkl')
J = pd.read_pickle('J_javitott_rekordok.pkl'); P = J[J.forras == 'telefonkonyv'].copy()
ok = A.mai.notna() & ~A.pont_vegso.isin(['nincs', 'nincs_osm'])
# feloldott tételek: (ker, kor, kt) → mai nevek megoszlása; kerület nélkül (kor, kt) → csak ha egyértelmű
G = A[ok].groupby(['ker', 'kor', 'kt']).mai.agg(lambda s: collections.Counter(s).most_common(2))
G2 = A[ok].groupby(['kor', 'kt']).mai.agg(lambda s: collections.Counter(s).most_common(2))
def mai_nev(ker, kor, kt):
    for key, src in (((ker, kor, kt), G), ((kor, kt), G2)):
        if key in src.index:
            mc = src[key]; n = sum(c for _, c in mc) if len(mc) > 1 else mc[0][1]
            tot = mc[0][1] + (mc[1][1] if len(mc) > 1 else 0)
            if mc[0][1] / tot >= 0.9: return mc[0][0], 'ker' if len(key) == 3 else 'kor'
    return None, None
res = [mai_nev(k, ko, kt) if kt else (None, None) for k, ko, kt in zip(P.ker, P.kor, P.cel_kt)]
P['mai_uj'] = [r[0] for r in res]; P['mai_szint'] = [r[1] for r in res]
pts = [pont(m, h) if isinstance(m, str) else (None, None, 'nincs') for m, h in zip(P.mai_uj, P.h)]
P['lat_N022'] = [p[0] for p in pts]; P['lon_N022'] = [p[1] for p in pts]; P['pont_N022'] = [p[2] for p in pts]
P['mai_regi'] = A.loc[P.index, 'mai'].values; P['pont_regi'] = A.loc[P.index, 'pont_vegso'].values
P['lat_regi'] = A.loc[P.index, 'lat_uj'].values; P['lon_regi'] = A.loc[P.index, 'lon_uj'].values
volt = ~P.pont_regi.isin(['nincs', 'nincs_osm']); lett = P.pont_N022.isin(['hazszam', 'hazszam_kozeli', 'utca_kozep'])
st = dict(telefonkonyvi_javitott=len(P), korabban_lokalizalt=int(volt.sum()), most_lokalizalt=int(lett.sum()),
          uj_lokalizacio=int((~volt & lett).sum()), elveszett=int((volt & ~lett).sum()),
          regi_es_uj_mai_egyezik=int((volt & lett & (P.mai_regi == P.mai_uj)).sum()), regi_es_uj_mai_elter=int((volt & lett & (P.mai_regi != P.mai_uj)).sum()))
st['egyezes_arany_mindketto_lokalizalt'] = round(st['regi_es_uj_mai_egyezik'] / max(1, st['regi_es_uj_mai_egyezik'] + st['regi_es_uj_mai_elter']), 3)
for mod in ['N019', 'N020']:
    q = P['mod'].str[:4] == mod; v, l = volt & q, lett & q
    st[mod] = dict(n=int(q.sum()), uj=int((~v & l & q).sum()), egyezik=int((v & l & (P.mai_regi == P.mai_uj)).sum()), elter=int((v & l & (P.mai_regi != P.mai_uj)).sum()))
print(json.dumps(st, ensure_ascii=False, indent=1)); json.dump(st, open('N022_stat_b.json', 'w'), ensure_ascii=False, indent=1)
P.to_pickle('P_telefonkonyv_N022.pkl')
d = P[volt & lett & (P.mai_regi != P.mai_uj)]
d[['ev', 'ker', 'kor', 'alak', 'h', 'utca_egyseges', 'mod', 'mai_regi', 'mai_uj']].to_csv('N022_elteresek_ellenorzesre.csv', index=False, encoding='utf-8-sig')
print(d[['ev', 'ker', 'alak', 'utca_egyseges', 'mod', 'mai_regi', 'mai_uj']].sample(min(25, len(d)), random_state=1).to_string())
