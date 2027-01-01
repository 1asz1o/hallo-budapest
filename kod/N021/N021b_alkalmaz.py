# N021b – az egységes írásmód és a név/jelleg bontás alkalmazása az utcanév-szótár tábláira és az átnéző oldal javaslataira
# Az eredeti táblák (N017/N019) érintetlenek; új változatok: N021_*.pkl / .csv
import pandas as pd, json, sys
sys.path.insert(0, '/home/claude/N021'); from N021_egysegesit import bont, egysegesit
def harom(df, col, pre):
    b = df[col].map(lambda x: bont(x) if isinstance(x, str) else (x, x, None))
    df[pre + '_egyseges'] = b.map(lambda t: t[0]); df[pre + '_nev'] = b.map(lambda t: t[1]); df[pre + '_jelleg'] = b.map(lambda t: t[2])
stat = {}
T = pd.read_pickle('/home/claude/N017/torzs.pkl'); harom(T, 'alak', 'alak'); T.to_pickle('N021_torzs.pkl')
stat['törzs alak'] = (len(T), int((T.alak != T.alak_egyseges).sum()))
V = pd.read_pickle('/home/claude/N017/valtozatok.pkl'); harom(V, 'alak', 'alak'); harom(V, 'torzsnev', 'torzsnev'); V.to_pickle('N021_valtozatok.pkl')
C = pd.read_pickle('/home/claude/N019/N019_csoport_dontes.pkl'); harom(C, 'alak', 'alak'); harom(C, 'cel_nev', 'cel'); C.to_pickle('N021_csoport_dontes.pkl')
stat['N019 csoport cél'] = (int(C.cel_nev.notna().sum()), int((C.cel_nev.notna() & (C.cel_nev != C.cel_egyseges)).sum()))
# leképezés: minden előforduló alak → egységes alak, név, jelleg
al = pd.Series(sorted(set(T.alak.dropna()) | set(V.torzsnev.dropna()) | set(C.cel_nev.dropna())))
M = pd.DataFrame([dict(alak=a, egyseges=b[0], nev=b[1], jelleg=b[2]) for a in al for b in [bont(a)]])
M.to_csv('N021_egyseges_alakok.csv', index=False, encoding='utf-8-sig')
stat['jelleg megoszlás (egységes törzsnevek)'] = M.drop_duplicates('egyseges').jelleg.replace('', '(nincs – helynév)').value_counts().head(12).to_dict()
# átnéző oldal: javaslatok és törzslista egységes alakban
R = json.load(open('/home/claude/N020/app/sorok.json'))
for r in R:
    if r.get('j') and '#' not in r['j']: r['j'] = egysegesit(r['j'])
    r['alt'] = [egysegesit(a) if a and '#' not in a else a for a in (r.get('alt') or [])]
json.dump(R, open('/home/claude/N020/app/sorok.json', 'w'), ensure_ascii=False)
TZ = json.load(open('/home/claude/N020/app/torzs.json'))
TZ = {k: sorted(set(egysegesit(n) for n in v)) for k, v in TZ.items()}
json.dump(TZ, open('/home/claude/N020/app/torzs.json', 'w'), ensure_ascii=False)
json.dump(stat, open('N021_stat.json', 'w'), ensure_ascii=False, indent=1); print(json.dumps(stat, ensure_ascii=False, indent=1))
