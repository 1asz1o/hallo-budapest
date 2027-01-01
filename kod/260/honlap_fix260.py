# 260 – szerkesztő: a beágyazott (data:) ábrák ne kerüljenek a mentésbe
# A mentés nézetenként egy adatbázis-bejegyzés (legfeljebb 256 KiB). A szakasz eredeti (o) és új (uj) HTML-je
# eddig az ábrákat base64-ben kétszer is tartalmazta, ezért a képes szakaszok mentése elbukott.
# Javítás: mentéskor az ábrák helyére rövid jel kerül (data:,edimg-<kulcs>), betöltéskor a jel helyére
# az oldalban lévő eredeti ábra. Méretkorlát-ellenőrzés mentés előtt; sikertelen mentésnél helyi tartalék
# (localStorage), amelyet a következő betöltéskor a tulajdonos oldala automatikusan elment.
import sys, re
be, ki = sys.argv[1], sys.argv[2]
h = open(be, encoding='utf-8').read()

def egy(regi, uj):
    global h
    assert h.count(regi) == 1, (regi[:80], h.count(regi))
    h = h.replace(regi, uj)

# 1. segédfüggvények a relUrl után (a nyelvi oldalakon a csere értéke '../')
m = re.search(r"const relUrl=h=>String\(h\)\.replace\(/https\?:.*?gi,'(?:\.\./)?'\);", h)
assert m and len(re.findall(r"const relUrl=h=>", h)) == 1
SEG = (" /* 260: beágyazott ábrák jellel a mentésben */ const EDIMG={};"
    " const edH=s=>{ let a=5381,b=52711; for(let i=0;i<s.length;i++){ const c=s.charCodeAt(i); a=((a<<5)+a+c)|0; b=((b<<5)+b^c)|0; } return (a>>>0).toString(36)+(b>>>0).toString(36)+s.length.toString(36); };"
    " const edKi=x=>String(x||'').replace(/data:image\\/[a-z0-9.+-]+;base64,[A-Za-z0-9+\\/=]+/gi,u=>{ const k=edH(u); EDIMG[k]=u; return 'data:,edimg-'+k; });"
    " const edBe=x=>String(x||'').replace(/data:,edimg-([a-z0-9]+)/g,(m,k)=>EDIMG[k]||m);"
    " const edRegisztral=()=>{ document.querySelectorAll('img[src^=\"data:image\"]').forEach(im=>edKi(im.getAttribute('src'))); };"
    " const edTartKulcs=k=>'hb_edmentes_'+k;")
h = h[:m.end()] + SEG + h[m.end():]

# 2. betöltés: összevetés jellel, visszaírás ábrával
egy("const b=bl.find(x=>x.k===r.k&&!x.done&&(kesz(x,r.id)||ihtml(x.n)===r.o)); if(!b) return; b.done=1;",
    "const b=bl.find(x=>x.k===r.k&&!x.done&&(kesz(x,r.id)||edKi(ihtml(x.n))===edKi(r.o))); if(!b) return; b.done=1;")
egy("w.innerHTML=tiszta(r.uj||''); w.querySelectorAll('img')",
    "w.innerHTML=tiszta(edBe(r.uj||'')); w.querySelectorAll('a[href]').forEach(a=>{ if(!/^#/.test(a.getAttribute('href'))){ a.target='_blank'; a.rel='noopener'; } }); w.querySelectorAll('img')")
egy("b.h.dataset.edh='1'; b.h.innerHTML=tiszta(r.hu); } }",
    "b.h.dataset.edh='1'; b.h.innerHTML=tiszta(edBe(r.hu)); } }")
egy("function alkalmaz(){ if(EDIT) return; const o=OVR[kulcs(nezet())]; if(!o) return;",
    "function alkalmaz(){ if(EDIT) return; edRegisztral(); const o=OVR[kulcs(nezet())]; if(!o) return;")

# 3. mentés: jel az ábrák helyén, méret-ellenőrzés, helyi tartalék
egy("const r={id,k:b.k,o:b.o,uj:tiszta(b.w.innerHTML)};",
    "const r={id,k:b.k,o:edKi(b.o),uj:edKi(tiszta(b.w.innerHTML))};")
egy("if(b.h&&(chH||typeof elozo.hu==='string')) r.hu=hu===''?'':tiszta(b.h.innerHTML);",
    "if(b.h&&(chH||typeof elozo.hu==='string')) r.hu=hu===''?'':edKi(tiszta(b.h.innerHTML));")
egy("const doc={lang:L,nezet:EDIT.v,v:regi.v||[],s:[...m.values()],sz:(szUj!==undefined?szUj:(regi.sz||null)),ido:new Date().toISOString()};\n"
    "  try{ await DB.doc('panelszoveg/'+k).set(doc); OVR[k]=doc; zar(); toast(S.saved); }\n"
    "  catch(e){ toast(S.fail+(e&&e.message||e)); }",
    "const doc={lang:L,nezet:EDIT.v,v:regi.v||[],s:[...m.values()].map(edJel),sz:(szUj!==undefined?szUj:(regi.sz||null)),ido:new Date().toISOString()};\n"
    "  const meret=new Blob([JSON.stringify(doc)]).size;\n"
    "  if(meret>250000){ edTartalek(k,doc); return toast(S.fail+({hu:'túl nagy ('+Math.round(meret/1024)+' KB, legfeljebb 250 KB). A változtatások a böngészőben megmaradtak, a szerkesztés nyitva marad.',en:'too large ('+Math.round(meret/1024)+' KB, max 250 KB). Your changes are kept in this browser; editing stays open.',de:'zu groß ('+Math.round(meret/1024)+' KB, höchstens 250 KB). Die Änderungen bleiben im Browser erhalten.',fr:'trop volumineux ('+Math.round(meret/1024)+' Ko, max. 250 Ko). Les modifications restent dans le navigateur.'}[L]||'')); }\n"
    "  try{ await DB.doc('panelszoveg/'+k).set(doc); OVR[k]=doc; try{ localStorage.removeItem(edTartKulcs(k)); }catch(e2){} zar(); toast(S.saved); }\n"
    "  catch(e){ edTartalek(k,doc); toast(S.fail+(e&&e.message||e)); }")
egy("function toast(t){",
    "function edJel(r){ const x=Object.assign({},r); x.o=edKi(r.o); x.uj=edKi(r.uj); if(typeof r.hu==='string') x.hu=edKi(r.hu); return x; }\n"
    "function edTartalek(k,doc){ try{ localStorage.setItem(edTartKulcs(k),JSON.stringify(doc)); }catch(e){} }\n"
    "async function edTartalekMent(){ if(!DB) return; let kk=[]; try{ kk=Object.keys(localStorage).filter(x=>x.indexOf('hb_edmentes_')===0); }catch(e){ return; }\n"
    "  for(const lk of kk){ let d=null; try{ d=JSON.parse(localStorage.getItem(lk)); }catch(e){} if(!d||!d.lang||!d.nezet){ try{ localStorage.removeItem(lk); }catch(e){} continue; }\n"
    "    const k=lk.slice(12), regi=OVR[k]||{}; if(regi.ido&&d.ido&&regi.ido>d.ido){ try{ localStorage.removeItem(lk); }catch(e){} continue; }\n"
    "    const m=new Map((regi.s||[]).map(r=>[r.id,r])); (d.s||[]).forEach(r=>m.set(r.id,r));\n"
    "    const uj=Object.assign({},regi,d,{s:[...m.values()].map(edJel),ido:new Date().toISOString()});\n"
    "    if(new Blob([JSON.stringify(uj)]).size>250000) continue;\n"
    "    try{ await DB.doc('panelszoveg/'+k).set(uj); localStorage.removeItem(lk); toast(S.saved+' ('+d.nezet+')'); }catch(e){} } }\n"
    "function toast(t){")
# 4. a tulajdonos oldala betöltéskor elmenti a korábban elakadt mentést
egy("if(u&&u.isOwner&&await u.isOwner()) document.body.classList.add('ed-owner');",
    "if(u&&u.isOwner&&await u.isOwner()){ document.body.classList.add('ed-owner'); setTimeout(()=>{ edTartalekMent(); },4000); }")
open(ki, 'w', encoding='utf-8').write(h)
print('ok', be, '->', ki, len(h))
