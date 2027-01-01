# 258: a „Ki lakott drága és olcsó házakban?” rész régi mondatának és ábrafeliratának igazítása
# a „Házak a bérjövedelem-rangsorban 1933 és 1942 között” vizsgálat eredményéhez, négy nyelven.
# Használat: python3 honlap_fix258.py <be_mappa> <ki_mappa>
import sys, os, shutil

CSERE = {
 'index.html': [
  ('<li><b>Két elmozdulás.</b> A vendéglátók a drágább házakból az olcsóbbakba kerültek. Az 1942-es bérrangsor szerint az orvosok és a jogászok már nem felülreprezentáltak a legdrágább házakban, bár a legolcsóbbakból továbbra is hiányoznak. Mivel a lakók itt ugyanazok (1936), ez a házak rangsorának változása, nem költözés.</li>',
   '<li><b>Egy elmozdulás.</b> A vendéglátók a drágább házakból az olcsóbbakba kerültek. Az 1942-es bérrangsor szerint első látásra az orvosok és a jogászok már nem felülreprezentáltak a legdrágább házakban, ez azonban főleg abból adódik, hogy ez az összevetés 1942-ben más házakat kötött össze, mint 1933-ban. Ugyanazokon a házakon és lakókon az egészségügyi és jogi foglalkozásúak túlsúlya a legdrágább ötödben alig változik: 1,09 → 1,07, illetve 1,11 → 1,09 (1 = átlag). Részletesen: Ingatlantulajdon → Változások, „Házak a bérjövedelem-rangsorban 1933 és 1942 között”.</li>'),
  ('0,72 (az 1942-es bérrangsorral); a ρ rangkorreláció, 1 = azonos sorrend. © 2026 Ferenczi László, CC BY 4.0.</p>',
   '0,72 (az 1942-es bérrangsorral); a ρ rangkorreláció, 1 = azonos sorrend. Az 1936 × 1942-es sor az 1942-es címtár házain alapul (csak I–X. kerület), nem ugyanazokon, mint a másik két sor; eltérésének, és így a 0,72-es értéknek is, egy része ebből adódik. © 2026 Ferenczi László, CC BY 4.0.</p>'),
 ],
 'en/index.html': [
  ('<li><b>Two shifts.</b> Catering moved from more expensive to cheaper houses. By the 1942 rent ranking, doctors and lawyers are no longer over-represented in the most expensive houses, although they are still absent from the cheapest. As the residents are the same here (1936), this reflects a change in the ranking of houses, not moves.</li>',
   '<li><b>One shift.</b> Catering moved from more expensive to cheaper houses. By the 1942 rent ranking, doctors and lawyers at first sight are no longer over-represented in the most expensive houses, but this comes mainly from the comparison linking different houses in 1942 than in 1933. On the same houses and residents, the over-representation of health and law occupations in the most expensive fifth barely changes: 1.09 → 1.07 and 1.11 → 1.09 (1 = average). In detail: Property ownership → Changes, “Houses in the rental-income ranking, 1933 and 1942”.</li>'),
  ('0.72 (with the 1942 rent ranking); ρ is a rank correlation, 1 = identical order. © 2026 László Ferenczi, CC BY 4.0.</p>',
   '0.72 (with the 1942 rent ranking); ρ is a rank correlation, 1 = identical order. The 1936 × 1942 series is based on the houses of the 1942 register (districts I–X only), not on the same houses as the other two series; part of its difference, and so of the value 0.72, comes from this. © 2026 László Ferenczi, CC BY 4.0.</p>'),
 ],
 'de/index.html': [
  ('<li><b>Zwei Verschiebungen.</b> Das Gastgewerbe wanderte aus teureren in billigere Häuser. Nach der Mietrangfolge von 1942 sind Ärzte und Juristen in den teuersten Häusern nicht mehr überrepräsentiert, fehlen aber weiterhin in den billigsten. Da die Bewohner hier dieselben sind (1936), spiegelt dies eine veränderte Rangfolge der Häuser, keine Umzüge.</li>',
   '<li><b>Eine Verschiebung.</b> Das Gastgewerbe wanderte aus teureren in billigere Häuser. Nach der Mietrangfolge von 1942 scheinen Ärzte und Juristen in den teuersten Häusern nicht mehr überrepräsentiert; das kommt aber vor allem daher, dass dieser Vergleich 1942 andere Häuser verknüpfte als 1933. Auf denselben Häusern und Bewohnern ändert sich die Überrepräsentation von Gesundheits- und Rechtsberufen im teuersten Fünftel kaum: 1,09 → 1,07 bzw. 1,11 → 1,09 (1 = Durchschnitt). Ausführlich: Immobilienbesitz → Veränderungen, „Häuser in der Mietertragsrangliste 1933 und 1942“.</li>'),
  ('0,72 (mit der Mietrangfolge von 1942); ρ ist eine Rangkorrelation, 1 = gleiche Reihenfolge. © 2026 László Ferenczi, CC BY 4.0.</p>',
   '0,72 (mit der Mietrangfolge von 1942); ρ ist eine Rangkorrelation, 1 = gleiche Reihenfolge. Die Reihe 1936 × 1942 beruht auf den Häusern des Verzeichnisses von 1942 (nur Bezirke I–X), nicht auf denselben Häusern wie die beiden anderen Reihen; ein Teil ihrer Abweichung, und damit auch des Werts 0,72, rührt daher. © 2026 László Ferenczi, CC BY 4.0.</p>'),
 ],
 'fr/index.html': [
  ('<li><b>Deux déplacements.</b> La restauration est passée des immeubles plus chers aux moins chers. Selon le classement des loyers de 1942, médecins et juristes ne sont plus surreprésentés dans les immeubles les plus chers, mais restent absents des moins chers. Les habitants étant ici les mêmes (1936), il s’agit d’un changement du classement des immeubles, non de déménagements.</li>',
   '<li><b>Un déplacement.</b> La restauration est passée des immeubles plus chers aux moins chers. Selon le classement des loyers de 1942, médecins et juristes semblent ne plus être surreprésentés dans les immeubles les plus chers, mais cela vient surtout de ce que cette comparaison reliait en 1942 d’autres immeubles qu’en 1933. Sur les mêmes immeubles et les mêmes résidents, la surreprésentation des professions de santé et de droit dans le cinquième le plus cher change à peine : 1,09 → 1,07 et 1,11 → 1,09 (1 = moyenne). En détail : Propriété immobilière → Évolutions, « Les immeubles dans le classement des revenus locatifs, 1933 et 1942 ».</li>'),
  ('0,72 (avec le classement des loyers de 1942) ; ρ est une corrélation de rang, 1 = ordre identique. © 2026 László Ferenczi, CC BY 4.0.</p>',
   '0,72 (avec le classement des loyers de 1942) ; ρ est une corrélation de rang, 1 = ordre identique. La série 1936 × 1942 repose sur les immeubles du registre de 1942 (arrondissements I–X seulement), et non sur les mêmes immeubles que les deux autres séries ; une partie de son écart, et donc de la valeur 0,72, en découle. © 2026 László Ferenczi, CC BY 4.0.</p>'),
 ],
}

def main(be, ki):
    for f, parok in CSERE.items():
        s = open(os.path.join(be, f), encoding='utf-8').read()
        for regi, uj in parok:
            n = s.count(regi)
            assert n == 1, (f, n, regi[:60])
            s = s.replace(regi, uj)
        os.makedirs(os.path.dirname(os.path.join(ki, f)) or ki, exist_ok=True)
        open(os.path.join(ki, f), 'w', encoding='utf-8').write(s)
        print(f, 'ok', len(s))

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
