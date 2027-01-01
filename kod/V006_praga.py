# V006 – Budapest–Prága válság-összevetés. Prága: Statistická zpráva hl. m. Prahy 1926–1929 (1933) és 1930–1933 (1937), MLP/ČDK oldalképekről kiolvasva.
# Budapest: Szigeti (V003). Index: 1929 = 100; ahol Prágára csak 1930–33 van: 1930 = 100.
import csv, json, sys
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
OUT = sys.argv[1] if len(sys.argv) > 1 else 'out/'
Y = list(range(1926, 1935))
PR = {  # (forrás, sorozat)
 'P_uj_hazak': ('SZ 1930–33, 28. t., 2. o.', {1926:1535,1927:2072,1928:2253,1929:2406,1930:1005,1931:980,1932:1573,1933:933}),
 'P_uj_lakasok': ('SZ 1930–33, 28. t., 4. o.', {1926:5116,1927:8517,1928:14135,1929:11639,1930:7496,1931:10550,1932:14319,1933:7328}),
 'P_csaladi_hazak': ('SZ 1930–33, 28. t., 11. o.', {1926:451,1927:799,1928:1145,1929:1398,1930:367,1931:255,1932:530,1933:392}),
 'P_beepitett_telek_eladas': ('SZ 1926–29, 228. t.; 1930–33, 251. t.', {1926:940,1927:971,1928:1002,1929:1073,1930:930,1931:871,1932:738,1933:603}),
 'P_osszes_telek_eladas': ('ua., beépített + beépítetlen', {1926:2390,1927:2980,1928:2799,1929:2986,1930:2329,1931:1542,1932:1404,1933:1200}),
 'P_helyi_telefon_ezer': ('SZ 1926–29, 245. t.; 1930–33, 277. t.', {1926:72343.6,1927:61243.6,1928:67245.0,1929:70941.0,1930:74478.7,1931:80701.4,1932:83321.6,1933:87724.2}),
 'P_helykozi_telefon_ezer': ('ua.', {1926:1011.0,1927:1100.5,1928:1309.2,1929:1534.0,1930:1731.2,1931:1902.2,1932:1899.5,1933:1884.7}),
 'P_belfoldi_level_ezer': ('ua., feladott és érkezett', {1926:118574.7,1927:122259.2,1928:128426.7,1929:146799.2,1930:146148.7,1931:128527.6,1932:132336.6,1933:117642.1}),
 'P_munkanelkuli_igazolvany': ('SZ 1926–29, 283. t.; 1930–33, 318. t. (genti rendszer)', {1926:6924,1927:5720,1928:3862,1929:5846,1930:10302,1931:17879,1932:27949,1933:28461,1934:23110}),
 'P_uj_iparengedely': ('SZ 1926–29, 232. t.; 1930–33, 260. t.', {1929:5404,1930:5955,1931:5999,1932:6605,1933:5902}),
 'P_megszunt_iparengedely': ('ua.', {1929:909,1930:818,1931:1035,1932:1189,1933:1461}),
 'P_cegbejegyzes': ('SZ 1930–33, 261. t.', {1930:204,1931:270,1932:240,1933:234}),
 'P_cegtorles': ('ua.', {1930:118,1931:160,1932:115,1933:112}),
 'P_rt_bejegyzes': ('ua., akciové společnosti', {1930:24,1931:19,1932:22,1933:26}),
 'P_csod': ('SZ 1930–33, 262. t.', {1930:79,1931:93,1932:98,1933:134}),
 'P_kenyszeregyezseg': ('ua.', {1930:334,1931:349,1932:294,1933:276}),
}
BP = {
 'B_uj_lakohazak': ('Szigeti 16. t.', {1928:1039,1929:969,1930:817,1931:952,1932:1169,1933:1103}),
 'B_uj_szobak': ('Szigeti 17. t.', {1928:17269,1929:16358,1930:9032,1931:9273,1932:11423,1933:9785}),
 'B_ingatlan_adasvetel': ('Szigeti 97. o.', {1928:2826,1929:2843,1930:2397,1931:2854,1932:3608}),
 'B_helyi_telefon_ezer': ('Szigeti 35. t.', {1928:82458,1929:94215,1930:104256,1931:104345,1932:107564,1933:103674}),
 'B_tavolsagi_telefon_ezer': ('Szigeti 35. t., kezdeményezett', {1928:1293,1929:1465,1930:1431,1931:1285,1932:1183,1933:1145}),
 'B_level_feladott_ezer': ('Szigeti 35. t., közönséges', {1928:188552,1929:204416,1930:168787,1931:146751,1932:138048,1933:134226}),
 'B_cegbejegyzes': ('Szigeti 29. t.', {1928:670,1929:638,1930:493,1931:441,1932:496,1933:628}),
 'B_cegtorles': ('Szigeti 29. t.', {1928:1088,1929:1203,1930:849,1931:938,1932:555,1933:609}),
 'B_rt_bejegyzes': ('Szigeti 29. t.', {1928:96,1929:131,1930:76,1931:80,1932:56,1933:30}),
 'B_fizeteskeptelenseg': ('Szigeti 27. t.', {1928:481,1929:592,1930:690,1931:868,1932:418,1933:189,1934:183}),
}
def idx(d, b): return {y: round(100 * v / d[b], 1) for y, v in d.items()}
rows = []
for k, (src, d) in {**PR, **BP}.items():
    b = 1929 if 1929 in d else 1930
    ix = idx(d, b)
    rows.append([k[0].replace('P', 'Prága').replace('B', 'Budapest'), k[2:], src, b] + [ix.get(y, '') for y in Y] + [';'.join(f'{y}:{v}' for y, v in d.items())])
with open(OUT + 'V006_budapest_praga_indexek.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f); w.writerow(['varos', 'mutato', 'forras', 'bazisev'] + Y + ['nyers']); w.writerows(rows)
for r in rows: print(r[:4], r[4:-1])
# ábra
D = {k: idx(v[1], 1929 if 1929 in v[1] else 1930) for k, v in {**PR, **BP}.items()}
P = [('A) Új lakóépületek (1929 = 100)', [('B_uj_lakohazak', 'Budapest: új lakóházak', '#1b6ca8', '-'), ('P_uj_hazak', 'Prága: új házak', '#b23a48', '-'), ('P_uj_lakasok', 'Prága: új lakások', '#b23a48', '--')]),
     ('B) Ingatlan-adásvétel (1929 = 100)', [('B_ingatlan_adasvetel', 'Budapest: adásvételek', '#1b6ca8', '-'), ('P_beepitett_telek_eladas', 'Prága: beépített telek', '#b23a48', '-'), ('P_osszes_telek_eladas', 'Prága: összes telek', '#b23a48', '--')]),
     ('C) Telefonbeszélgetések (1929 = 100)', [('B_helyi_telefon_ezer', 'Budapest: helyi', '#1b6ca8', '-'), ('B_tavolsagi_telefon_ezer', 'Budapest: távolsági', '#1b6ca8', '--'), ('P_helyi_telefon_ezer', 'Prága: helyi', '#b23a48', '-'), ('P_helykozi_telefon_ezer', 'Prága: helyközi', '#b23a48', '--')]),
     ('D) Fizetésképtelenség (1930 = 100)', [('B_fizeteskeptelenseg', 'Budapest: új fizetésképtelenség', '#1b6ca8', '-'), ('P_kenyszeregyezseg', 'Prága: kényszeregyezség', '#b23a48', '-'), ('P_csod', 'Prága: csőd', '#b23a48', '--')]),
     ('E) Cégbejegyzés és -törlés (1930 = 100)', [('B_cegbejegyzes', 'Budapest: bejegyzés', '#1b6ca8', '-'), ('B_cegtorles', 'Budapest: törlés', '#1b6ca8', '--'), ('P_cegbejegyzes', 'Prága: bejegyzés', '#b23a48', '-'), ('P_cegtorles', 'Prága: törlés', '#b23a48', '--')]),
     ('F) Prága: munkanélküliség és iparengedélyek (1929 = 100)', [('P_munkanelkuli_igazolvany', 'segély-igazolványok', '#6a4c93', '-'), ('P_megszunt_iparengedely', 'megszűnt iparengedély', '#7a7a7a', '-'), ('P_uj_iparengedely', 'új iparengedély', '#7a7a7a', '--')])]
fig, ax = plt.subplots(2, 3, figsize=(15, 8.5))
for a, (t, L) in zip(ax.flat, P):
    for k, lab, c, ls in L:
        d = D[k]
        if t.startswith(('D', 'E')): d = {y: round(100 * v / {**PR, **BP}[k][1][1930], 1) for y, v in {**PR, **BP}[k][1].items()}
        ys = [y for y in Y if y in d]; a.plot(ys, [d[y] for y in ys], ls, color=c, marker='o', ms=3.5, lw=2, label=lab)
    a.axhline(100, color='#999', lw=.8); a.axvspan(1931, 1933, color='#eee', zorder=0); a.set_xlim(1925.6, 1934.4)
    a.set_title(t, loc='left', fontsize=10.5); a.legend(fontsize=7.5, frameon=False); a.grid(alpha=.3)
fig.text(.01, .01, 'Kék: Budapest (Szigeti Gyula, kb. 1935). Piros: Prága (Šiška [szerk.], Statistická zpráva hl. m. Prahy 1926–29, 1930–33; MLP / Česká digitální knihovna). CC BY 4.0, Ferenczi László', fontsize=8)
plt.tight_layout(rect=[0, .03, 1, 1]); plt.savefig(OUT + 'V006_abra1_budapest_praga.png', dpi=140)
