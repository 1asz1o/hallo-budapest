# 263 – „Értelmezd (MI)” a Háztulajdon → Változások nézet felugró ablakaiban (cella és utca),
# és ugyanezzel a kóddal a Háztulajdon 1926, 1931, 1938, 1942 nézetében is (ugyanaz a felugró ablak).
# Az adatszelet: az ablakban látható mutatók, mindegyiknél a kerület és a város azonos egységeinek
# mediánja és a városi percentilis (1938-ban kerületi adatok: csak városi összevetés).
import sys, re
be, ki, lang = sys.argv[1], sys.argv[2], sys.argv[3]
h = open(be, encoding='utf-8').read()

S = {
 'hu': dict(nev='Háztulajdon', cella='cella', utca='utca', ker='kerület',
            megj='A kerületi és városi érték az azonos egységek (cellák, utcák) mediánja.',
            hiba='A réteg még nincs betöltve.',
            valt='Értelmezd ennek a területnek (cellának vagy utcának) a háztulajdon-változásait a megadott időszakban: miben tér el a kerületétől és a várostól, és mit jelezhet ez a változás?',
            ev='Értelmezd ezt a területet (cellát, utcát vagy kerületet) a megadott év háztulajdon-adatai alapján: miben tér el a kerületétől és a várostól, és mit jelezhet ez a terület társadalmi-gazdasági jellegéről?'),
 'en': dict(nev='Home ownership', cella='cell', utca='street', ker='district',
            megj='District and city values are medians of units of the same kind (cells or streets).',
            hiba='The layer is not loaded yet.',
            valt='Interpret the changes in home ownership in this area (cell or street) over the given period: how does it differ from its district and from the city, and what might this change indicate?',
            ev='Interpret this area (cell, street or district) from the home-ownership data of the given year: how does it differ from its district and from the city, and what might this indicate about its social and economic character?'),
 'de': dict(nev='Hauseigentum', cella='Zelle', utca='Straße', ker='Bezirk',
            megj='Bezirks- und Stadtwerte sind Mediane gleichartiger Einheiten (Zellen oder Straßen).',
            hiba='Die Ebene ist noch nicht geladen.',
            valt='Deute die Veränderungen des Hauseigentums in diesem Gebiet (Zelle oder Straße) im angegebenen Zeitraum: worin unterscheidet es sich von seinem Bezirk und von der Stadt, und was kann diese Veränderung bedeuten?',
            ev='Deute dieses Gebiet (Zelle, Straße oder Bezirk) anhand der Hauseigentumsdaten des angegebenen Jahres: worin unterscheidet es sich von seinem Bezirk und von der Stadt, und was kann das über seinen sozialen und wirtschaftlichen Charakter aussagen?'),
 'fr': dict(nev='Propriété immobilière', cella='cellule', utca='rue', ker='arrondissement',
            megj='Les valeurs d’arrondissement et de ville sont les médianes des unités de même type (cellules ou rues).',
            hiba='La couche n’est pas encore chargée.',
            valt='Interprète les changements de propriété dans cette zone (cellule ou rue) sur la période indiquée : en quoi diffère-t-elle de son arrondissement et de la ville, et que peut indiquer ce changement ?',
            ev='Interprète cette zone (cellule, rue ou arrondissement) à partir des données de propriété de l’année indiquée : en quoi diffère-t-elle de son arrondissement et de la ville, et que peut-on en déduire sur son caractère social et économique ?'),
}[lang]

def egy(a, b):
    global h
    assert h.count(a) == 1, (a[:90], h.count(a)); h = h.replace(a, b)

VEG = "); document.getElementById('win').style.right='calc(var(--rw) + 16px)'; return; }"
def ag(start, sel):
    """az ág openWin-jének végére a gomb, utána az adatszelet"""
    global h
    i = h.find(start); assert i >= 0 and h.count(start) == 1, start
    j = h.find(VEG, i); assert j > i
    h = h[:j] + "+aiBtn()); " + sel + "; document.getElementById('win').style.right='calc(var(--rw) + 16px)'; return; }" + h[j + len(VEG):]

ag("if(VIEW==='haztulajdon'&&HAZEV==='1938'){ openWin(",
   "aiH42Sel('hazev',p,[['1938',H38M]],'1938')")
ag("if((VIEW==='haztulajdon'&&HAZEV==='1926')||(VIEW==='ingatlan-valtozasok'&&h42m==='v26')){ openWin(",
   "aiH42Sel(VIEW==='ingatlan-valtozasok'?'hazvalt':'hazev',p,[['1926',H26M]],VIEW==='ingatlan-valtozasok'?'1926 → 1933':'1926')")
ag("if((VIEW==='haztulajdon'&&HAZEV==='1931')||(VIEW==='ingatlan-valtozasok'&&h42m==='v31')){ openWin(",
   "aiH42Sel(VIEW==='ingatlan-valtozasok'?'hazvalt':'hazev',p,[['1931',H31M]],VIEW==='ingatlan-valtozasok'?'1931 → 1933':'1931')")
egy(");\n    document.getElementById('win').style.right='calc(var(--rw) + 16px)'; };\n  map.on('click','h42',h42Klikk);",
    "+aiBtn());\n    aiH42Sel(VIEW==='ingatlan-valtozasok'?'hazvalt':'hazev',p,[['1942',H42M],['1933 → 1942',Object.fromEntries(Object.entries(VALTM).filter(([k])=>k!=='uj'))]],VIEW==='ingatlan-valtozasok'?'1933 → 1942':'1942');\n"
    "    document.getElementById('win').style.right='calc(var(--rw) + 16px)'; };\n  map.on('click','h42',h42Klikk);")

# feladatok
egy("const feladat={hazutca:", "const feladat={hazvalt:'" + S['valt'] + "',hazev:'" + S['ev'] + "',hazutca:")

# adatszelet
egy("function aiHazJel(){",
    "function aiH42Sel(kind,p,cs,ido){ const cim=p.k38?p.k38+' " + S['ker'] + "':hazCim(p); aiSetSel(kind,`" + S['nev'] + " ${ido}: ${cim}`,aiH42(p,cs,ido,cim),`" + S['nev'] + " ${ido}, ${cim}`); }\n"
    "function aiH42(p,cs,ido,cim){ if(!H42||!H42.features) return {hiba:'" + S['hiba'] + "'}; const k38=H42R==='38ker';\n"
    "  if(!k38&&!H42._ker){ H42.features.forEach(g=>{ try{ const [x,y]=aiCentroid(g); g.properties._ker=aiKer(x,y); }catch(e){} }); H42._ker=true; }\n"
    "  const f=H42.features.find(g=>k38?g.properties.k38===p.k38:String(g.properties.id)===String(p.id)); const ker=k38?null:(f?f.properties._ker:null);\n"
    "  const out={egyseg:k38?'" + S['ker'] + "':(HAZMOD==='utca'?'" + S['utca'] + "':'" + S['cella'] + "'), nev:cim, idoszak:ido, ingatlanok:aiHazNum(p,'n'), kerulet:ker, mutatok:{}};\n"
    "  cs.forEach(([cimke,M])=>{ const g={}; Object.keys(M).forEach(k=>{ const v=aiHazNum(p,k); if(v==null) return;\n"
    "    const all=H42.features.map(x=>aiHazNum(x.properties,k)).filter(x=>x!=null); const kk=k38?[]:H42.features.filter(x=>x.properties._ker===ker).map(x=>aiHazNum(x.properties,k));\n"
    "    g[M[k].nev]={ertek:aiR(v,2), kerulet_median:k38?null:(aiStat(kk)?.median??null), varosi_median:aiStat(all)?.median??null, percentilis_a_varosban:Math.round(100*all.filter(a=>a<=v).length/all.length)}; });\n"
    "    out.mutatok[cimke]=g; });\n"
    "  out.megjegyzes='" + S['megj'] + "'; return out; }\n"
    "function aiHazJel(){")
open(ki, 'w', encoding='utf-8').write(h); print('ok', lang, len(h))
