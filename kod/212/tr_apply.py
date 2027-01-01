import re
T={
'en':dict(h1=('<h4>Timeline of number formats</h4>','<h4>Number formats</h4>'),
 h2=('<h4>What the volumes themselves say</h4>','<h4>Notes in the volumes</h4>'),
 p3=('According to a preliminary data test, the number groups are hardly separated in space in 1906 and 1917, and increasingly sharply from 1929 (in 1936 e.g. about 90% of the 1-51/1-52 group is in districts I–II).','The number groups are hardly separated in space in 1906 and 1917, and increasingly sharply from 1929. In 1936, e.g., about 90% of the 1-51/1-52 group is in districts I–II.'),
 src='<p class="muted">Sources: the introductory pages of the phone',
 haz=('r.innerHTML=`<h2>Home ownership, 1933 <span class="evbadge">1933</span></h2>','r.innerHTML=`<h2>Real estate ownership</h2>'),
 h5=('<h4>Urban fabric: rent-level fragmentation (new indicators)</h4>','<h4>Urban fabric and rent-level fragmentation</h4>'),
 q=('<p>The question: is the urban fabric uniform','<p>Is the urban fabric uniform'),
 n=('From 13,499 properties mapped to house number with','Rent density could be mapped to house number for 13,499 properties with'),
 g=('within the cell – how large the gap is between the cheapest and the most expensive houses.','within the cell; the gap between the cheapest and the most expensive houses.'),
 fr_=('<p><b>First result:</b> fragmentation','<p>Fragmentation'),
 h7=('<h4>Residents and capital: network results</h4>','<h4>Residents and capital</h4>'),
 tk=('Historical maps','Base maps'),
 fh='<h2>Processed sources and literature</h2>', fp='<p>The site rests on a source base in two parts.'),
'fr':dict(h1=('<h4>Chronologie des formats de numéros</h4>','<h4>Formats de numéros</h4>'),
 h2=('<h4>Ce que disent les volumes eux-mêmes</h4>','<h4>Remarques des volumes</h4>'),
 p3=('Selon un premier test, les groupes de numéros sont à peine séparés dans l’espace en 1906 et 1917, et de plus en plus nettement à partir de 1929 (en 1936, p. ex., environ 90 % du groupe 1-51/1-52 se trouve dans les Ier et IIe arrondissements).','Les groupes de numéros sont à peine séparés dans l’espace en 1906 et 1917, et de plus en plus nettement à partir de 1929. En 1936, p. ex., environ 90 % du groupe 1-51/1-52 se trouve dans les Ier et IIe arrondissements.'),
 src='<p class="muted">Sources',
 haz=('r.innerHTML=`<h2>Propriété immobilière, 1933 <span class="evbadge">1933</span></h2>','r.innerHTML=`<h2>Propriété immobilière</h2>'),
 h5=('<h4>Tissu urbain : fragmentation des loyers (nouveaux indicateurs)</h4>','<h4>Tissu urbain et fragmentation des loyers</h4>'),
 q=('<p>La question : le tissu urbain est-il homogène','<p>Le tissu urbain est-il homogène'),
 n=('À partir de 13 499 immeubles localisés au numéro, avec','La densité locative a pu être cartographiée au numéro pour 13 499 immeubles disposant de'),
 g=('dans la cellule – l’écart entre les maisons les moins chères et les plus chères.','dans la cellule ; l’écart entre les maisons les moins chères et les plus chères.'),
 fr_=('<p><b>Premier résultat :</b> la fragmentation','<p>La fragmentation'),
 h7=('<h4>Habitants et capital : résultats de réseau</h4>','<h4>Habitants et capital</h4>'),
 tk=('Cartes historiques','Fonds de carte'),
 fh='<h2>Sources traitées et bibliographie</h2>', fp='<p>Le site repose sur un corpus de sources en deux parties.'),
'de':dict(h1=('<h4>Zeitleiste der Nummernformen</h4>','<h4>Nummernformate</h4>'),
 h2=('<h4>Was die Bände selbst sagen</h4>','<h4>Anmerkungen der Bände</h4>'),
 p3=('Nach einer vorläufigen Datenprobe sind die Nummerngruppen 1906 und 1917 räumlich kaum getrennt, ab 1929 immer schärfer (1936 z. B. liegen etwa 90 % der Gruppe 1-51/1-52 im I.–II. Bezirk).','Die Nummerngruppen sind 1906 und 1917 räumlich kaum getrennt, ab 1929 immer schärfer. 1936 z. B. liegen etwa 90 % der Gruppe 1-51/1-52 im I.–II. Bezirk.'),
 src='<p class="muted">Quellen: die Einleitungsseiten',
 haz=('r.innerHTML=`<h2>Hauseigentum, 1933 <span class="evbadge">1933</span></h2>','r.innerHTML=`<h2>Immobilieneigentum</h2>'),
 h5=('<h4>Stadtgewebe: Fragmentierung der Mietniveaus (neue Kennzahlen)</h4>','<h4>Stadtgewebe und Fragmentierung der Mietniveaus</h4>'),
 q=('<p>Die Frage: Ist das Stadtgewebe','<p>Ist das Stadtgewebe'),
 n=('Aus 13 499 hausnummerngenau verorteten Immobilien mit','Die Mietdichte war für 13 499 hausnummerngenau verortete Immobilien mit'),
 g=('innerhalb der Zelle – wie groß der Abstand zwischen den billigsten und den teuersten Häusern ist.','innerhalb der Zelle; der Abstand zwischen den billigsten und den teuersten Häusern.'),
 fr_=('<p><b>Erstes Ergebnis:</b> die Fragmentierung','<p>Die Fragmentierung'),
 h7=('<h4>Bewohner und Kapital: Netzwerkergebnisse</h4>','<h4>Bewohner und Kapital</h4>'),
 tk=('Historische Karten','Grundkarten'),
 fh='<h2>Verarbeitete Quellen und Literatur</h2>', fp='<p>Die Seite beruht auf einer zweiteiligen Quellenbasis.'),
}
for l,d in T.items():
    p=f'/home/claude/fs/site/{l}/index.html'; s=open(p,encoding='utf-8').read()
    def r(a,b,n=1):
        global s
        c=s.count(a); assert c==n,(l,c,a[:70]); s=s.replace(a,b)
    for k in ['h1','h2','p3','haz','h5','q','n','g','fr_','h7']: r(*d[k])
    i=s.index(d['src']); j=s.index('</p>',i)+4; s=s[:i]+s[j:]
    c=s.count(d['tk'][0]); s=s.replace(d['tk'][0],d['tk'][1]); print(l,'térkép',c)
    i=s.index(d['fh']); a=s.index('<div class="jvinfo">',i); assert a-i<60; b=s.index('</div>',a)+6; s=s[:a]+s[b:]
    a=s.index(d['fp'],i); assert a-i<120,a-i; b=s.index('</p>',a)+4; s=s[:a]+s[b:]
    open(p,'w',encoding='utf-8').write(s)
print('ok')
