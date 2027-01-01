# N020d – minden átnézendő sorhoz: kinek a címe (név, teljes cím, év, forrás), a kivágaton látható tétel elöl
import pandas as pd, json, re
U = '/mnt/user-data/uploads/AI_BP_TELEFON/'
R = json.load(open('app/sorok.json')); E = json.load(open('elofordulasok.json'))
L = pd.read_pickle('/home/claude/N017/leltar.pkl'); O = pd.read_pickle('/home/claude/N016/out_a.pkl')
H = pd.read_pickle('/home/claude/N019/alap.pkl')['H']
HJ = {}
for ev, f, sep in [(1926, '177_haztulajdonosok_1926.csv', ';'), (1931, '174_hazjegyzek_1931.csv', ';'), (1942, '172_ingatlanok_1942.csv', ','), (1933, '048_haztulajdonosok_1933.csv', ';')]:
    HJ[ev] = pd.read_csv(U + '12_ingatlan_cimtar/' + f, sep=sep, dtype=str).drop_duplicates('haz_id').set_index('haz_id')
def rov(s, n=70):
    s = re.sub(r'\s+', ' ', str(s or '')).strip(); return s if len(s) <= n else s[:n - 1] + '…'
def ures(x): return x is None or (isinstance(x, float) and x != x) or str(x).strip() in ('', 'nan')
out = {}
for r in R:
    kik = []
    s = L[(L.ker == r['k']) & (L.kor == r['kor']) & (L.alak == r['a']) & (L.forras == 'telefonkonyv')]
    for i in s.index:
        o = O.loc[i]
        kik.append(dict(ev=int(o.ev), f='telefonkönyv', nev=rov(o.nev), cim=rov(o.cim, 50), tel='' if ures(o.tel) else str(o.tel), oid=str(o.id)))
    hs = H[(H.ker == r['k']) & (H.kor == r['kor']) & (H.alak == r['a'])]
    for _, h in hs.iterrows():
        ev = int(h.ev)
        if ev not in HJ or h.haz_id not in HJ[ev].index: continue
        d = HJ[ev].loc[h.haz_id]
        nev = d.get('tulajdonos_nev'); lasd = d.get('lasd')
        nev = rov(nev) if not ures(nev) else ('lásd ' + rov(lasd, 50) if not ures(lasd) else '(név nincs)')
        hz = '' if ures(d.get('hazszam')) else ' ' + str(d['hazszam'])
        kik.append(dict(ev=ev, f='házjegyzék', nev=nev, cim=rov(str(d.get('utca')) + hz, 50), tel='', oldal=str(d.get('oldal'))))
    # a kivágaton látható tétel kerüljön előre
    el = E.get(r['id'], {}).get('elerheto', [])
    def kulcs(k):
        for j, o in enumerate(el):
            if o['ev'] == k['ev']:
                if o.get('id') and k.get('oid') == o['id']: return (0, j)
                if o['vol'].startswith('HJ') and k['f'] == 'házjegyzék': return (1, j)
                if o['unit'] == 'szoveg' and k['f'] == 'telefonkönyv' and k['nev'][:25] == rov(o['minta'])[:25]: return (0, j)
                return (2, j)
        return (3, 0)
    kik.sort(key=lambda k: (kulcs(k), k['ev']))
    out[r['id']] = [{k: v for k, v in x.items() if k not in ('oid',)} for x in kik[:6]]
for r in R: r['kik'] = out[r['id']]
json.dump(R, open('app/sorok.json', 'w'), ensure_ascii=False)
print('sor névvel:', sum(1 for v in out.values() if v), '/', len(out))
for k in ('r0271', 'r0194', 'r0117'): print(k, out[k][:3])
