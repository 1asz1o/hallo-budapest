# 280b – az újrarajzolt ábrák elhelyezése és a hozzájuk igazított képaláírások, négy nyelven.
# A magyar lap a meglévő img/ fájlokat használja (ezek helyére kerülnek az új magyar ábrák);
# az angol, a német és a francia lap a saját nyelvi ábráját tömörített PNG-ként, a lapba ágyazva kapja
# (a honlap fájlkerete 511/512, új fájl nem fér el).
# Futtatás: python3 honlap_fix280b.py <lapok mappája> <ábrák mappája> <tömörített ábrák kimeneti mappája>
import sys, os, re, base64, io, json
from PIL import Image
D, ABRA, TOM = sys.argv[1], sys.argv[2], sys.argv[3]
os.makedirs(TOM, exist_ok=True)
NEVEK = ['037_abra1_agazatok', '037_abra2_telephelyi_hanyados', '038_abra1_cellak_dendrogram_terkep', '038_abra2_rovatok_dendrogram', '038_abra3_keruletek_dendrogram',
         '054_abra1_nagyuzem_kornyezet_kulso', '054_abra2_konstellaciok', '054_abra1_nagyuzem_kornyezet_belso',
         '200_abra1_utcak_tengelyei', '200_abra3_kerulethatarok', '200_abra4_agazatok_teherpalyaudvarok']
NAPLO = []

def tomorit(src, dst):
    im = Image.open(src).convert('RGB')
    q = im.quantize(colors=128, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    q.save(dst, optimize=True)
    return os.path.getsize(src), os.path.getsize(dst)

def R(s, old, new, n, nev):
    c = s.count(old)
    if c != n: raise SystemExit(f'HIBA [{nev}] várt {n}, talált {c}: {old[:90]!r}')
    NAPLO.append((nev, c, old[:60])); return s.replace(old, new)

KA = {
 'hu': [
  ('Sorok: a nagyvállalat ágazata (zárójelben a vállalatok száma); oszlopok: a kisvállalkozás ágazata.', 'Oszlopok: a nagyvállalat ágazata (zárójelben a vállalatok száma); sorok: a kisvállalkozás ágazata.', 2),
  ('A panelcímben álló szám azt mutatja, hányszor gyakoribb a nagyüzem saját ágazata a 400 m-en belüli kisvállalkozások között, mint a városban (telephelyi hányados).',
   'A panelcímben a cégnév (a forrás gépi olvasata szerint), a kerület, a 400 m-en belüli kisvállalkozások száma (n), végül az a szám áll, amely azt mutatja, hányszor gyakoribb a nagyüzem saját ágazata ezek között, mint a városban (telephelyi hányados).', 1),
  ('(1 = azonos ágazati összetétel). Balra:', '(1 = azonos ágazati összetétel). Fent:', 1),
  ('határokkal. Jobbra: határutcák', 'határokkal. Lent: határutcák', 1),
  ('a 34 karakternél hosszabb rovatnevek rövidítve.', 'a 27 karakternél hosszabb rovatnevek rövidítve; a csoportok sorszáma a tételeik Deák tértől mért medián távolsága szerint nő.', 1),
 ],
 'en': [
  ('Rows: sector of the large firm (number of firms in brackets); columns: sector of the small business.', 'Columns: sector of the large firm (number of firms in brackets); rows: sector of the small business.', 2),
  ('Colour is the z-score: frequency of small businesses', 'Colour is the strength of the deviation in standard units (z-score): frequency of small businesses', 2),
  ('The number in the panel title shows how many times more frequent the works’ own sector is among small businesses within 400 m than in the city (location quotient).',
   'Each panel title gives the firm name (as read by OCR from the source), the district, the number of small businesses within 400 m (n) and how many times more frequent the plant’s own sector is among them than in the city (location quotient).', 1),
  ('(1 = identical sector mix). Left:', '(1 = identical sector mix). Top:', 1),
  ('“wrong” boundaries. Right:', '“wrong” boundaries. Bottom:', 1),
  ('heading names longer than 34 characters shortened.', 'heading names longer than 27 characters shortened and given in Hungarian, as in the source; group numbers increase with the median distance of their entries from Deák tér.', 1),
 ],
 'de': [
  ('Zeilen: Branche des Großunternehmens (Zahl der Unternehmen in Klammern); Spalten: Branche des Kleinbetriebs.', 'Spalten: Branche des Großunternehmens (Zahl der Unternehmen in Klammern); Zeilen: Branche des Kleinbetriebs.', 2),
  ('Die Zahl im Paneltitel zeigt, wievielmal häufiger die eigene Branche des Werks unter den Kleinbetrieben im 400-m-Kreis ist als in der Stadt (Standortquotient).',
   'Jeder Paneltitel nennt den Firmennamen (nach der maschinellen Lesung der Quelle), den Bezirk, die Zahl der Kleinbetriebe im 400-m-Kreis (n) und wievielmal häufiger die eigene Branche des Werks unter ihnen ist als in der Stadt (Standortquotient).', 1),
  ('(1 = gleiche Branchenmischung). Links:', '(1 = gleiche Branchenmischung). Oben:', 1),
  ('„falschen“ Grenzen. Rechts:', '„falschen“ Grenzen. Unten:', 1),
  ('Rubriknamen über 34 Zeichen gekürzt.', 'Rubriknamen über 27 Zeichen gekürzt und ungarisch wie in der Quelle; die Gruppennummern steigen mit der medianen Entfernung ihrer Einträge vom Deák tér.', 1),
 ],
 'fr': [
  ('Lignes : secteur de la grande entreprise (nombre d’entreprises entre parenthèses) ; colonnes : secteur de la petite entreprise.', 'Colonnes : secteur de la grande entreprise (nombre d’entreprises entre parenthèses) ; lignes : secteur de la petite entreprise.', 2),
  ('Le nombre dans le titre du panneau indique combien de fois le secteur propre de l’usine est plus fréquent parmi les petites entreprises dans un rayon de 400 m que dans la ville (quotient de localisation).',
   'Chaque titre de panneau indique le nom de l’entreprise (selon la lecture automatique de la source), l’arrondissement, le nombre de petites entreprises dans un rayon de 400 m (n) et combien de fois le secteur propre de l’usine y est plus fréquent que dans la ville (quotient de localisation).', 1),
  ('(1 = composition identique). À gauche :', '(1 = composition identique). En haut :', 1),
  ('« mauvaises » limites. À droite :', '« mauvaises » limites. En bas :', 1),
  ('noms de plus de 34 caractères abrégés.', 'noms de plus de 27 caractères abrégés et donnés en hongrois, comme dans la source ; les numéros des groupes croissent avec la distance médiane de leurs entrées à Deák tér.', 1),
 ],
}

meret = {}
for L, f in [('hu', 'index.html'), ('en', 'en/index.html'), ('de', 'de/index.html'), ('fr', 'fr/index.html')]:
    p = os.path.join(D, f); s = open(p, encoding='utf-8').read(); n0 = len(s.encode('utf-8'))
    for old, new, n in KA[L]: s = R(s, old, new, n, L + ' képaláírás')
    # 1.4 képaláírás: rövidítés helyett a kiírt szakszó
    i = s.index('038_abra2_rovatok_dendrogram.png'); a = s.index('abraal', i); b = s.index('</p>', a)
    cap = s[a:b]; cap2 = cap.replace(' (LQ)', '').replace(' (QL)', '')
    if cap2 == cap: raise SystemExit('HIBA 1.4 LQ ' + L)
    s = s[:a] + cap2 + s[b:]; NAPLO.append((L + ' 1.4 LQ', 1, ''))
    for nev in NEVEK:
        src = os.path.join(ABRA, f'{nev}_{L}.png'); dst = os.path.join(TOM, f'{nev}_{L}.png')
        meret[(nev, L)] = tomorit(src, dst)
        if L != 'hu':
            uri = 'data:image/png;base64,' + base64.b64encode(open(dst, 'rb').read()).decode('ascii')
            if f'src="../img/{nev}.png"' in s: s = R(s, f'src="../img/{nev}.png"', f'src="{uri}"', 1, L + ' ' + nev)
            else: s = R(s, f'src=\\"../img/{nev}.png\\"', f'src=\\"{uri}\\"', 1, L + ' ' + nev + ' (JSON-szövegben)')
    open(p, 'w', encoding='utf-8').write(s)
    print(L, 'lap', n0, '->', len(s.encode('utf-8')))
tot = {L: sum(v[1] for (n, l), v in meret.items() if l == L) for L in ['hu', 'en', 'de', 'fr']}
print('tömörített ábrák összesen (bájt):', tot)
json.dump({f'{n}_{l}': v for (n, l), v in meret.items()}, open(os.path.join(TOM, 'meretek.json'), 'w'), indent=0)
open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fix280b_naplo.txt'), 'w', encoding='utf-8').write('\n'.join(f'{a}\t{b}\t{c}' for a, b, c in NAPLO))
