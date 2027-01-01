# N032g – Az időbeli összehasonlítás kapcsolatai (1926/1931/1942 → 1933): a legfrissebb (N024) kapcsolatkészlet és az 1:1 („biztos”) szabály.
# A hely (N032c) ettől független; a kapcsolat csak a változási mutatókhoz kell.
# Biztos: az 1933-as házhoz az adott évből egyetlen tétel tartozik, és a házszám (első szám) egyezik; több tételnél az egyező hrsz-ű és házszámú, ha egyértelmű.
import pandas as pd, numpy as np, re, json, collections
I = '/mnt/user-data/uploads/AI_BP_TELEFON/12_ingatlan_cimtar/'
L = pd.read_csv('/home/claude/N024/N024_hazkapcsolas.csv', dtype=str)
t33 = pd.read_csv('/home/claude/N016/048_haztulajdonosok_1933_N016.csv', sep=';', dtype=str, low_memory=False).drop_duplicates('haz_id').set_index('haz_id')
def h1(s):
    m = re.match(r'\s*(\d+)', str(s or '')); return int(m.group(1)) if m else None
def hr(s): return re.sub(r'\s', '', str(s or '')).strip('.') or None
SRC = {1926: (I + '177_haztulajdonosok_1926.csv', ';'), 1931: (I + '174_hazjegyzek_1931.csv', ';'), 1942: (I + '172_ingatlanok_1942.csv', ',')}
def biztos(d, link, heq_kell=True):
    """d: az év tételei (index haz_id), link: haz_id → haz1933. Visszaad: haz_id → bool"""
    x = pd.DataFrame({'h': link}).dropna(); x = x[x.h != '']
    x = x[x.index.isin(d.index) & x.h.isin(t33.index)]
    x['heq'] = [h1(d.at[a, 'hazszam']) is not None and h1(d.at[a, 'hazszam']) == h1(t33.at[b, 'hazszam']) for a, b in zip(x.index, x.h)]
    x['req'] = [hr(d.at[a, 'helyrajzi_szam']) is not None and hr(d.at[a, 'helyrajzi_szam']) == hr(t33.at[b, 'helyrajzi_szam']) for a, b in zip(x.index, x.h)]
    out = pd.Series(False, index=link.index)
    for h, g in x.groupby('h'):
        if len(g) == 1:
            if g.heq.iloc[0] or not heq_kell: out[g.index[0]] = True
        else:
            c = g[g.req]
            if len(c) > 1: c = c[c.heq]
            if len(c) == 1: out[c.index[0]] = True
    return out
import sys
HEQ26 = sys.argv[1] == '1' if len(sys.argv) > 1 else True
ST, OUT = {}, {}
for ev, (f, sep) in SRC.items():
    d = pd.read_csv(f, sep=sep, dtype=str, low_memory=False)
    d = d[d.tetel_tipus == 'ingatlan'].drop_duplicates('haz_id').set_index('haz_id')
    regi_b = (d['biztos33'] if ev == 1926 else d['kapcs_biztos']).eq('True')
    regi_l = d.haz1933.where(d.haz1933.notna(), None)
    # a szabály próbája a korábbi kapcsolatokon: mennyire adja vissza a korábbi „biztos” jelölést
    for hk in (True, False):
        bb = biztos(d, regi_l, hk); print(ev, 'házszám kell' if hk else 'házszám nem kell', round(float((bb == regi_b)[regi_l.notna()].mean()), 3), int(bb.sum()))
    HK = {1926: HEQ26, 1931: True, 1942: False}[ev]
    b0 = biztos(d, regi_l, HK)
    egy = (b0 == regi_b)[regi_l.notna()]
    l = L[L.ev == str(ev)].set_index('haz_id').haz1933_N024
    l = l.reindex(d.index)
    b1 = biztos(d, l, HK)
    ST[ev] = dict(tetel=len(d), regi_kapcsolt=int(regi_l.notna().sum()), regi_biztos=int(regi_b.sum()),
                  szabaly_regi_kapcsolatokon=int(b0.sum()), egyezes_a_regi_jelolessel=round(float(egy.mean()), 3),
                  uj_kapcsolt=int(l.notna().sum()), uj_biztos=int(b1.sum()),
                  biztos_mindketto=int((b1 & regi_b).sum()), csak_regi=int((regi_b & ~b1).sum()), csak_uj=int((b1 & ~regi_b).sum()))
    OUT[ev] = pd.DataFrame({'haz1933': l, 'biztos': b1})
    print(ev, ST[ev])
pd.to_pickle(OUT, '/home/claude/N033/haz/kapcsolatok_N024_biztos.pkl')
json.dump(ST, open('/home/claude/N033/haz/N032g_kapcsolat_stat.json', 'w'), ensure_ascii=False, indent=1)
