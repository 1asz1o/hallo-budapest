# N019h – az ellenőrizendő csoportok végső gépi döntése (minden csoportra):
#  automatikus: (a) telefonkönyvi kapcsolás – minden rekord feloldva, egyhangú célutcával (T=N, T≥3 kötet, N≥2 kötet);
#               (b) házjegyzék – sorrend-módszer vagy tulajdonos+házszám kapcsolás betűhasonlósággal;
#               (c) hasonlóság + házszám: valószínű OCR-hiba / több jelölt azonos kerületi jelölttel, a házszámok ≥50%-a megvan a jelölt utcán;
#  javaslat: van gépi jelölt, de nem éri el az automatikus szintet (kézzel egy kattintással jóváhagyható).
import pandas as pd, numpy as np, json
exec(open('N019a_kapcsolasi_javitas.py').read().split('EREDM = []')[0])
k = ['ker', 'kor', 'kt']
ELLG = G[G.osztaly.isin(ELL)].copy()
ELLG = ELLG[~ELLG.apply(lambda r: (r.ker, r.kor, r.alak) in igok, axis=1)]              # az Időgéppel már igazoltak nélkül
# (a) telefonkönyv
X = pd.read_pickle('X_dontes.pkl'); U = X[X['all'] == 'ell']
TK = U.groupby(k).agg(n_tk=('ev', 'size'), fel=('szabaly', lambda s: (s != '').sum()), celok=('javaslat', lambda s: set(s.dropna())),
                      szab=('szabaly', lambda s: ' + '.join(sorted(set(s) - {''})))).reset_index()
TK['tk_cel'] = TK.celok.map(lambda s: next(iter(s)) if len(s) == 1 else None)
TK['tk_teljes'] = (TK.fel == TK.n_tk) & TK.tk_cel.notna()
# (b) házjegyzék
HD = pd.read_pickle('H_dontes.pkl').rename(columns={'cel': 'h_cel', 'modszer': 'h_modszer'})
HD['h_auto'] = HD.h_modszer.str.contains('sorrend|hasonlóság')
hn = H[H['all'] == 'ell'].groupby(k).size().rename('n_h').reset_index()
F = ELLG.merge(TK[k + ['n_tk', 'tk_cel', 'tk_teljes', 'szab']], on=k, how='left').merge(HD[k + ['h_cel', 'h_modszer', 'h_auto']], on=k, how='left').merge(hn, on=k, how='left')
F['n_tk'] = F.n_tk.fillna(0); F['n_h'] = F.n_h.fillna(0)
# (c) hasonlóság + házszám
F['hh'] = F.osztaly.isin(['ocr_valoszinu', 'tobb_jelolt']) & (F.jelolt_helye == 'azonos_kerulet') & (F.hazszam_atfedes >= .5)
def vegso(r):
    jel = {}
    if isinstance(r.tk_cel, str): jel['kapcsolás (telefonkönyv)'] = r.tk_cel
    if isinstance(r.h_cel, str): jel['kapcsolás (házjegyzék)'] = r.h_cel
    if r.hh: jel['hasonlóság + házszám'] = r.torzs_kulcs
    if len(set(jel.values())) > 1: return None, 'ütköző jelöltek', ' / '.join(f'{a}: {b}' for a, b in jel.items())
    if not jel:
        return (r.torzs_kulcs if isinstance(r.torzs_kulcs, str) else None), ('javaslat (csak hasonlóság)' if isinstance(r.torzs_kulcs, str) else 'nincs jelölt'), ''
    c = next(iter(jel.values())); m = ' + '.join(jel)
    tk_ok = r.n_tk == 0 or bool(r.tk_teljes) or r.hh
    h_ok = r.n_h == 0 or (r.h_auto is True) or r.hh
    return c, ('automatikus' if (tk_ok and h_ok) else 'javaslat'), m
v = F.apply(vegso, axis=1, result_type='expand'); F[['cel', 'dontes', 'modszer']] = v
F['cel_nev'] = [NEVE.get((a, b, c), c) if isinstance(c, str) else None for a, b, c in zip(F.ker, F.kor, F.cel)]
S = F.groupby('dontes').agg(csoport=('kt', 'size'), tetel=('tetel', 'sum')); print(S)
print(F[F.dontes == 'automatikus'].groupby('modszer').agg(csoport=('kt', 'size'), tetel=('tetel', 'sum')))
F.to_pickle('N019_csoport_dontes.pkl'); S.to_csv('N019_dontes_osszesito.csv')
