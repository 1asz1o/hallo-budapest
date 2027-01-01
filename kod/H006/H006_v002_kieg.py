# H006 – a V002 jelentés szövegében szereplő, a stat.json-ban nem tárolt mutatók (földszintes arány, legnagyobb eladók,
# típusonkénti cég- és házszám, Óbudai Fehérítő) a V002 szkript futtatása után, ugyanazokból az adatkeretekből
import runpy, sys, re
P, OUT = sys.argv[1], sys.argv[2]
sys.argv = ['V002', P, OUT]
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    g = runpy.run_path('/mnt/user-data/uploads/AI_BP_TELEFON/03_kod/V002_cegek_kivonulasa.py')
ki, be, marad, gki, gbe = g['ki'], g['be'], g['marad'], g['gki'], g['gbe']
fs = lambda d: round(100 * (d.emelet == 0).mean(), 1)
print('földszintes %: ki', fs(ki), 'marad', fs(marad), 'be', fs(be))
print('ki top:', gki[['nev', 'hazak', 'tipus']].head(10).values.tolist())
for t in ('pénzintézet', 'ipari vállalat, gyár', 'építő-, telek- és ingatlanvállalat'):
    x = gki[gki.tipus == t]; print('ki', t, 'cég', len(x), 'ház', x.hazak.sum())
fe = gbe[gbe.nev.str.contains('fehérítő', case=False, na=False)]
print('be Fehérítő:', fe[['nev', 'hazak']].values.tolist())
nf = gbe[~gbe.nev.str.contains('fehérítő', case=False, na=False)]; print('be Fehérítő nélkül: cég', len(nf), 'ház', nf.hazak.sum())
print('be top:', gbe[['nev', 'hazak', 'tipus']].head(8).values.tolist())
fh = gki[gki.nev.str.contains('földhitel', case=False, na=False)]; print('Földhitelbank:', fh[['nev', 'hazak']].values.tolist())
