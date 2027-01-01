# 250g – forró pontok (Getis–Ord Gi*) a 200 m-es ipartopográfiai cellákon, a 215-ös leírás szerint újraírva
# (a 215-ös számítás kódja nem maradt meg; ez a változat az élő data/forro_pontok_200.json-t az élő rácsokon tételre visszaadja – lásd 250_parbeszed).
# Módszer: cellák >= 10 tétel (a 200 m-es fájl minden cellája); változó: az ágazat aránya a cella összes tételében (a nevező a „Magánszemélyek és egyéb”
#   tételeket is tartalmazza; maga ez a kategória nem vizsgált ágazat); súly: a cella és 8 szomszédja (bináris, önmagát is tartalmazó Gi*);
#   feltételes permutáció: a cella saját értéke rögzített, a szomszédok helyére a többi cella értékeiből húzunk; 99 999 húzás, évenként közös
#   permutációs tábla (seed 20261228); kétoldali p = 2·min(p_felső, p_alsó), ahol p_felső = (#(szim >= megf) + 1) / (99 999 + 1);
#   Benjamini–Hochberg q = 0,05 évenként és ágazatonként. Forró: szignifikáns és p_felső < p_alsó; ff: forró és p <= 0,001; hideg: szignifikáns és p_alsó < p_felső.
# Használat: python3 250g_forro_pontok.py <adatkönyvtár> <kimenet.json>
import json, sys, numpy as np
from pyproj import Transformer
D = sys.argv[1].rstrip('/') + '/'; KI = sys.argv[2]
F = Transformer.from_crs(4326, 23700, always_xy=True).transform
SECS = ['Bőr- és cipőipar', 'Egészségügy', 'Elektromos ipar, rádió, telefon', 'Fa- és bútoripar', 'Gép-, vas- és fémipar', 'Jog, közigazgatás, hatóság',
        'Kereskedelem (vegyes, nagy-, bizományi)', 'Közlekedés, jármű, szállítás', 'Mezőgazdaság, bánya, energia, nyersanyag', 'Mérnöki, műszaki és üzleti szolgáltatás',
        'Oktatás, kultúra, egyház, egyesület', 'Papír, nyomda, sajtó, könyv', 'Pénzügy, bank, biztosítás', 'Személyi szolgáltatás', 'Textil, ruházat, divat',
        'Vegyipar, olaj, festék', 'Vendéglátás, szálloda, szórakozás', 'Élelmiszeripar és -kereskedelem', 'Építőipar, építőanyag']
PERMS = 99999; SEED = 20261228
def bh(p, q=0.05):
    p = np.asarray(p); n = len(p); o = np.argsort(p)
    thr = p[o] <= q * np.arange(1, n + 1) / n
    k = np.max(np.where(thr)[0]) + 1 if thr.any() else 0
    sig = np.zeros(n, bool); sig[o[:k]] = True
    return sig
def ev_szamol(feats):
    n = len(feats); ids = [f['id'] for f in feats]
    key = []
    for f in feats:
        x, y = F(*f['geometry']['coordinates'][0][0]); key.append((round(x / 200), round(y / 200)))
    pos = {k: i for i, k in enumerate(key)}
    NB = [[pos[(a + dx, b + dy)] for dx in (-1, 0, 1) for dy in (-1, 0, 1) if (dx or dy) and (a + dx, b + dy) in pos] for (a, b) in key]
    kmax = max(len(x) for x in NB)
    T = np.array([RNG.permutation(n - 1)[:kmax] for _ in range(PERMS)])
    out = {'n': n}; nz = {}
    for si, s in enumerate(SECS):
        y = np.array([f['properties']['profil'].get(s, 0) / f['properties']['tetelek'] for f in feats], float)
        p = np.ones(n); hot = np.zeros(n, bool); z = np.zeros(n)
        S1 = y.sum(); xb = y.mean(); sd = np.sqrt((y ** 2).mean() - xb ** 2)
        for i in range(n):
            k = len(NB[i]); obs = y[i] + y[NB[i]].sum()
            idx = T[:, :k].copy(); idx[idx >= i] += 1
            sims = y[i] + y[idx].sum(1)
            ph = ((sims >= obs - 1e-12).sum() + 1) / (PERMS + 1); pl = ((sims <= obs + 1e-12).sum() + 1) / (PERMS + 1)
            p[i] = min(1.0, 2 * min(ph, pl)); hot[i] = ph < pl
            w = k + 1   # analitikus Gi* (önmagát is tartalmazó, bináris súly): z = (Σw·x − W·x̄) / (s·sqrt((n·W − W²)/(n − 1)))
            z[i] = (obs - w * xb) / (sd * np.sqrt((n * w - w * w) / (n - 1))) if sd > 0 else 0
        sig = bh(p)
        out[str(si)] = {'f': [ids[i] for i in range(n) if sig[i] and hot[i]], 'ff': [ids[i] for i in range(n) if sig[i] and hot[i] and p[i] <= 0.001],
                        'h': [ids[i] for i in range(n) if sig[i] and not hot[i]]}
        nz[s] = z.tolist()
    return out, nz
import os
EV = {}; NZ = {}
for ev in (1917, 1929, 1936, 1947, 1948, 1949):
    RNG = np.random.default_rng(SEED)   # évenként azonos seed (az élő 1917-es eredményt tételre visszaadja)
    feats = json.load(open(D + ('racs/ipar_200.json' if ev == 1929 else f'racs/ipar_{ev}_200.json')))['features']
    EV[str(ev)], NZ[str(ev)] = ev_szamol(feats)
    print(ev, 'cella', EV[str(ev)]['n'], 'forró', sum(len(v['f']) for k, v in EV[str(ev)].items() if k != 'n'))
json.dump({'modszer': 'Getis–Ord Gi*, 200 m cellák (≥10 tétel), szomszédság: a 8 szomszéd cella és maga a cella, változó: az ágazat aránya a cella tételeiben; feltételes permutáció 99 999 húzással, kétoldali p, Benjamini–Hochberg FDR 5% évenként és ágazatonként',
           'agazatok': SECS, 'ev': EV}, open(KI, 'w'), ensure_ascii=False, separators=(',', ':'))
json.dump(NZ, open(KI.replace('.json', '_z.json'), 'w'))
