# N023a – a „más utcára kerül” (N022) tételek átnéző kártyái: előfordulás (kötet, oldal, hasáb, y) és kártyaadat
import pandas as pd, json, re, glob
U = '/mnt/user-data/uploads/AI_BP_TELEFON/'
A = pd.read_pickle('/home/claude/N016/out_a.pkl')
P = pd.read_pickle('/home/claude/N022/P_telefonkonyv_N022.pkl')
lett = P.pont_N022.isin(['hazszam', 'hazszam_kozeli', 'utca_kozep']); volt = ~P.pont_regi.isin(['nincs', 'nincs_osm'])
D = P[volt & lett & (P.mai_regi != P.mai_uj)].copy()
CSV = {1906: '04_adat_ocr/1906/066_tetelek_1906.csv', 1917: '04_adat_ocr/1917/074_tetelek_1917.csv'}
T06 = {ev: pd.read_csv(U + f, sep=';', dtype=str) for ev, f in CSV.items()}
VOL = {1929: '1929-05_betu-es-szaknevsor', 1936: '1936-05_beturendes', 1947: '1947-01_beturendes', 1948: '1948-03_beturendes', 1949: '1949-12_beturendes',
       1950: '1950-12_beturendes', 1906: '1906-11_beturendes', 1917: '1917_betu-es-szaknevsor'}
# 1945/1946: melyik kötet? az azonosító + előfizetői szám egyezése alapján
K45 = {}
for f in glob.glob(U + '04_adat_ocr/194[56]/196_tetelek_*.csv'):
    vol = re.search(r'tetelek_(.+)\.csv', f).group(1).replace('1945-04', '1945-04_beturendes').replace('1945-07', '1945-07_beturendes')
    vol = vol if vol.endswith(('_beturendes', '_potfuzet')) else vol + '_beturendes'
    d = pd.read_csv(f, sep=';', dtype=str)
    for i, s, n in zip(d.id, d.szam.fillna(''), d.nev.fillna('')): K45.setdefault(i, []).append((vol, s, n))
rows, occ = [], {}
for n, (ix, r) in enumerate(D.iterrows(), 1):
    rid = 'e%04d' % n; o = A.loc[ix]; ev = int(r.ev); oc = None
    if ev in (1906, 1917) and str(o.id).isdigit():
        t = T06[ev].iloc[int(o.id)]
        oc = dict(ev=ev, vol=VOL[ev], page=int(t.oldal), col=1, y=float(t.y), unit='szoveg', minta=str(t.nev)[:40], cim=str(t.cim))
    else:
        m = re.match(r'(\d{4})-(\d{4})-(\d+)-(\d+)', str(o.id))
        if m:
            vol = VOL.get(ev)
            if ev in (1945, 1946):
                c = K45.get(str(o.id), [])
                c2 = [v for v, s, nn in c if str(o.tel or '').replace('-', '') in s.replace('-', '') and s] or [v for v, s, nn in c]
                vol = c2[0] if len(set(c2)) == 1 else None
            if vol: oc = dict(ev=ev, vol=vol, page=int(m.group(2)), col=int(m.group(3)), y=float(m.group(4)), unit='px300', id=str(o.id))
    occ[rid] = dict(elerheto=[oc] if oc else [], hianyzo=[] if oc else [ev])
    rows.append(dict(id=rid, aix=int(ix), ev=ev, k=r.ker, kor=r.kor, a=r.alak, h=None if r.h != r.h else int(r.h), egys=r.utca_egyseges, mod=r['mod'],
                     uj=r.mai_uj, regi=r.mai_regi, nev=str(o.nev)[:90], cim=str(o.cim), tel=str(o.tel or '')))
json.dump(occ, open('elofordulasok_e.json', 'w'), ensure_ascii=False)
json.dump(rows, open('elteres_sorok_BELSO.json', 'w'), ensure_ascii=False)
need = sorted({(o['vol'], o['page']) for v in occ.values() for o in v['elerheto']})
print(len(rows), 'kártya; előfordulás:', sum(1 for v in occ.values() if v['elerheto']), '; oldal:', len(need))
from collections import Counter; print(Counter(v for v, p in need))
json.dump(need, open('szukseges_oldalak.json', 'w'))
