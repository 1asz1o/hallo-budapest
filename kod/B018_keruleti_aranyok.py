import json, numpy as np, pandas as pd
r17 = json.load(open('/home/claude/b017/out/B017_eredmenyek.json')); n = json.load(open('out/B018_nep.json'))
soc = r17['kerulet_tarsadalom_1930']; out = {}
for key, base in (('1930–1944 összes', 'atlag'), ('1930–1944 politikai', 'atlag'), ('1945–1949 politikai', 1949), ('1945–1949 összes', 1949)):
    t = r17['kerulet'][key]; rows = {}
    for k, (c, p30, _) in t.items():
        den = (p30 + n['nep1941'][k]) / 2 if base == 'atlag' else n['nep1949'][k]
        rows[k] = dict(n=c, nevezo=round(den), ezrelek=round(1000 * c / den, 2), ezrelek_1930_alapon=t[k][2])
    r = pd.DataFrame(rows).T
    kor = {s: round(float(np.corrcoef(r.ezrelek.astype(float), [soc[k][s] for k in r.index])[0, 1]), 2) for s in ('ipar', 'kozszolg', 'cseled', 'keresk')}
    out[key] = dict(nevezo='1930 és 1941 átlaga' if base == 'atlag' else '1949', kerulet=rows, korrelacio_1930_tarsadalommal=kor)
    print(key, kor); print(r.sort_values('ezrelek', ascending=False).to_string())
json.dump(out, open('out/B018_keruleti_aranyok.json', 'w'), ensure_ascii=False, indent=1)
pd.DataFrame({k: {kk: v['ezrelek'] for kk, v in d['kerulet'].items()} for k, d in out.items()}).to_csv('out/B018_keruleti_aranyok.csv', encoding='utf-8-sig')
