# 262 – Háztulajdon (1933), utcanézet: az „Értelmezd (MI)” gomb az utca felugró ablakában is
# Eddig csak a cellanézetben volt meg. Az utcára ugyanazok az adatok mennek (mutatók, kerületi és városi
# medián, percentilis), az utcák között számolva. Az aiCentroid a vonalas (utca) geometriát is kezeli.
import sys
be, ki, lang = sys.argv[1], sys.argv[2], sys.argv[3]
h = open(be, encoding='utf-8').read()

def egy(a, b):
    global h
    assert h.count(a) == 1, (a[:90], h.count(a)); h = h.replace(a, b)

S = {
 'hu': dict(cim="`háztulajdon-utca: ${hazCim(p)}`", forras="`Háztulajdon 1933, utca: ${hazCim(p)}`",
            megj='A kerületi és városi érték az utcák mediánja.',
            feladat='Értelmezd ezt az utcát a háztulajdon-adatok (1933) alapján: miben tér el a kerületétől és a várostól, és mit jelezhet ez az utca társadalmi-gazdasági jellegéről?'),
 'en': dict(cim="`home-ownership street: ${hazCim(p)}`", forras="`Home ownership 1933, street: ${hazCim(p)}`",
            megj='District and city values are medians of the streets.',
            feladat="Interpret this street from the home-ownership data (1933): how does it differ from its district and from the city, and what might this indicate about the street\\'s social and economic character?"),
 'de': dict(cim="`Hauseigentum, Straße: ${hazCim(p)}`", forras="`Hauseigentum 1933, Straße: ${hazCim(p)}`",
            megj='Bezirks- und Stadtwerte sind Mediane der Straßen.',
            feladat='Deute diese Straße anhand der Hauseigentumsdaten (1933): worin unterscheidet sie sich von ihrem Bezirk und von der Stadt, und was kann das über den sozialen und wirtschaftlichen Charakter der Straße aussagen?'),
 'fr': dict(cim="`propriété immobilière, rue : ${hazCim(p)}`", forras="`Propriété immobilière 1933, rue : ${hazCim(p)}`",
            megj='Les valeurs d’arrondissement et de ville sont les médianes des rues.',
            feladat='Interprète cette rue à partir des données de propriété (1933) : en quoi diffère-t-elle de son arrondissement et de la ville, et que peut-on en déduire sur le caractère social et économique de la rue ?'),
}[lang]

# 1. a gomb az utca ablakában is
egy("(HAZMOD==='utca'?'':aiBtn()));", "aiBtn());")
# 2. az utca adatszelete
egy("if(HAZMOD!=='utca') aiSetSel('haz',",
    "if(HAZMOD==='utca') aiSetSel('hazutca'," + S['cim'] + ",aiHazUtca(+p.id,hazCim(p))," + S['forras'] + "); else aiSetSel('haz',")
# 3. feladat az utcára
egy("const feladat={haz:", "const feladat={hazutca:'" + S['feladat'] + "',haz:")
# 4. adatszelet-függvény az utcára
egy("function aiHazJel(){",
    "function aiHazUtca(id,nev){ const o=aiHazCella(id); if(o.hiba) return o; const r=Object.assign({},o); delete r.cella;"
    " return Object.assign({utca:nev, utca_azonosito:id}, r, {mutato_jelentes:Object.assign({}, r.mutato_jelentes, {megjegyzes:'" + S['megj'] + "'})}); }\n"
    "function aiHazJel(){")
# 5. középpont vonalas geometriára is
egy("function aiCentroid(f){ const r=f.geometry.type==='Polygon'?f.geometry.coordinates[0]:f.geometry.coordinates[0][0];",
    "function aiCentroid(f){ const g=f.geometry, t=g.type; const r=t==='Polygon'?g.coordinates[0]:t==='LineString'?g.coordinates:t==='MultiLineString'?g.coordinates.flat():t==='Point'?[g.coordinates]:g.coordinates[0][0];")
open(ki, 'w', encoding='utf-8').write(h); print('ok', lang, len(h))
