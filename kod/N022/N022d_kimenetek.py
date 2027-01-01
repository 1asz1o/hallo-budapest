# N022d – kimenetek: (1) utcanév-szótár csoportszinten, (2) telefonkönyvi tételek új helye, (3) új ház-kapcsolatok
import pandas as pd, json
J = pd.read_pickle('J_javitott_rekordok.pkl'); P = pd.read_pickle('P_telefonkonyv_N022.pkl')
A = pd.read_pickle('/home/claude/N016/out_a.pkl')
# (1) szótár
Sz = J.groupby(['ker', 'kor', 'alak', 'mod', 'cel_kt', 'utca_egyseges', 'utca_nev', 'utca_jelleg'], dropna=False).agg(
    tetel=('forras', 'size'), telefonkonyv=('forras', lambda s: int((s == 'telefonkonyv').sum())), hazjegyzek=('forras', lambda s: int((s == 'hazjegyzek').sum()))).reset_index()
Sz = Sz.rename(columns={'alak': 'nyers_alak', 'mod': 'forras_dontes', 'cel_kt': 'utcakulcs'}).sort_values(['tetel'], ascending=False)
Sz.to_csv('N022_utcanev_szotar.csv', index=False, encoding='utf-8-sig')
# (2) telefonkönyv: végső hely – új, ha lett; különben a régi marad
lett = P.pont_N022.isin(['hazszam', 'hazszam_kozeli', 'utca_kozep'])
T = pd.DataFrame({'id': A.loc[P.index, 'id'].astype(str).values, 'ev': P.ev.values, 'kerulet': P.ker.values, 'utca_nyers': P.alak.values, 'hazszam': P.h.values,
                  'utca_egyseges': P.utca_egyseges.values, 'utca_nev': P.utca_nev.values, 'utca_jelleg': P.utca_jelleg.values, 'javitas_forrasa': P['mod'].values,
                  'mai_utca_regi': P.mai_regi.values, 'pontossag_regi': P.pont_regi.values,
                  'mai_utca_N022': P.mai_uj.where(lett, P.mai_regi).values,
                  'lat_N022': P.lat_N022.where(lett, P.lat_regi).values, 'lon_N022': P.lon_N022.where(lett, P.lon_regi).values,
                  'pontossag_N022': P.pont_N022.where(lett, P.pont_regi).values,
                  'valtozas': ['uj_hely' if (l and r in ('nincs', 'nincs_osm')) else ('mas_utca' if (l and a != b) else ('azonos' if l else 'regi_megtartva'))
                               for l, r, a, b in zip(lett, P.pont_regi, P.mai_regi, P.mai_uj)]})
T.to_csv('N022_telefonkonyv_ujralokalizalas.csv', index=False, encoding='utf-8-sig')
print(T.valtozas.value_counts().to_dict())
# (3) ház-kapcsolatok
Hk = pd.read_pickle('hazkapcsolas_N022.pkl')
Hk[Hk.kapcsolas_N022 != ''].drop(columns=['hrsz_egyezik']).to_csv('N022_uj_hazkapcsolatok.csv', index=False, encoding='utf-8-sig')
# összesítés: lokalizált arány a teljes telefonkönyvben előtte/utána
ok0 = ~A.pont_vegso.isin(['nincs', 'nincs_osm'])
ok1 = ok0.copy(); ok1.loc[P.index] = ~T.pontossag_N022.isin(['nincs', 'nincs_osm']).values
st = dict(szotar_csoport=len(Sz), szotar_tetel=int(Sz.tetel.sum()), telefonkonyv_tetel=len(A),
          lokalizalt_elotte=int(ok0.sum()), lokalizalt_utana=int(ok1.sum()), arany_elotte=round(ok0.mean(), 4), arany_utana=round(ok1.mean(), 4),
          valtozas=T.valtozas.value_counts().to_dict())
print(json.dumps(st, ensure_ascii=False, indent=1)); json.dump(st, open('N022_stat_d.json', 'w'), ensure_ascii=False, indent=1)
