# N020b – minden átnézendő sorhoz kikeresi a forrásbeli előfordulásokat (kötet, oldal, hasáb, y), amelyekből kivágat készülhet
import pandas as pd, json, re, os
U = '/mnt/user-data/uploads/AI_BP_TELEFON/'
R = json.load(open('app/sorok.json'))
L = pd.read_pickle('/home/claude/N017/leltar.pkl'); O = pd.read_pickle('/home/claude/N016/out_a.pkl')
alap = pd.read_pickle('/home/claude/N019/alap.pkl'); H = alap['H']
CSV = {1906: '04_adat_ocr/1906/066_tetelek_1906.csv', 1917: '04_adat_ocr/1917/074_tetelek_1917.csv'}
T06 = {ev: pd.read_csv(U + f, sep=';', dtype=str) for ev, f in CSV.items()}
HJ = {}
for ev, f, sep in [(1926, '177_haztulajdonosok_1926.csv', ';'), (1931, '174_hazjegyzek_1931.csv', ';'), (1942, '172_ingatlanok_1942.csv', ',')]:
    d = pd.read_csv(U + '12_ingatlan_cimtar/' + f, sep=sep, dtype=str).drop_duplicates('haz_id').set_index('haz_id'); HJ[ev] = d
NC = {1926: 2, 1931: 5, 1942: 2}
h33 = pd.read_csv(U + '12_ingatlan_cimtar/048_haztulajdonosok_1933.csv', sep=';', dtype=str).drop_duplicates('haz_id').set_index('haz_id')
VOL = {1929: '1929-05_betu-es-szaknevsor', 1936: '1936-05_beturendes', 1947: '1947-01_beturendes', 1948: '1948-03_beturendes', 1949: '1949-12_beturendes',
       1950: '1950-12_beturendes', 1906: '1906-11_beturendes', 1917: '1917_betu-es-szaknevsor'}
out = {}
for r in R:
    occ = []
    s = L[(L.ker == r['k']) & (L.kor == r['kor']) & (L.alak == r['a'])]
    for i, row in s.iterrows():
        if row.forras == 'telefonkonyv':
            ev = int(row.ev); o = O.loc[i]
            if ev in (1906, 1917):
                t = T06[ev].iloc[int(o.id)] if str(o.id).isdigit() and int(o.id) < len(T06[ev]) else None
                if t is not None: occ.append(dict(ev=ev, vol=VOL[ev], page=int(t.oldal), col=int(t.hasab) if ev == 1917 and str(t.get('hasab', '')).isdigit() else 1, y=float(t.y), unit='szoveg', minta=str(t.nev)[:40], cim=str(t.cim)))
            elif ev in VOL:
                m = re.match(r'(\d{4})-(\d{4})-(\d+)-(\d+)', str(o.id))
                if m and int(m.group(1)) == ev: occ.append(dict(ev=ev, vol=VOL[ev], page=int(m.group(2)), col=int(m.group(3)), y=float(m.group(4)), unit='px300', id=str(o.id)))
    hs = H[(H.ker == r['k']) & (H.kor == r['kor']) & (H.alak == r['a'])]
    for _, hrow in hs.iterrows():
        if hrow.ev == 1933 and hrow.haz_id in h33.index:
            occ.append(dict(ev=1933, vol='1933_ingatlan-cimtar', page=int(h33.at[hrow.haz_id, 'oldal']), col=None, y=None, unit='kereses', minta=r['a']))
        elif hrow.ev in (1926, 1931, 1942) and hrow.haz_id in HJ[hrow.ev].index:
            d = HJ[hrow.ev].loc[hrow.haz_id]
            col = int(d['hasab']) if 'hasab' in d and str(d['hasab']).isdigit() else None
            occ.append(dict(ev=int(hrow.ev), vol='HJ%d' % hrow.ev, page=int(d['oldal']), col=col, ncol=NC[hrow.ev], y=None, unit='kereses', minta=str(d['utca'])))
    # forrásonként egy-egy, legfeljebb 2
    seen, keep = set(), []
    for o in occ:
        if o.get('vol') and o['ev'] not in seen: keep.append(o); seen.add(o['ev'])
        if len(keep) == 2: break
    out[r['id']] = dict(elerheto=keep, hianyzo=sorted({o['ev'] for o in occ if not o.get('vol')}))
json.dump(out, open('elofordulasok.json', 'w'), ensure_ascii=False)
van = sum(1 for v in out.values() if v['elerheto']); print('sor kivágattal:', van, '/', len(out))
need = sorted({(o['vol'], o['page']) for v in out.values() for o in v['elerheto']})
print('oldal:', len(need)); json.dump(need, open('szukseges_oldalak.json', 'w'))
from collections import Counter; print(Counter(e for v in out.values() if not v['elerheto'] for e in v['hianyzo']))
