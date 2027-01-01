# N016c – a hibás vagy kétes ház-kapcsolások cím szerinti újrakötése az 1933-as házjegyzékhez
# Lépések: (1) azonos (kerület, utcakulcs, házszám) az 1933-as jegyzékben; (2) a régi név telefonkönyvi mai utcája + házszám = az 1933-as ház mai utcája + házszáma
import pandas as pd, numpy as np, re, json, collections, unicodedata
src = open('/home/claude/N015/N015b_ocr_es_kerulet.py').read(); i = src.index('def fold'); j = src.index("A['k']"); exec(src[i:j])
I = '/mnt/user-data/uploads/AI_BP_TELEFON/12_ingatlan_cimtar/'
def hn(x):
    m = re.match(r'\s*(\d+)', str(x or '')); return int(m.group(1)) if m else None
H = pd.read_csv(I + '048_haztulajdonosok_1933.csv', sep=';', dtype=str).drop_duplicates('haz_id')
H['ker'] = H.kerulet.fillna('').str.upper(); H['kk'] = H.utca.map(lambda s: ukey(s) + '#' + tipus(s)); H['h'] = H.hazszam.map(hn)
c1 = collections.Counter(zip(H.ker, H.kk, H.h)); K1 = {(a, b, c): hid for a, b, c, hid in zip(H.ker, H.kk, H.h, H.haz_id) if c and c1[(a, b, c)] == 1}
c2 = collections.Counter(zip(H.mai_utca, H.h)); K2 = {(a, c): hid for a, c, hid in zip(H.mai_utca, H.h, H.haz_id) if a == a and c and c2[(a, c)] == 1}
S = []
for ev in (1926, 1931, 1942):
    d = pd.read_csv(f'N016_hazkapcsolas_audit_{ev}.csv', sep=';', dtype=str)
    d['h'] = d.hazszam.map(hn); d['ka'] = d.utca.map(lambda s: ukey(s) + '#' + tipus(s))
    d['haz1933_N016'] = d.haz1933; d['ujrakotes'] = ''
    bad = d.allapot.isin(['elter_hibas', 'elter_nem_eldontheto'])
    for i in d.index[bad]:
        k, a, h, ma = str(d.at[i, 'kerulet'] or '').upper(), d.at[i, 'ka'], d.at[i, 'h'], d.at[i, 'mai_a']
        new = K1.get((k, a, h)) or (K2.get((ma, h)) if isinstance(ma, str) else None)
        if new and new != d.at[i, 'haz1933']: d.at[i, 'haz1933_N016'] = new; d.at[i, 'ujrakotes'] = 'cim_szerint'
        elif d.at[i, 'allapot'] == 'elter_hibas': d.at[i, 'haz1933_N016'] = ''; d.at[i, 'ujrakotes'] = 'kapcsolas_torolve'
    vc = d[bad].ujrakotes.value_counts().to_dict()
    S.append(dict(ev=ev, kapcsolt=len(d), hibas=int((d.allapot == 'elter_hibas').sum()), ketes=int((d.allapot == 'elter_nem_eldontheto').sum()), **vc))
    d.drop(columns=['ka']).to_csv(f'N016_hazkapcsolas_javitott_{ev}.csv', sep=';', index=False)
print(pd.DataFrame(S).fillna(0).to_string(index=False)); json.dump(S, open('N016_stat_c.json', 'w'), ensure_ascii=False, indent=1, default=int)
