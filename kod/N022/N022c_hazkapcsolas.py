# N022c – ház-kapcsolás (1926/1931/1942 → 1933) újrafuttatása a javított utcakulcsokkal.
# Kulcs: (kerület, javított utcakulcs, házszám), csak ha az 1933-as jegyzékben egyértelmű. Ellenőrzés: a már kapcsolt házakon
# a régi és az új kapcsolás egyezése; új kapcsolat csak eddig kapcsolatlan házhoz kerül.
import pandas as pd, json, collections, sys
sys.path.insert(0, '/home/claude/N017'); from kulcs import kulcs as K17
sys.path.insert(0, '/home/claude/N021'); from N021_egysegesit import egysegesit
H = pd.read_pickle('/home/claude/N019/alap.pkl')['H'].copy()
C = pd.read_pickle('/home/claude/N021/N021_csoport_dontes.pkl')
S = pd.DataFrame(json.load(open('/home/claude/N020/app/sorok.json'))); D = pd.read_csv('dontesek.tsv', sep='\t', dtype=str).fillna('')
X = S[['id', 'k', 'kor', 'a']].merge(D, on='id')
cel = {(r.ker, r.kor, r.alak): r.cel for r in C[C.dontes == 'automatikus'].itertuples()}
for r in X.itertuples():
    cel[(r.k, r.kor, r.a)] = None if r.dontes in ('NEMUTCA', 'OLV', '?') else K17(r.alak)
g = list(zip(H.ker, H.kor, H.alak))
H['javitott'] = [x in cel for x in g]
H['kulcs_uj'] = [cel[x] if x in cel else (c if isinstance(c, str) else kt) for x, c, kt in zip(g, H.cel, H.kt)]
h33 = H[H.ev == 1933]
cnt = collections.Counter(zip(h33.ker, h33.kulcs_uj, h33.h))
IDX = {(k, u, h): hid for k, u, h, hid in zip(h33.ker, h33.kulcs_uj, h33.h, h33.haz_id) if h == h and cnt[(k, u, h)] == 1}
st, out = [], []
for ev in (1926, 1931, 1942):
    d = pd.read_csv(f'/home/claude/N016/N016_hazkapcsolas_javitott_{ev}.csv', sep=';', dtype=str)
    old = dict(zip(d.haz_id, d.haz1933_N016.fillna('')))
    e = H[H.ev == ev].copy()
    e['regi'] = e.haz_id.map(old).fillna('')
    e['uj'] = [IDX.get((k, u, h), '') for k, u, h in zip(e.ker, e.kulcs_uj, e.h)]
    j = e[e.javitott]
    both = j[(j.regi != '') & (j.uj != '')]
    newl = j[(j.regi == '') & (j.uj != '')]
    st.append(dict(ev=ev, javitott_utcaju_haz=len(j), regi_kapcsolt=int((j.regi != '').sum()), mindketto=len(both),
                   egyezik=int((both.regi == both.uj).sum()), uj_kapcsolat=len(newl)))
    e['haz1933_N022'] = e.regi.where(e.regi != '', e.uj)
    e['kapcsolas_N022'] = ['uj_javitott_utca' if (r == '' and u != '') else '' for r, u in zip(e.regi, e.uj)]
    out.append(e[['ev', 'haz_id', 'ker', 'alak', 'h', 'kulcs_uj', 'haz1933_N022', 'kapcsolas_N022']])
T = pd.DataFrame(st); T['egyezes_arany'] = (T.egyezik / T.mindketto).round(3); print(T.to_string(index=False))
json.dump(st, open('N022_stat_c.json', 'w'), ensure_ascii=False, indent=1, default=int)
pd.concat(out).to_pickle('hazkapcsolas_N022.pkl')
# ---------- a módszer próbája: az összes (nem csak javított) már kapcsolt házon; hrsz-egyezéssel szigorítva is ----------
hr = dict(zip(H.haz_id, H.hrsz.astype(str)))
def hnorm(x): x = str(x).strip(); return x if x not in ('', 'nan', 'None') else None
P = []
for e in out:
    e = e.copy()
    d = pd.read_csv(f'/home/claude/N016/N016_hazkapcsolas_javitott_{int(e.ev.iloc[0])}.csv', sep=';', dtype=str)
    e['regi'] = e.haz_id.map(dict(zip(d.haz_id, d.haz1933_N016.fillna('')))).fillna('')
    e['cim'] = [IDX.get((k, u, h), '') for k, u, h in zip(e.ker, e.kulcs_uj, e.h)]
    e['hrsz_egyezik'] = [hnorm(hr.get(a)) is not None and hnorm(hr.get(a)) == hnorm(hr.get(b)) for a, b in zip(e.haz_id, e.cim)]
    b = e[(e.regi != '') & (e.cim != '')]
    bh = b[b.hrsz_egyezik]
    P.append(dict(ev=int(e.ev.iloc[0]), proba_n=len(b), cim_egyezik=round((b.regi == b.cim).mean(), 3),
                  hrsz_is_n=len(bh), cim_es_hrsz_egyezik=round((bh.regi == bh.cim).mean(), 3) if len(bh) else None))
print(pd.DataFrame(P).to_string(index=False)); json.dump(P, open('N022_proba_hazkapcsolas.json', 'w'), indent=1)
# ---------- végleges: új kapcsolat csak javított utcájú, eddig kapcsolatlan házhoz, cím ÉS hrsz egyezéssel (próba: ≥98,8%) ----------
V, st2 = [], []
for e in out:
    e = e.copy(); ev = int(e.ev.iloc[0])
    d = pd.read_csv(f'/home/claude/N016/N016_hazkapcsolas_javitott_{ev}.csv', sep=';', dtype=str)
    e['regi'] = e.haz_id.map(dict(zip(d.haz_id, d.haz1933_N016.fillna('')))).fillna('')
    e['cim'] = [IDX.get((k, u, h), '') for k, u, h in zip(e.ker, e.kulcs_uj, e.h)]
    e['hrsz_egyezik'] = [hnorm(hr.get(a)) is not None and hnorm(hr.get(a)) == hnorm(hr.get(b)) for a, b in zip(e.haz_id, e.cim)]
    jav = e.haz_id.isin(H[H.javitott].haz_id)
    uj = jav & (e.regi == '') & (e.cim != '') & e.hrsz_egyezik
    e['haz1933_N022'] = e.regi.where(~uj, e.cim); e['kapcsolas_N022'] = uj.map({True: 'uj_javitott_utca_cim_hrsz', False: ''})
    st2.append(dict(ev=ev, javitott_utcaju_haz=int(jav.sum()), kapcsolatlan_volt=int((jav & (e.regi == '')).sum()), uj_kapcsolat=int(uj.sum()),
                    kapcsolt_osszesen_elotte=int((e.regi != '').sum()), kapcsolt_osszesen_utana=int((e.haz1933_N022 != '').sum()), haz=len(e)))
    V.append(e)
print(pd.DataFrame(st2).to_string(index=False)); json.dump(st2, open('N022_stat_c.json', 'w'), indent=1)
pd.concat(V).drop(columns=['cim']).to_pickle('hazkapcsolas_N022.pkl')
