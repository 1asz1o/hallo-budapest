# N029c – kimenetek: (1) az átnézett 386 tétel végső állapota, (2) az N022 újralokalizálási tábla frissítve,
# (3) a teljes telefonkönyv végső helye tételenként (N016 → N022 → N029), (4) a még feloldandó utcanevek listája, (5) összesítés
import pandas as pd, json
A = pd.read_pickle('/home/claude/N016/out_a.pkl'); P = pd.read_pickle('/home/claude/N022/P_telefonkonyv_N022.pkl')
T = pd.read_pickle('T_kartyak.pkl')
LOK = ['hazszam', 'hazszam_kozeli', 'utca_kozep', 'utca_idogep', 'utca', 'hely_kozelito']
# (1)
T.drop(columns=['aix']).to_csv('N029_elteres_dontesek.csv', index=False, encoding='utf-8-sig')
# (2)
R = pd.read_csv('/home/claude/N022/N022_telefonkonyv_ujralokalizalas.csv', dtype=object)
R.index = P.index
for c in ['utca_egyseges', 'utca_nev', 'utca_jelleg']: R.loc[T.aix.values, c] = T[c].values
R['mai_utca_N029'] = R.mai_utca_N022; R['lat_N029'] = R.lat_N022; R['lon_N029'] = R.lon_N022; R['pontossag_N029'] = R.pontossag_N022; R['atnezes'] = ''
R.loc[T.aix.values, 'mai_utca_N029'] = T.mai_utca_N029.values; R.loc[T.aix.values, 'lat_N029'] = T.lat_N029.values
R.loc[T.aix.values, 'lon_N029'] = T.lon_N029.values; R.loc[T.aix.values, 'pontossag_N029'] = T.pontossag_N029.values
R.loc[T.aix.values, 'atnezes'] = (T.kartya + ' ' + T.dontes).values
R.to_csv('N029_telefonkonyv_ujralokalizalas.csv', index=False, encoding='utf-8-sig')
# (3) teljes telefonkönyv
V = pd.DataFrame({'id': A.id.astype(str), 'ev': A.ev, 'kerulet': A.ker, 'mai_utca': A.mai, 'lat': A.lat_uj, 'lon': A.lon_uj, 'pontossag': A.pont_vegso, 'forras': 'N016'})
lett = P.pont_N022.isin(['hazszam', 'hazszam_kozeli', 'utca_kozep'])
ix = P.index[lett]
V.loc[ix, 'mai_utca'] = P.mai_uj[lett].values; V.loc[ix, 'lat'] = P.lat_N022[lett].values; V.loc[ix, 'lon'] = P.lon_N022[lett].values
V.loc[ix, 'pontossag'] = P.pont_N022[lett].values; V.loc[ix, 'forras'] = 'N022'
V.loc[T.aix.values, 'mai_utca'] = T.mai_utca_N029.values; V.loc[T.aix.values, 'lat'] = T.lat_N029.values; V.loc[T.aix.values, 'lon'] = T.lon_N029.values
V.loc[T.aix.values, 'pontossag'] = T.pontossag_N029.values; V.loc[T.aix.values, 'forras'] = 'N029 (' + T.dontes.values + ')'
V.to_pickle('V_telefonkonyv_vegleges_hely.pkl')
V.to_csv('N029_telefonkonyv_vegleges_hely.csv.gz', index=False, compression='gzip')
# (4) feloldandók
F = T[T.pontossag_N029.isin(['nincs', 'nincs_osm']) | T.pontossag_N029.isna() | T.dontes.isin(['OLV', '?', 'NINCS'])][['kartya', 'id', 'ev', 'kerulet', 'korszak', 'utca_nyers', 'hazszam', 'dontes', 'utca_egyseges',
                                                                    'mai_utca_N016', 'mai_utca_N022', 'hely_forrasa', 'megjegyzes']]
F.to_csv('N029_feloldando_utcak.csv', index=False, encoding='utf-8-sig')
# (5)
ok0 = ~A.pont_vegso.isin(['nincs', 'nincs_osm']) & A.pont_vegso.notna()
ok2 = ~V.pontossag.isin(['nincs', 'nincs_osm']) & V.pontossag.notna()
st = dict(kartya=len(T), dontes=T.dontes.value_counts().to_dict(),
          mas_feloldva=int(((T.dontes == 'MAS') & T.mai_utca_N029.notna()).sum()), mas_feloldatlan=int(((T.dontes == 'MAS') & T.mai_utca_N029.isna()).sum()),
          kartya_lokalizalt=int((~T.pontossag_N029.isin(['nincs', 'nincs_osm']) & T.pontossag_N029.notna()).sum()),
          kartya_hely_valtozott_N022_hez_kepest=int(((T.mai_utca_N029.fillna('-') != T.mai_utca_N022.fillna('-'))).sum()),
          kartya_hely_valtozott_N016_hoz_kepest=int(((T.mai_utca_N029.fillna('-') != T.mai_utca_N016.fillna('-'))).sum()),
          telefonszam_javitas=int((T.tel_javitott != '').sum()),
          telefonkonyv_tetel=len(V), lokalizalt_N016=int(ok0.sum()), lokalizalt_N029=int(ok2.sum()),
          arany_N016=round(ok0.mean(), 4), arany_N029=round(ok2.mean(), 4), forras=V.forras.str[:4].value_counts().to_dict(), feloldando=len(F))
print(json.dumps(st, ensure_ascii=False, indent=1)); json.dump(st, open('N029_stat.json', 'w'), ensure_ascii=False, indent=1)
