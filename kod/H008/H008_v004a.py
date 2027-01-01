# H008 – a V004 A) részének (hármas minta 1926→1931→1933) és a kerületi összevetésnek az újraszámolása.
# Az A) rész a V004 szkript 1–83. sora szó szerint (exec); a telefonoldali kerületi oszlopok a meglévő V004_keruletek.csv-ből,
# mert azok a telefonkötetek OCR-jéből jönnek és nem változtak. A korrelációk a V004 kódjával.
import sys, json, pandas as pd
from scipy.stats import spearmanr
P, KCSV, OUT = sys.argv[1:4]
src = open(P + '03_kod/V004_kontroll_es_terbeli.py', encoding='utf-8').read()
src = src[:src.index('# ---------- B) telefon')]
g = {'__name__': '__h008__'}; sys.argv = ['V004', P, OUT]
exec(compile(src, 'V004_kontroll_es_terbeli.py', 'exec'), g)
S, szak, KER = g['S'], g['szak'], g['KER']
BER = json.load(open(P + '12_ingatlan_cimtar/177b_stat.json'))['ber_keruletenkent_1933_per_1917']
K = pd.read_csv(KCSV)
K['tul_evi_valt_1926_31'] = [szak['1926–1931']['valtas_keruletenkent_evi'][k] for k in K.kerulet]
K['tul_evi_valt_1931_33'] = [szak['1931–1933']['valtas_keruletenkent_evi'][k] for k in K.kerulet]
K['tul_gyorsulas_pp'] = (K.tul_evi_valt_1931_33 - K.tul_evi_valt_1926_31).round(2)
K['ber_1933_per_1917'] = [BER.get(k) for k in K.kerulet]
kor = {}
for a, b in [('tel_valsagtobblet_pp', 'ures_uzlet_szorzo_29_33'), ('tel_evi_lemorz_1929_36', 'ures_uzlet_szorzo_29_33'),
             ('tel_evi_lemorz_1929_36', 'tul_evi_valt_1931_33'), ('tel_valsagtobblet_pp', 'tul_gyorsulas_pp'),
             ('tul_gyorsulas_pp', 'ures_uzlet_szorzo_29_33'), ('tel_evi_lemorz_1929_36', 'ber_1933_per_1917'),
             ('tul_evi_valt_1931_33', 'ber_1933_per_1917')]:
    kk = K[K.kerulet != 'X'] if 'ures' in b else K
    r, p = spearmanr(kk[a], kk[b]); kor[f'{a} ~ {b}'] = dict(rho=round(r, 2), p=round(p, 3), n=len(kk))
S['kerulet_korrelaciok_spearman'] = kor
K.to_csv(OUT + 'V004_keruletek.csv', index=False)
json.dump(S, open(OUT + 'V004a_stat.json', 'w'), ensure_ascii=False, indent=1, default=str)
