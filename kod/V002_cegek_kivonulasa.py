# V002 – Cégek kivonulása az ingatlanból 1931 → 1933 (válság-szál, 7. pont)
# Bemenet: 12_ingatlan_cimtar/174c_palya_1931_1942.csv (pálya, biztos kapcsolat), 174_hazjegyzek_1931.csv,
#          048_haztulajdonosok_1933.csv, 10_halozat/179_kj_cegek_egyseges.csv (közjegyzői cégtábla, egységesített)
import pandas as pd, re, unicodedata, json, collections, sys
from rapidfuzz import fuzz, process
P = sys.argv[1] if len(sys.argv) > 1 else '/mnt/user-data/uploads/AI_BP_TELEFON/'
OUT = sys.argv[2] if len(sys.argv) > 2 else 'out/'
import os; os.makedirs(OUT, exist_ok=True)
pal = pd.read_csv(P + '12_ingatlan_cimtar/174c_palya_1931_1942.csv', dtype=str, sep=None, engine='python')
h31 = pd.read_csv(P + '12_ingatlan_cimtar/174_hazjegyzek_1931.csv', dtype=str, sep=None, engine='python').set_index('haz_id')
h33 = pd.read_csv(P + '12_ingatlan_cimtar/048_haztulajdonosok_1933.csv', dtype=str, encoding='utf-8-sig', sep=None, engine='python').set_index('haz_id')
kj = pd.read_csv(P + '10_halozat/179_kj_cegek_egyseges.csv', dtype=str, sep=None, engine='python')

pal = pal[pal.biztos == 'True'].copy()
pal['valt'] = pal.valt_31_33 == 'True'
pal['nev31'] = pal.haz1931.map(h31.tulajdonos_nev); pal['nev33'] = pal.haz1933.map(h33.tulajdonos_nev)
pal['tip33r'] = pal.haz1933.map(h33.tulajdonos_tipus)
for c in ('amb_pengo', 'emelet', 'terulet_m2'): pal[c] = pd.to_numeric(pal.haz1933.map(h33[c]), errors='coerce')

def ascii_(s):
    s = unicodedata.normalize('NFKD', str(s or '').lower()); s = ''.join(c for c in s if not unicodedata.combining(c))
    return s.replace('cz', 'c')
ROV = [(r'\bmagy\b', 'magyar'), (r'\balt\b', 'altalanos'), (r'\bker\b', 'kereskedelmi'), (r'\bip\b', 'ipari'), (r'\bbpesti\b', 'budapesti'),
       (r'\bszfov\b', 'szekesfovarosi'), (r'\borsz\b', 'orszagos'), (r'\bint\b', 'intezet'), (r'\bvall\b', 'vallalat'), (r'\bkir\b', 'kiralyi')]
JOGI = r'\b(r ?t|rt|reszvenytarsasag|kft|bt|kkt|tarsasag|f a|ceg|utoda|es|s|a|az)\b'
def ckulcs(n):
    s = re.sub(r'[^a-z0-9 ]', ' ', ascii_(n))
    for a, b in ROV: s = re.sub(a, b, s)
    s = re.sub(JOGI, ' ', s); return re.sub(r'\s+', '', s)

TIPUS = [('pénzintézet', r'bank|takarek|hitel|penzint|jelzalog|leszamito|kolcsono|szovetkezet'),
         ('biztosító', r'biztosit|assicura|phonix|phoenix|generali|anker|providentia|gondviseles'),
         ('építő-, telek- és ingatlanvállalat', r'epito|epitesi|telek|ingatlan|berhaz|hazepit|parcell|lakasepit|haztulajdon|villatelep|kolonia'),
         ('ipari vállalat, gyár', r'gyar|ipar|malom|serfoz|sorgyar|vasont|gep|textil|fono|szovo|nyomda|vegyi|tegla|cement|villamos|gaz'),
         ('kereskedelmi vállalat', r'keresked|aruhaz|export|import|nagykeresk')]
def tipus(n):
    a = ascii_(n)
    for t, r in TIPUS:
        if re.search(r, a): return t
    return 'egyéb cég, alapítvány, egyesület'

kj['kulcs'] = kj.egyseges_nev.map(ckulcs)
for c in ('elso_ev', 'utolso_ev', 'okirat'): kj[c] = pd.to_numeric(kj[c], errors='coerce')
kjk = kj.drop_duplicates('kulcs').set_index('kulcs'); kulcsok = list(kjk.index)
def kj_kapcs(n):
    k = ckulcs(n)
    if len(k) < 6: return None, None
    if k in kjk.index: return k, 'azonos'
    b = process.extractOne(k, kulcsok, scorer=fuzz.ratio, score_cutoff=92)
    return (b[0], 'kozeli') if b else (None, None)

def csop(df, nevoszlop):
    """cégszintű csoportosítás a tömör kulcs szerint"""
    df = df.copy(); df['kulcs'] = df[nevoszlop].map(ckulcs)
    g = df.groupby('kulcs').agg(nev=(nevoszlop, lambda s: s.value_counts().index[0]), hazak=('haz1931', 'count'),
                                amb=('amb_pengo', 'sum'), kerulet=('kerulet', lambda s: ', '.join(sorted(set(s)))))
    g['tipus'] = g.nev.map(tipus)
    kk = g.nev.map(kj_kapcs); g['kj_kulcs'] = [x[0] for x in kk]; g['kj_kapcs'] = [x[1] for x in kk]
    for c in ('egyseges_nev', 'elso_ev', 'utolso_ev', 'okirat', 'felszamolas_alatt_evek', 'cm1921_bejegyzes_ev'):
        g['kj_' + c] = g.kj_kulcs.map(lambda k: kjk.at[k, c] if isinstance(k, str) else None)
    return g.reset_index().sort_values('hazak', ascending=False)

ki = pal[(pal.tip31 == 'ceg') & (pal.tip33 == 'magan') & pal.valt]          # cégtől magánszemélyhez
be = pal[(pal.tip31 == 'magan') & (pal.tip33 == 'ceg') & pal.valt]          # magánszemélytől céghez
marad = pal[(pal.tip31 == 'ceg') & (pal.tip33 == 'ceg') & ~pal.valt]        # cégnél maradt (viszonyítás)
latszolagos = pal[(pal.tip31 == 'ceg') & (pal.tip33 == 'magan') & ~pal.valt]  # típus-eltérés, de a név azonos (besorolási zaj)
S = dict(biztos_hazak=len(pal), ceg_1931=int((pal.tip31 == 'ceg').sum()), ki=len(ki), be=len(be), marad=len(marad), latszolagos_ki=len(latszolagos))
S['ki_uj_tulajdonos_tipus_1933'] = ki.tip33r.value_counts().to_dict()
S['be_uj_tulajdonos_tipus_1933'] = be.tip33r.value_counts().to_dict()
gki = csop(ki, 'nev31'); gbe = csop(be, 'nev33'); gma = csop(marad, 'nev31')
for nev, g in (('ki', gki), ('be', gbe), ('marad', gma)):
    S[f'{nev}_cegek'] = len(g)
    S[f'{nev}_tipus_hazak'] = g.groupby('tipus').hazak.sum().sort_values(ascending=False).to_dict()
    kap = g[g.kj_kulcs.notna()]
    S[f'{nev}_kj_kapcsolt'] = [len(kap), round(len(kap) / len(g), 3)]
    if len(kap):
        S[f'{nev}_kj_utolso_ev_le_1934'] = round(float((kap.kj_utolso_ev <= 1934).mean()), 3)
        S[f'{nev}_kj_fa'] = int(kap.kj_felszamolas_alatt_evek.notna().sum())
        S[f'{nev}_kj_fa_lista'] = kap[kap.kj_felszamolas_alatt_evek.notna()][['nev', 'hazak', 'kj_felszamolas_alatt_evek', 'kj_utolso_ev']].values.tolist()
# házméret: a cégtől eladott házak nagyobbak/kisebbek-e?
for nev, d in (('ki', ki), ('be', be), ('marad', marad), ('magan_marad', pal[(pal.tip31 == 'magan') & (pal.tip33 == 'magan') & ~pal.valt])):
    S[f'{nev}_haz_median'] = dict(amb_pengo=float(d.amb_pengo.median()), emelet=float(d.emelet.median()), terulet_m2=float(d.terulet_m2.median()), n=len(d))
S['ki_kerulet'] = ki.kerulet.value_counts().to_dict(); S['be_kerulet'] = be.kerulet.value_counts().to_dict()
gki.to_csv(OUT + 'V002_cegek_kivonulo_1931_1933.csv', index=False); gbe.to_csv(OUT + 'V002_cegek_belepo_1931_1933.csv', index=False)
gma.to_csv(OUT + 'V002_cegek_marado_1931_1933.csv', index=False)
json.dump(S, open(OUT + 'V002_stat.json', 'w'), ensure_ascii=False, indent=1, default=str)
print(json.dumps({k: v for k, v in S.items() if not k.endswith('lista')}, ensure_ascii=False, indent=0, default=str))
print(gki.head(30)[['nev', 'hazak', 'tipus', 'kj_kapcs', 'kj_utolso_ev', 'kj_felszamolas_alatt_evek']].to_string())
print(gbe.head(25)[['nev', 'hazak', 'tipus', 'kj_kapcs', 'kj_elso_ev']].to_string())
