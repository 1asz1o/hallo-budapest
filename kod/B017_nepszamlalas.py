# B017 – Népszámlálási keretadatok (Budapest 1920, 1930, 1941) és a büntetőügyi adatok összevetése
import json, sys, pandas as pd, numpy as np
sys.path.insert(0, '/home/claude/b017'); from nsz1930_kerulet import R, OSSZ, COLS
OUT = '/home/claude/b017/out/'
SRC = {
 'T1930_2_1': 'KSH 1930. évi népszámlálás 2. rész (MSK ÚS 86, 1934), II. 1. tábla, 60. lap – Hungaricana NEDA_1930_02, képoldal 176',
 'T1930_6_46': 'KSH 1930. évi népszámlálás 6. (MSK, 1941), 46. tábla, 90–91. lap – NEDA_1930_06, képoldal 120–121',
 'T1930_6_47': 'KSH 1930. évi népszámlálás 6. (MSK, 1941), 47. tábla, 94–95. lap – NEDA_1930_06, képoldal 124–125',
 'T1930_6_57': 'KSH 1930. évi népszámlálás 6. (MSK, 1941), 57. tábla, 116. lap – NEDA_1930_06, képoldal 146',
 'T1930_6_59': 'KSH 1930. évi népszámlálás 6. (MSK, 1941), 59. tábla, 120. lap – NEDA_1930_06, képoldal 150',
 'T1941_4_1_9': 'KSH 1941. évi népszámlálás 4. (1979), 1.9. tábla – NEDA_1941_04, képoldal 49–50',
 'T1941_4_1_11': 'KSH 1941. évi népszámlálás 4. (1979), 1.11. tábla – NEDA_1941_04, képoldal 57',
 'T1941_4_2_6': 'KSH 1941. évi népszámlálás 4. (1979), 2.6. tábla (Budapest) – NEDA_1941_04, 401–404. lap',
 'T1941_5_2': 'KSH 1941. évi népszámlálás 5., 2. tábla – NEDA_1941_05, képoldal 179',
 'BSZK52': 'Budapest Székesfőváros Statisztikai Közleményei 52. (1921): a kerületek népessége 1910, 1920',
}
rows = []
def add(ev, tema, tetel, ertek, forras): rows.append(dict(ev=ev, tema=tema, tetel=tetel, ertek=ertek, forras=SRC[forras]))
# 1. Népesség főcsoport szerint (keresők + eltartottak)
nep = {1920: dict(ossz=929690, osterm=11792, banyasz=1677, ipar=367121, keresk_hitel=168074, kozlek=73426, kozszolg=120829, vedero=24995, napszamos=9317, nyugdijas=45673, hazicseled=54485, egyeb=52301),
       1930: dict(ossz=1006184, osterm=10824, banyasz=1198, ipar=410378, keresk_hitel=166931, kozlek=61775, kozszolg=123875, vedero=12136, napszamos=16803, nyugdijas=75093, hazicseled=65062, egyeb=62109)}
for ev, d in nep.items():
    assert d['ossz'] == sum(v for k, v in d.items() if k != 'ossz'), ev
    for k, v in d.items(): add(ev, 'népesség főcsoport szerint', k, v, 'T1930_6_47')
# 2. Keresők főcsoport szerint
ker = {1930: dict(osterm=5334, banyasz=523, ipar=234720, keresk_hitel=90973, kozlek=27073, kozszolg=65765, vedero=7406, napszamos=10411, nyugdijas=40915, hazicseled=63294, egyeb=26747),
       1941: dict(osterm=7010, banyasz=848, ipar=294076, keresk_hitel=90415+12294, kozlek=34052, kozszolg=81848, vedero=26347, napszamos=13861, nyugdijas=44069+6122, hazicseled=60518, egyeb=33389)}
kossz = {1930: 573161, 1941: 704849}
for ev, d in ker.items():
    assert sum(d.values()) == kossz[ev], ev
    for k, v in d.items(): add(ev, 'keresők főcsoport szerint', k, v, 'T1930_2_1' if ev == 1930 else 'T1941_4_1_9')
# 3. Keresők foglalkozási viszony szerint
fv = {1920: dict(osszes=489546, onallo=109407, tisztviselo=100946, segedszem=279193, ebbol_ipari_segedmunkas=126542, ebbol_tanonc=17442),
      1930: dict(osszes=573161, onallo=120572, tisztviselo=111155, segedszem=341434, ebbol_ipari_segedmunkas=176288, ebbol_tanonc=17953),
      1941: dict(osszes=704849, onallo=94162, segito_csaladtag=2444, tisztviselo=161117, segedszem=447126)}
for ev, d in fv.items():
    assert d['osszes'] == d['onallo'] + d['tisztviselo'] + d['segedszem'] + d.get('segito_csaladtag', 0)
    for k, v in d.items(): add(ev, 'keresők foglalkozási viszony szerint', k, v, 'T1941_4_1_11' if ev == 1941 else 'T1930_6_46')
# ágazat × viszony
add(1930, 'ipar keresői viszony szerint', 'onallo', 22121 + 12268, 'T1930_6_59')
add(1930, 'ipar keresői viszony szerint', 'tisztviselo', 19161 + 7453, 'T1930_6_59')
add(1930, 'ipar keresői viszony szerint', 'segedszem', 127175 + 46372, 'T1930_6_59')
add(1930, 'bányászat+iparforgalom keresői viszony szerint', 'onallo', 60513, 'T1930_6_57')
add(1930, 'bányászat+iparforgalom keresői viszony szerint', 'tisztviselo', 69792, 'T1930_6_57')
add(1930, 'bányászat+iparforgalom keresői viszony szerint', 'segedszem', 222984, 'T1930_6_57')
t41 = {'osterm': (7010, 3028, 301, 424, 3257), 'banyasz': (848, 5, 0, 616, 227), 'ipar': (294076, 36400, 599, 32715, 224362),
       'keresk': (90415, 28454, 1484, 25449, 35028), 'penz': (12294, 270, 0, 10027, 1997), 'kozlek': (34052, 1551, 59, 9454, 22988),
       'kozszolg': (81848, 10420, 0, 48499, 22929), 'vedero': (26347, 0, 0, 3618, 22729), 'napszamos': (13861, 0, 0, 0, 13861),
       'hazicseled': (60518, 0, 0, 0, 60518), 'nyugdijas': (44069, 0, 0, 29942, 14127), 'tokepenzes': (6122, 6122, 0, 0, 0), 'egyeb': (33389, 7912, 1, 373, 25103)}
for k, (o, a, s, t, g) in t41.items():
    assert o == a + s + t + g, k
    for nm, v in zip(['osszes', 'onallo', 'segito', 'tisztviselo', 'segedszem'], (o, a, s, t, g)):
        add(1941, f'keresők ágazat×viszony: {k}', nm, v, 'T1941_4_2_6')
assert sum(v[0] for v in t41.values()) == 704849
# kerületi népesség
k1910 = dict(zip(['I','II','III','IV','V','VI','VII','VIII','IX','X'], [71501,41429,49412,25268,63700,156284,181863,151845,88035,51034]))
k1920 = dict(zip(['I','II','III','IV','V','VI','VII','VIII','IX','X'], [96606,48878,51317,28419,72275,160882,176407,145296,91398,58769]))
for kk, v in k1910.items(): add(1910, 'kerületi népesség (10 kerület)', kk, v, 'BSZK52')
for kk, v in k1920.items(): add(1920, 'kerületi népesség (10 kerület)', kk, v, 'BSZK52')
k1930 = {kk: v[0] for kk, v in R.items()}
assert sum(k1930.values()) == OSSZ['osszesen'][0]
for kk, v in R.items():
    for c, x in zip(COLS, v): add(1930, f'14 kerület: {c}', kk, x, 'T1930_2_1')
add(1941, 'lakások', 'Budapest székesfőváros', 293021, 'T1941_5_2'); add(1941, 'jelenlévő népesség', 'Budapest székesfőváros', 1164963, 'T1941_5_2')
add(1941, 'lakások', 'Nagy-Budapest', 451599, 'T1941_5_2'); add(1941, 'jelenlévő népesség', 'Nagy-Budapest', 1706687, 'T1941_5_2')
cen = pd.DataFrame(rows); cen.to_csv(OUT + 'B017_nepszamlalas_budapest.csv', index=False, encoding='utf-8-sig')

# --- A. Társadalmi helyzet (3 osztály) – keresők, nyugdíjasok/tőkepénzesek nélkül
pos = {
 1920: dict(onallo=109407, tisztviselo=100946, munkas=279193, megj='önállók között a nyugdíjas/tőkepénzes keresők is (le nem vonható)'),
 1930: dict(onallo=120572 - 40915, tisztviselo=111155, munkas=341434, megj='nyugdíjas/tőkepénzes keresők (40 915) levonva az önállókból'),
 1941: dict(onallo=94162 - 6122, tisztviselo=161117 - 29942, munkas=447126 - 14127 + 2444, megj='tőkepénzes, nyugdíjas levonva; segítő családtag a munkás oldalon'),
}
for d in pos.values():
    s = d['onallo'] + d['tisztviselo'] + d['munkas']
    for k in ('onallo', 'tisztviselo', 'munkas'): d[k + '_pct'] = round(100 * d[k] / s, 1)
# vádlott-kategóriák → társadalmi helyzet
CL = {'kereskedő, kisárus, önálló iparos': 'onallo', 'gazdasági vezető, igazgató': 'onallo',
      'hivatalnok, tisztviselő': 'tisztviselo', 'tanító, tanár': 'tisztviselo', 'jogász, orvos, mérnök, pap': 'tisztviselo', 'újságíró, író, művész': 'tisztviselo',
      'ipari munkás, iparos segéd': 'munkas', 'napszámos, segédmunkás, fuvaros': 'munkas', 'kereskedelmi és vendéglátó alkalmazott': 'munkas',
      'házmester, portás, cseléd, háztartás': 'munkas', 'vasutas, postás, közalkalmazott': 'munkas', 'katona, rendőr': 'munkas'}
b15 = json.load(open('/home/claude/b015/out/B015_eredmenyek.json'))
PER = ['1919–1920', '1921–1932', '1933–1944', '1945–1949 népbíróság', '1945–1949 államrend (1946:VII.)', '1950–1956']
CENFOR = {'1919–1920': 1920, '1921–1932': 1930, '1933–1944': 1930, '1945–1949 népbíróság': 1941, '1945–1949 államrend (1946:VII.)': 1941, '1950–1956': 1941}
osz = []
for p in PER:
    for typ, key in (('politikai', 'megoszlas'), ('nem politikai', 'nem_politikai')):
        m = b15['sorok'][p][key]
        agg = {'onallo': 0, 'tisztviselo': 0, 'munkas': 0}
        for g, v in m.items():
            if g in CL: agg[CL[g]] += v
        s = sum(agg.values())
        osz.append(dict(korszak=p, csoport=typ, besorolt_arany=round(s, 1), **{k + '_pct': round(100 * v / s, 1) for k, v in agg.items()},
                        nepszamlalas=CENFOR[p], **{'nsz_' + k: pos[CENFOR[p]][k + '_pct'] for k in ('onallo', 'tisztviselo', 'munkas')}))
osz = pd.DataFrame(osz); osz.to_csv(OUT + 'B017_tarsadalmi_helyzet_osszevetes.csv', index=False, encoding='utf-8-sig')

# --- B. Kiválasztott csoportok: vádlotti arány / keresői arány (reprezentációs index)
cen_share = {1930: {'ipari munkás, iparos segéd': 100 * (127175 + 46372) / 573161, 'napszámos, segédmunkás, fuvaros': 100 * 10411 / 573161,
                    'házmester, portás, cseléd, háztartás': 100 * 63294 / 573161, 'katona, rendőr': 100 * 7406 / 573161,
                    'mezőgazdaság': 100 * 5334 / 573161, 'kereskedő, kisárus, önálló iparos': 100 * 60513 / 573161, 'nyugdíjas': 100 * 40915 / 573161},
             1941: {'ipari munkás, iparos segéd': 100 * 224362 / 704849, 'napszámos, segédmunkás, fuvaros': 100 * 13861 / 704849,
                    'házmester, portás, cseléd, háztartás': 100 * 60518 / 704849, 'katona, rendőr': 100 * 26347 / 704849,
                    'mezőgazdaság': 100 * 7010 / 704849, 'kereskedő, kisárus, önálló iparos': 100 * (36400 + 28454 + 1551 + 5) / 704849, 'nyugdíjas': 100 * 44069 / 704849}}
ri = []
for p in PER[1:]:
    ce = 1930 if CENFOR[p] == 1920 else CENFOR[p]
    for g, c in cen_share[ce].items():
        v = b15['sorok'][p]['megoszlas'][g]; w = b15['sorok'][p]['nem_politikai'][g]
        ri.append(dict(korszak=p, csoport=g, politikai_pct=v, nem_politikai_pct=w, nsz_ev=ce, kereso_pct=round(c, 1),
                       index_politikai=round(v / c, 2), index_nem_politikai=round(w / c, 2)))
ri = pd.DataFrame(ri); ri.to_csv(OUT + 'B017_reprezentacios_index.csv', index=False, encoding='utf-8-sig')

# --- C. Kerületi arányok 1930–1944 és 1945–1949 (14 kerület, 1930-as népesség)
d = pd.read_csv('/home/claude/bunugy/out/B003_ugy_szemely_geo.csv', usecols=['szerep', 'ev', 'kerulet', 'bp', 'kategoria'], low_memory=False)
d = d[d.szerep.str.startswith('vádlott', na=False) & (d.bp == 1) & d.kerulet.notna()]
ROM = {i: r for i, r in enumerate(['I','II','III','IV','V','VI','VII','VIII','IX','X','XI','XII','XIII','XIV'], 1)}
d['ker'] = d.kerulet.astype(int).map(ROM)
ker_out = {}
for lab, a, b in (('1930–1944', 1930, 1944), ('1945–1949', 1945, 1949)):
    x = d[(d.ev >= a) & (d.ev <= b)]
    for typ, sel in (('összes', x), ('politikai', x[x.kategoria.isin(['politikai', 'politikai_1919', 'nepbirosag_igazolas'])])):
        c = sel.ker.value_counts()
        tab = {k: [int(c.get(k, 0)), p, round(1000 * c.get(k, 0) / p, 2)] for k, p in k1930.items()}
        ker_out[f'{lab} {typ}'] = tab
# korreláció kerületi társadalmi összetétellel (1930): ipari keresők aránya, közszolgálat/szabad fogl. aránya, házicselédek aránya
soc = {k: dict(ipar=100 * v[COLS.index('ipar_ker')] / v[1], kozszolg=100 * v[COLS.index('kozszolg_ker')] / v[1],
               cseled=100 * v[COLS.index('hazicseled_ker')] / v[1], keresk=100 * v[COLS.index('keresk_ker')] / v[1]) for k, v in R.items()}
kor = {}
for key, tab in ker_out.items():
    r = pd.Series({k: v[2] for k, v in tab.items()})
    kor[key] = {s: round(float(np.corrcoef(r.values, [soc[k][s] for k in r.index])[0, 1]), 2) for s in ('ipar', 'kozszolg', 'cseled', 'keresk')}
    kor[key]['n'] = int(sum(v[0] for v in tab.values()))
json.dump(dict(forrasok=SRC, tarsadalmi_helyzet_nsz=pos, kerulet=ker_out, kerulet_tarsadalom_1930={k: {a: round(b, 1) for a, b in v.items()} for k, v in soc.items()},
               korrelacio=kor), open(OUT + 'B017_eredmenyek.json', 'w'), ensure_ascii=False, indent=1)
print(pd.DataFrame(pos).T)
print(osz.to_string())
print(ri.to_string())
for k, t in ker_out.items(): print(k, kor[k], sorted(((v[2], kk) for kk, v in t.items()), reverse=True))
