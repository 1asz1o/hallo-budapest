import sys,json
L=sys.argv[1]; p='/home/claude/fs/site/'+('index.html' if L=='hu' else L+'/index.html')
s=open(p,encoding='utf-8').read()
T=json.load(open('/home/claude/fs/215/fp_szoveg.json',encoding='utf-8'))[L]
def r(a,b,n=1):
    global s
    c=s.count(a); assert c==n,(L,c,a[:90]); s=s.replace(a,b)
# 1. állapot + betöltés
r("let IPABR='tipus'; let DBG=2, DBE=200, DBS=null;","let IPABR='tipus'; let DBG=2, DBE=200, DBS=null; let FP=null, FPS=16;")
# 2. viewIpar eleje: forró pontok = 200 m-es rács
r("function viewIpar(){\n  if(IPABR==='tengely'","function viewIpar(){\n  if(IPABR==='forro'){ IPMOD='racs'; RACS=200; }\n  if(IPABR==='tengely'")
r("  if(IPABR==='dbscan'){ await dbsLoad(); if(VIEW!=='ipartopografia') return; }","  if(IPABR==='dbscan'){ await dbsLoad(); if(VIEW!=='ipartopografia') return; }\n  if(IPABR==='forro'&&!FP){ FP=await fetch('"+('' if L=='hu' else '../')+"data/forro_pontok_200.json').then(r=>r.json()); if(VIEW!=='ipartopografia') return; cellPaint(); }")
# 3. cellPaint
r("function cellPaint(){ if(!map.getLayer('cell')) return; map.setPaintProperty('cell','fill-color', IPABR==='tengely'?",
  "function fpExpr(){ const d=FP&&FP.ev[EV]&&FP.ev[EV][FPS]; if(!d) return '#e6e6e6'; const e=['match',['id']]; const ff=new Set(d.ff); const f=d.f.filter(i=>!ff.has(i)); if(d.ff.length) e.push(d.ff,'#a50f15'); if(f.length) e.push(f,'#ef6548'); if(d.h.length) e.push(d.h,'#2c7fb8'); if(e.length===2) return '#e6e6e6'; e.push('#e6e6e6'); return e; }\nfunction cellPaint(){ if(!map.getLayer('cell')) return; map.setPaintProperty('cell','fill-color', IPABR==='forro'?fpExpr():IPABR==='tengely'?")
# 4. gomb + ágazatválasztó
r("""<button data-ipabr="dbscan" class="${IPABR==='dbscan'?'on':''}">"""+T['dbsgomb']+"""</button></div>""",
  """<button data-ipabr="dbscan" class="${IPABR==='dbscan'?'on':''}">"""+T['dbsgomb']+"""</button><button data-ipabr="forro" class="${IPABR==='forro'?'on':''}">"""+T['gomb']+"""</button></div>
    ${IPABR==='forro'&&FP?`<div class="muted" style="margin:8px 0 3px">"""+T['agazat']+"""</div><select id="fpsel" style="width:100%;font:13px Inter,sans-serif;padding:4px">${FP.agazatok.map((n,i)=>`<option value="${i}" ${FPS===i?'selected':''}>${esc(tA(n))}</option>`).join('')}</select>`:''}""")
# 5. vezérlő-magyarázat
r("<p class=\"muted\" style=\"margin:6px 0 0\">${IPABR==='dbscan'?","<p class=\"muted\" style=\"margin:6px 0 0\">${IPABR==='forro'?'"+T['ctrl']+"':IPABR==='dbscan'?")
# 6. jelmagyarázat
r("  if(IPABR==='dbscan'){ const l=document.getElementById('mleg');",
  "  if(IPABR==='forro'){ const l=document.getElementById('mleg'); const d=FP&&FP.ev[EV]&&FP.ev[EV][FPS]; l.style.display='block'; l.innerHTML=`<b>"+T['leg_cim']+"</b><div class=\"muted\" style=\"margin-bottom:3px\">${FP?esc(tA(FP.agazatok[FPS])):''} · "+T['leg_al']+" ${EV}</div><div class=\"chk\"><span class=\"sw\" style=\"background:#a50f15\"></span>"+T['l1']+"</div><div class=\"chk\"><span class=\"sw\" style=\"background:#ef6548\"></span>"+T['l2']+"</div><div class=\"chk\"><span class=\"sw\" style=\"background:#2c7fb8\"></span>"+T['l3']+"</div><div class=\"chk\"><span class=\"sw\" style=\"background:#e6e6e6\"></span>"+T['l4']+"</div>${d?`<div class=\"muted\" style=\"margin-top:4px\">"+T['l_db']+"</div>`:''}<div class=\"muted\" style=\"margin-top:4px;max-width:250px\">"+T['l_megj']+"</div>`; }\n  else if(IPABR==='dbscan'){ const l=document.getElementById('mleg');")
# 7. váltás más rácsra / utcára
r("racsBind(()=>{ if(IPABR==='dbscan') IPABR='tipus'; IPMOD='racs';","racsBind(()=>{ if(IPABR==='dbscan'||IPABR==='forro') IPABR='tipus'; IPMOD='racs';")
r("const ub=document.querySelector('#ctrl [data-ipu]'); if(ub) ub.onclick=()=>{ if(IPABR==='dbscan') IPABR='tipus';","const ub=document.querySelector('#ctrl [data-ipu]'); if(ub) ub.onclick=()=>{ if(IPABR==='dbscan'||IPABR==='forro') IPABR='tipus';")
r("  document.querySelectorAll('#ctrl [data-dbg]').forEach(b=>b.onclick=()=>{ DBG=+b.dataset.dbg; viewIpar(); });",
  "  document.querySelectorAll('#ctrl [data-dbg]').forEach(b=>b.onclick=()=>{ DBG=+b.dataset.dbg; viewIpar(); });\n  { const fs=document.getElementById('fpsel'); if(fs) fs.onchange=()=>{ FPS=+fs.value; cellPaint(); viewIpar(); }; }")
# 8. jobb oldali szöveg: a DBSCAN-ábra után
a='<img src="'+('' if L=='hu' else '../')+'img/202_abra_dbscan_1929.png" alt="'+T['dbs_alt']+'">'
r(a, a+'\n   '+T['res'])
# 9. tervlap
r(T['terv_regi'],T['terv_uj'])
open(p,'w',encoding='utf-8').write(s); print(L,'ok')
