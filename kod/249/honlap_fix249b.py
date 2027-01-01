"""249 – 7. tétel kiegészítése: a rácseltolásos/tipológiai kritika két még régi száma.
Forrás: r249/249_magan_ari_ujraszamolva.json (106 cella, 23 005 tétel):
  - Ward(6) a 20 ágazatos Hellinger-profilon vs. a magánszemélyek nélküli 19 ágazatos profilon:
    korrigált Rand-index 0,652 (a régi 104 cellán ugyanez a módszer 0,51-et ad vissza);
  - a „magánszemélyek és egyéb” aránya típusonként 0,30–4,26% (a cellákban 0–19,4%),
    ezért a mondat a típusokra vonatkozik, nem a cellákra.
Használat: python3 -I honlap_fix249b.py <oldalgyökér>
"""
import sys, pathlib

ROOT = pathlib.Path(sys.argv[1])
CSERE = {
    'index.html': [
        ('A cellák tételeinek 0,4–4%-át adó', 'A típusonként a tételek 0,3–4%-át adó'),
        ('(korrigált Rand-index 0,51)', '(korrigált Rand-index 0,65)'),
    ],
    'en/index.html': [
        ('only 0.4–4% of the cells’ entries', 'only 0.3–4% of each type’s entries'),
        ('(adjusted Rand index 0.51)', '(adjusted Rand index 0.65)'),
    ],
    'de/index.html': [
        ('nur 0,4–4 % der Einträge der Zellen', 'nur 0,3–4 % der Einträge je Typ'),
        ('(bereinigter Rand-Index 0,51)', '(bereinigter Rand-Index 0,65)'),
    ],
    'fr/index.html': [
        ('que 0,4–4 % des entrées des cellules', 'que 0,3–4 % des entrées de chaque type'),
        ('(indice de Rand ajusté 0,51)', '(indice de Rand ajusté 0,65)'),
    ],
}
for rel, parok in CSERE.items():
    p = ROOT / rel
    s = p.read_text(encoding='utf-8')
    for regi, uj in parok:
        n = s.count(regi)
        assert n == 1, (rel, regi, n)
        s = s.replace(regi, uj)
    p.write_text(s, encoding='utf-8')
    print(rel, 'ok')
