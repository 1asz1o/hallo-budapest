# N015f – összesítés: kötetenkénti lokalizáltság (honlap mostani állapota → N014 → N015), kimeneti táblák, ábra
import pandas as pd, numpy as np, json, collections
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
A = pd.read_pickle('out_d.pkl')
S14 = json.load(open('/home/claude/N014/N014_stat.json'))
base = {r['ev']: r for r in S14['kotetenkent']}
mod = A['mod'].astype(str)
lok = ~A.pont_vegso.isin(['nincs', 'nincs_osm'])
n14 = mod.str.startswith('n014') & lok
n15 = mod.str.startswith('n015') & lok
R = []
for y, g in A.groupby('ev'):
    b = base[y]; ix = g.index
    R.append(dict(ev=y, budapest=len(g), honlap_most=b['honlapi_allapot'], N014=b['uj'], N015=int(lok[ix].sum()),
                  hazszam_N014=b['hazszam_uj'], hazszam_N015=int((g.pont_vegso == 'hazszam').sum()), utcaszint_N015=int(g.pont_vegso.isin(['utca_idogep', 'utca_kozep', 'hely_kozelito', 'utca']).sum())))
R = pd.DataFrame(R)
for c in ['honlap_most', 'N014', 'N015', 'hazszam_N014', 'hazszam_N015']: R[c + '_%'] = (100 * R[c] / R.budapest).round(1)
R['uj_tetel_osszesen'] = R.N015 - R.honlap_most
print(R[['ev', 'budapest', 'honlap_most_%', 'N014_%', 'N015_%', 'hazszam_N014_%', 'hazszam_N015_%', 'uj_tetel_osszesen']].to_string(index=False))
T = dict(budapest=int(R.budapest.sum()), honlap_most=int(R.honlap_most.sum()), N014=int(R.N014.sum()), N015=int(R.N015.sum()),
         honlap_most_pct=round(100 * R.honlap_most.sum() / R.budapest.sum(), 1), N015_pct=round(100 * R.N015.sum() / R.budapest.sum(), 1),
         hazszam_N014_pct=round(100 * R.hazszam_N014.sum() / R.budapest.sum(), 1), hazszam_N015_pct=round(100 * R.hazszam_N015.sum() / R.budapest.sum(), 1))
T['modszer_N015'] = A.loc[mod.str.startswith('n015')].groupby('mod').size().to_dict()
T['pontossag_N015'] = A.loc[mod.str.startswith('n015')].pont_vegso.value_counts().to_dict()
rest = A[~lok]
T['maradek'] = int(len(rest)); T['maradek_utcanev_nelkul'] = int((rest.k.str.len() < 3).sum())
print(json.dumps(T, ensure_ascii=False, indent=1))
# kimenetek
U = A[(mod.str.startswith('n014') | mod.str.startswith('n015') | (mod == 'k109')) & lok][['ev', 'id', 'ker', 'cim', 'nev', 'tel', 'mai', 'lat_uj', 'lon_uj', 'pont_vegso', 'mod']]
U.rename(columns={'mai': 'mai_utca', 'lat_uj': 'lat', 'lon_uj': 'lon', 'pont_vegso': 'geo_pontossag', 'mod': 'feloldas'}).to_csv('N015_uj_lokalizaciok_BELSO.csv', sep=';', index=False)
K = A[mod.str.startswith('n015')].groupby(['g2', 'mod']).agg(korabeli_alak=('utca_nyers', lambda s: s.value_counts().index[0]), evek=('ev', lambda s: ','.join(map(str, sorted(set(s))))),
                                                          tetel=('ev', 'size'), mai_utca=('mai', lambda s: s.dropna().value_counts().index[0] if s.notna().any() else ''),
                                                          pontossag=('pont_vegso', lambda s: s.value_counts().index[0])).reset_index().sort_values('tetel', ascending=False)
K['ellenorizve'] = ''; K.to_csv('N015_feloldasok_csoportonkent.csv', sep=';', index=False)
RL = rest[rest.k.str.len() >= 3].groupby('g2').agg(tetel=('ev', 'size'), evek=('ev', lambda s: ','.join(map(str, sorted(set(s))))), alak=('utca_nyers', lambda s: s.value_counts().index[0]),
                                                  hazszamok=('h', lambda s: ','.join(str(int(x)) for x in sorted(set(s.dropna()))[:10]))).sort_values('tetel', ascending=False).reset_index()
RL.to_csv('N015_maradek_utcak.csv', sep=';', index=False); T['maradek_csoport'] = len(RL); T['maradek_top100'] = int(RL.tetel.head(100).sum())
T['kotetenkent'] = R.to_dict('records'); json.dump(T, open('N015_stat.json', 'w'), ensure_ascii=False, indent=1, default=int)
# ábra
x = np.arange(len(R)); w = .27
fig, ax = plt.subplots(1, 2, figsize=(13, 4.8))
a = ax[0]
for i, (k, l, c) in enumerate([('honlap_most_%', 'a honlap mostani állapota', '#BBBBBB'), ('N014_%', 'első kör: előfizetői folytonosság', '#9ECAE1'), ('N015_%', 'második kör: OCR, Időgép, források', '#3182BD')]):
    a.bar(x + (i - 1) * w, R[k], w, label=l, color=c)
a.set_xticks(x); a.set_xticklabels(R.ev); a.set_ylim(80, 100); a.set_ylabel('térképre helyezett budapesti tétel (%)'); a.legend(fontsize=8, loc='lower left')
a.set_title('Lokalizált tételek aránya kötetenként', fontsize=10)
a = ax[1]
a.plot(R.ev, R['hazszam_N014_%'], 'o-', color='#9ECAE1', label='első kör után'); a.plot(R.ev, R['hazszam_N015_%'], 'o-', color='#3182BD', label='második kör után')
a.set_ylabel('pontos házszámra helyezett tétel (%)'); a.legend(fontsize=8); a.set_title('Házszámpontos tételek aránya', fontsize=10); a.set_xticks(R.ev); a.tick_params(axis='x', labelsize=8)
fig.suptitle('Utcaátnevezések és címhibák feldolgozása: lokalizáltság kötetenként', fontsize=12)
fig.text(.99, .005, '© Ferenczi László, CC BY 4.0 · PRIMUS/24/SSH/012', ha='right', fontsize=7, color='#666')
fig.tight_layout(rect=[0, .02, 1, .94]); fig.savefig('N015_abra1_lokalizacio.png', dpi=150)
