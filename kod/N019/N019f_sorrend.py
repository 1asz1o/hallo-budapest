# N019f – házjegyzéki sorrend-módszer: a jegyzék kerületenként, ábécérendben halad. Egy olvashatatlan fejlécű utca helyén
# az az utca áll, amely (1) a jegyzék adott évében máshol nem szerepel, (2) a betűrendben a megelőző és a következő hiteles utca közé esik,
# (3) házszámai a többi év jegyzékében megegyeznek a csoport házszámaival. Holdout: hiteles utcák fejlécét elrejtjük, és visszajósoljuk.
import pandas as pd, numpy as np, re
from rapidfuzz import fuzz
exec(open('N019a_kapcsolasi_javitas.py').read().split('EREDM = []')[0])
def fk(kt): return kt.split('#')[0]
H = H.sort_values(['ev', 'sor']).reset_index(drop=True)
H['h'] = pd.to_numeric(H.h, errors='coerce')
# futamok: egymást követő sorok azonos (ker, kt) értékkel
H['futam'] = ((H.kt != H.kt.shift()) | (H.ker != H.ker.shift()) | (H.ev != H.ev.shift())).cumsum()
F = H.groupby('futam').agg(ev=('ev', 'first'), kor=('kor', 'first'), ker=('ker', 'first'), kt=('kt', 'first'), all_=('all', 'first'), cel=('cel', 'first'),
                           n=('haz_id', 'size'), hs=('h', lambda s: set(s.dropna().astype(int))), alak=('alak', 'first')).reset_index()
# az egyes évek jegyzékében szereplő hiteles célutcák (kerületenként)
JELEN = F[F.all_ != 'ell'].groupby(['ev', 'ker']).cel.apply(set).to_dict()
# a kerület hiteles utcái a korszakban, házszámaikkal (minden forrásból: telefonkönyv + többi jegyzék)
HS = {}
for (ker, ko, cel), s in pd.concat([P[['ker', 'kor', 'cel', 'h']], H[['ker', 'kor', 'cel', 'h']]]).dropna(subset=['cel', 'h']).groupby(['ker', 'kor', 'cel']).h:
    HS.setdefault((ker, ko), {})[cel] = set(s.astype(int))
def vz(k):
    k = k.replace('rn', 'm').replace('cz', 'c').replace('y', 'i'); k = re.sub(r'[ljt1f]', 'i', k); k = k.replace('e', 'c').replace('h', 'b').replace('s', 'z'); return re.sub(r'(.)\1+', r'\1', k)
def jelolt(i, rejtett=None):
    f = F.loc[i]; ev, ker, ko = f.ev, f.ker, f.kor
    if not ker: return None
    # szomszédos hiteles futamok ugyanabban a jegyzékben és kerületben
    elo = F[(F.index < i) & (F.ev == ev) & (F.ker == ker) & (F.all_ != 'ell')].tail(2)
    uta = F[(F.index > i) & (F.ev == ev) & (F.ker == ker) & (F.all_ != 'ell')].head(2)
    if not len(elo) or not len(uta): return None
    lo, hi = min(fk(c) for c in elo.cel), max(fk(c) for c in uta.cel)                    # két szomszéd tűrés (rendezési eltérések)
    jelen = JELEN.get((ev, ker), set()) - ({rejtett} if rejtett else set())
    cands = []
    for cel, hs in HS.get((ker, ko), {}).items():
        if cel in jelen or not (lo <= fk(cel) <= hi): continue
        ov = len(f.hs & hs) / len(f.hs) if f.hs else 0
        if f.kt.split('#')[1] != cel.split('#')[1] and 'U' not in (f.kt[-1], cel[-1]): continue      # típus: utca ↔ más csak ha az OCR elvesztette
        s = max(fuzz.ratio(fk(f.kt), fk(cel)), fuzz.ratio(vz(fk(f.kt)), vz(fk(cel))) - 2)
        cands.append((cel, ov, s))
    if not cands: return None
    cands.sort(key=lambda x: (x[1], x[2]), reverse=True)
    return cands
def dont(cands, nf):
    if not cands: return None
    b = cands[0]; m = cands[1] if len(cands) > 1 else (None, 0, 0)
    if b[1] >= .7 and (b[1] - m[1] >= .2) and b[2] >= 65: return b[0]
    return None
# holdout: hiteles futamok (≥3 ház) – a saját nevük „hiányzik”, ki kell találni
hold = F[(F.all_ != 'ell') & (F.n >= 3) & (F.ker != '')]; hold = hold.sample(min(4000, len(hold)), random_state=1)
jo = []
for i in hold.index:
    c = jelolt(i, rejtett=F.at[i, 'cel']); d = dont(c, F.at[i, 'n'])
    if d is not None: jo.append(d == F.at[i, 'cel'])
print('holdout futam:', len(hold), 'döntés:', len(jo), 'pontosság:', round(100 * np.mean(jo), 1), '(a hasonlósági feltétel itt a saját névvel teljesül, ezért ez felső becslés)')
# alkalmazás
E = F[F.all_ == 'ell']; out = []
for i in E.index:
    c = jelolt(i); d = dont(c, F.at[i, 'n'])
    out.append((i, d, c[:3] if c else None))
R = pd.DataFrame(out, columns=['futam', 'cel', 'jeloltek']).merge(F[['ev', 'kor', 'ker', 'kt', 'alak', 'n']], left_on='futam', right_index=True)
# egy célutca egy jegyzékévben csak egy futamhoz tartozhat: ütközésnél egyik sem dől el
R['dup'] = R.duplicated(['ev', 'ker', 'cel'], keep=False) & R.cel.notna()
R.loc[R.dup, 'cel'] = None
R['nev'] = [NEVE.get((a, b, c), c) if c else None for a, b, c in zip(R.ker, R.kor, R.cel)]
print('ellenőrizendő futam:', len(R), 'rekord:', R.n.sum(), '| feloldva futam:', R.cel.notna().sum(), 'rekord:', R[R.cel.notna()].n.sum())
pd.set_option('display.width', 200)
print(R[R.cel.notna()].sort_values('n', ascending=False).head(30)[['ev', 'ker', 'alak', 'nev', 'n']].to_string(index=False))
R.to_pickle('S_eredmeny.pkl'); H.to_pickle('H_futam.pkl')
