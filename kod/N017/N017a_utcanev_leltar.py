# N017a – az összes utcanév-alak leltára és törzslistája
# Leltár: minden (forrás, év, kerület, nyers utcanév) alak a 10 telefonkönyv-kötetből és a 4 házjegyzékből, tételszámmal.
# Törzs: azok a korabeli utcanevek (kerület + korszak + normalizált kulcs + típus), amelyeket legalább két független jel igazol:
#   (a) legalább két házjegyzék utcafejlécében szerepel, (b) legalább két telefonkönyv-kötetben, összesen ≥ 5 tétellel,
#   (c) a mai OSM-utcanévvel azonos kulcs, (d) Budapest Időgép-találat.
import pandas as pd, numpy as np, re, json, collections, unicodedata
import sys; sys.path.insert(0, '/home/claude/N017'); from kulcs import bont, fold
A = pd.read_pickle('/home/claude/N016/out_a.pkl')
I = '/mnt/user-data/uploads/AI_BP_TELEFON/12_ingatlan_cimtar/'
def kor(ev): return '1930_elott' if ev < 1930 else ('1930_1949' if ev < 1950 else '1950')
def tisztit(s):                       # nyers alak tisztítása a leltárhoz (vezető szemét, kerületjel, záró írásjel)
    s = str(s or '').strip(); s = re.sub(r'^(szám\s+)+', '', s); s = re.sub(r'^[^A-Za-zÁÉÍÓÖŐÚÜŰáéíóöőúüű]+', '', s)
    s = re.sub(r'^([IVXLÍ]{1,5}\.?\s+)(?=[A-ZÁÉÍÓÖŐÚÜŰ])', '', s)
    s = re.sub(r'^(?:[A-ZÁÉÍÓÖŐÚÜŰa-z]{1,2}\.?\s+)+(?=[A-ZÁÉÍÓÖŐÚÜŰ][a-záéíóöőúüű])', '', s)   # vezető 1–2 betűs szemét (W Szalay, Fu Rottenbiller, A VIII …)
    s = re.sub(r'^([IVXLÍ]{1,5}\.?\s+)(?=[A-ZÁÉÍÓÖŐÚÜŰ])', '', s)
    s = re.sub(r'\s+[IVX]{1,4}\.?$', '', s)                                                      # záró kerületjel (Széna-tér I)
    return s.strip(' .,;:-')
L = []
t = A.assign(forras='telefonkonyv', alak=A.utca_nyers.map(tisztit), kor=A.ev.map(kor))[['forras', 'ev', 'kor', 'ker', 'alak', 'h']]
L.append(t)
for ev, f, sep in [(1926, '177_haztulajdonosok_1926.csv', ';'), (1931, '174_hazjegyzek_1931.csv', ';'), (1933, '048_haztulajdonosok_1933.csv', ';'), (1942, '172_ingatlanok_1942.csv', ',')]:
    d = pd.read_csv(I + f, sep=sep, dtype=str)
    d = d.drop_duplicates('haz_id')
    L.append(pd.DataFrame(dict(forras='hazjegyzek', ev=ev, kor=kor(ev), ker=d.kerulet.fillna('').str.strip().str.upper(), alak=d.utca.map(tisztit),
                               h=pd.to_numeric(d.hazszam.astype(str).str.extract(r'^\s*(\d+)')[0], errors='coerce'))))
L = pd.concat(L, ignore_index=True)
L = L[L.alak.str.len() >= 2]
BT = {a: bont(a) for a in L.alak.unique()}
L['k'] = L.alak.map(lambda a: BT[a][0]); L['t'] = L.alak.map(lambda a: BT[a][1]); L['kt'] = L.k + '#' + L.t
L = L[(L.k.str.len() >= 2) & (L.k != 'nan')]
L.to_pickle('leltar.pkl')
# alak-leltár
AL = L.groupby(['ker', 'kor', 'alak']).agg(tetel=('ev', 'size'), evek=('ev', lambda s: ','.join(map(str, sorted(set(s))))),
                                           forrasok=('forras', lambda s: '+'.join(sorted(set(s)))), kt=('kt', 'first')).reset_index()
print('tétel', len(L), 'különböző alak (kerület, korszak, alak)', len(AL), 'különböző nyers alak', L.alak.nunique())
# törzs-jelölt kulcsok
g = L.groupby(['ker', 'kor', 'kt'])
T = pd.DataFrame({'tetel': g.size(), 'tk_kotetek': g.apply(lambda s: s[s.forras == 'telefonkonyv'].ev.nunique()),
                  'tk_tetel': g.apply(lambda s: (s.forras == 'telefonkonyv').sum()), 'hj_jegyzekek': g.apply(lambda s: s[s.forras == 'hazjegyzek'].ev.nunique()),
                  'alak': g.alak.agg(lambda s: s.value_counts().index[0]), 'alakok': g.alak.nunique(),
                  'hazszamok': g.h.agg(lambda s: set(s.dropna().astype(int)))}).reset_index()
P = pd.read_csv('/mnt/user-data/uploads/AI_BP_TELEFON/05_geokodolas/osm/budapest_cimpontok.tsv', sep='\t', dtype=str, usecols=['addr:street']).dropna()
OSMK = set('#'.join(bont(u)) for u in P['addr:street'].unique())
IDG = json.load(open('/home/claude/N015/idogep_valaszok.json'))
IDK = set('#'.join(bont(h[1])) for v in IDG.values() for h in v)
# városszintű jelek a kulcsra (kerülettől és korszaktól függetlenül: a nevet magát igazolják)
gk = L.groupby('kt')
V = pd.DataFrame({'v_hj': gk.apply(lambda s: s[s.forras == 'hazjegyzek'].ev.nunique()), 'v_tk': gk.apply(lambda s: s[s.forras == 'telefonkonyv'].ev.nunique()),
                  'v_tkn': gk.apply(lambda s: (s.forras == 'telefonkonyv').sum())})
T = T.merge(V, left_on='kt', right_index=True, how='left')
T['jel_hazjegyzek'] = T.v_hj >= 2
T['jel_telefonkonyv'] = (T.v_tk >= 2) & (T.v_tkn >= 5)
T['jel_osm'] = T.kt.isin(OSMK); T['jel_idogep'] = T.kt.isin(IDK)
T['jelek'] = T[['jel_hazjegyzek', 'jel_telefonkonyv', 'jel_osm', 'jel_idogep']].sum(axis=1)
# a helyi előfordulás is kell: az adott kerületben/korszakban legalább 2 tétel, vagy egy házjegyzék-fejléc
# vagy a telefonkönyvekben gyakori (két kötetben ≥ 20 tétel; az egykötetes 1950-es korszakban ≥ 15; egy városszintű jel mellett ≥ 10)
T['torzs'] = (((T.jelek >= 2) & ((T.tetel >= 2) | (T.hj_jegyzekek >= 1))) | ((T.tk_kotetek >= 2) & (T.tk_tetel >= 20)) |
              ((T.kor == '1950') & (T.tk_tetel >= 15)) | ((T.jelek >= 1) & (T.tk_tetel >= 10)))
print(T.torzs.value_counts().to_dict(), 'törzs-tétel', int(T[T.torzs].tetel.sum()), 'nem törzs tétel', int(T[~T.torzs].tetel.sum()))
T.drop(columns=['hazszamok']).to_csv('N017_torzs_jeloltek.csv', sep=';', index=False)
T.to_pickle('torzs.pkl'); AL.to_pickle('alakok.pkl')
print(T[T.torzs].groupby('kor').size().to_dict())
