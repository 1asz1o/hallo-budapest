# B018 – A régi (1930–1949-es) 14 kerület népessége 1941-ben és 1949-ben, becslés kerületrészekből
# Forrás: KSH 1960. évi népszámlálás 3.e. Budapest személyi és családi adatai (1961), 4.6 tábla
#   „A népesség számának alakulása kerületrészenként" (454–456. lap; Hungaricana NEDA_1960_03e, képoldal 456 és 458), 1960-as kerülethatárok, *részben számított adatok*.
import json, sys, numpy as np, pandas as pd
sys.path.insert(0, '/home/claude/b017'); from nsz1930_kerulet import R
YRS = [1910, 1920, 1930, 1941, 1949, 1960]
U = {1: [13697,15843,15391,17156,13884,17846], 2: [5925,5793,4479,4462,2309,4658], 3: [21287,21682,21760,19818,16285,21582],
     4: [32025,35913,38111,43862,44218,43584], 5: [7375,10522,13271,20414,25735,39333],
     7: [39181,40536,47476,51638,44897,48772], 8: [544,618,1406,1981,2147,3098], 9: [1100,1300,1600,1990,5866,9717],
     12: [25268,28306,25172,27578,24604,32283], 13: [28628,32335,31163,33072,28178,33584],
     14: [78019,73025,68631,73552,64216,70733], 15: [23500,22500,21500,22500,18143,19715],
     'VII': [152454,140246,135565,145604,115495,120052],
     16: [27224,26678,25153,26401,24260,27960], 17: [124721,118830,116076,124445,101772,99015], 18: [12310,13257,13256,14212,13641,15808],
     19: [22119,23598,23294,24802,23428,25818], 20: [49556,46622,47886,49445,44015,46421], 21: [16360,20908,27681,35570,26132,22478],
     22: [24890,27807,33240,38111,34589,39696], 23: [9009,10541,16260,27936,24743,20338], 24: [1500,1800,2100,2800,2989,3138], 25: [300,700,900,1050,1086,5625],
     26: [14400,21489,27200,38072,44324,55972], 27: [50,150,320,400,416,2701], 28: [4690,9234,13853,18351,19993,24498], 30: [1820,2972,5133,10983,11951,10717],
     32: [14228,20336,26356,32752,30870,37541], 33: [6030,10198,11241,17865,23552,28767], 34: [371,477,1056,1349,1521,2064],
     35: [20714,27699,31897,43710,43102,48606], 36: [65968,73992,90064,101007,87449,83675], 37: [0,0,0,0,0,9856],
     38: [16954,18815,20683,23956,25518,26337], 39: [19266,26572,46626,67598,66187,74324], 40: [0,0,0,0,420,14905]}
U = {k: np.array(v, float) for k, v in U.items()}
# nyomtatott részösszegek ellenőrzése (1960-as kerületek)
CHK = {'I': ([1,2,3], [40909,43318,41630,41436,32478,44086]), 'VI': ([14,15], [101519,95525,90131,96052,82359,90448]),
       'VIII': ([16,17,18], [164255,158765,154485,165058,139673,142783]), 'IX': ([19,20,21], [88035,91128,98861,109817,93575,94717]),
       'X': ([22,23,24,25], [35699,40848,52500,69897,63407,68797]), 'XII': ([32,33,34], [20629,31011,38653,51966,55943,68372]),
       'XIII': ([35,36,37], [86682,101691,121961,144717,130551,142137]), 'XIV': ([38,39,40], [36220,45387,67309,91554,92125,115566])}
for k, (us, tot) in CHK.items():
    assert np.array_equal(sum(U[u] for u in us), np.array(tot, float)), k
# kiosztás: régi kerület ← kerületrészek (súlyokkal); a megosztott kerületrészek súlyait az 1930-as régi kerületi népesség kalibrálja
old30 = {k: v[0] for k, v in R.items()}
i30 = YRS.index(1930)
a = 1 - (old30['III'] - sum(U[u][i30] for u in (7, 8, 9))) / U[4][i30]          # Újlak megosztása II/III között
b = (old30['II'] - U[1][i30] - a * U[4][i30]) / U[5][i30]                       # Rózsadomb–Pasarét megosztása II/XII között
s36_VI = (old30['VI'] - U[14][i30] - U[15][i30]) / U[36][i30]                   # Külső-Lipótváros (Váci út mente) részben VI.
s36_V = (old30['V'] - U[13][i30] - U[35][i30]) / U[36][i30]
MAP = {'I': {2: 1, 3: 1}, 'II': {1: 1, 4: a, 5: b}, 'III': {7: 1, 8: 1, 9: 1, 4: 1 - a}, 'IV': {12: 1},
       'V': {13: 1, 35: 1, 36: s36_V}, 'VI': {14: 1, 15: 1, 36: s36_VI}, 'VII': {'VII': 1}, 'VIII': {16: 1, 17: 1},
       'IX': {19: 1, 20: 1, 21: 1}, 'X': {18: 1, 22: 1, 23: 1, 24: 1, 25: 1}, 'XI': {26: 1, 27: 1, 28: 1, 30: 1},
       'XII': {32: 1, 33: 1, 34: 1, 5: 1 - b}, 'XIII': {36: 1 - s36_V - s36_VI}, 'XIV': {38: 1, 39: 1, 40: 1}}
rows = []
for k, m in MAP.items():
    agg = sum(w * U[u] for u, w in m.items())
    f = old30[k] / agg[i30]
    est = agg * f
    rows.append(dict(kerulet=k, nep1930_eredeti=old30[k], kerreszek_1930=round(agg[i30]), illesztesi_szorzo=round(f, 3),
                     becsles_1941=int(round(est[YRS.index(1941)])), becsles_1949=int(round(est[YRS.index(1949)])),
                     valtozas_1930_41_pct=round(100 * (est[3] / est[2] - 1), 1), valtozas_1941_49_pct=round(100 * (est[4] / est[3] - 1), 1)))
df = pd.DataFrame(rows)
tot41, tot49 = df.becsles_1941.sum(), df.becsles_1949.sum()
print(df.to_string()); print('súlyok', round(a, 3), round(b, 3), round(s36_V, 3), round(s36_VI, 3))
print('összesen 1941 becslés', tot41, 'hivatalos régi terület 1 164 963 ->', round(100 * (tot41 / 1164963 - 1), 2), '%')
print('összesen 1949 becslés', tot49, 'hivatalos régi terület 1 057 912 ->', round(100 * (tot49 / 1057912 - 1), 2), '%')
# végső: a hivatalos régi területi összegre arányosítva
df['nep1941'] = (df.becsles_1941 * 1164963 / tot41).round().astype(int)
df['nep1949'] = (df.becsles_1949 * 1057912 / tot49).round().astype(int)
df.to_csv('/home/claude/b018/out/B018_kerulet_nepesseg_1930_1941_1949.csv', index=False, encoding='utf-8-sig')
json.dump(dict(sulyok=dict(ujlak_II=a, rozsadomb_II=b, kulsolipotvaros_V=s36_V, kulsolipotvaros_VI=s36_VI),
               nep1941=dict(zip(df.kerulet, df.nep1941.astype(int).tolist())), nep1949=dict(zip(df.kerulet, df.nep1949.astype(int).tolist())),
               eltérés_1941_pct=round(100 * (tot41 / 1164963 - 1), 2), eltérés_1949_pct=round(100 * (tot49 / 1057912 - 1), 2)),
          open('/home/claude/b018/out/B018_nep.json', 'w'), ensure_ascii=False, indent=1)
