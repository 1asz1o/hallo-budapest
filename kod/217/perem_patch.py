import sys,re
sys.path.insert(0,'/home/claude/fs/217'); from perem_szoveg import S
L=sys.argv[1]; T=S[L]; pre='' if L=='hu' else '../'
p='/home/claude/fs/site/'+('index.html' if L=='hu' else L+'/index.html'); s=open(p,encoding='utf-8').read()
def r(a,b,n=1):
    global s
    c=s.count(a); assert c==n,(L,c,a[:90]); s=s.replace(a,b)
# state
r("let FP=null, FPS=14;","let FP=null, FPS=14; let PERM=null, permOn=false; try{ permOn=localStorage.getItem('hb-perem')==='1'; }catch(e){}")
# layer loader + paint
js='''
async function permLoad(){
  if(map.getSource('perem')) return;
  PERM=await fetch('%sdata/peremvarosok_1931_200.json').then(r=>r.json());
  map.addSource('perem',{type:'geojson',data:PERM});
  map.addLayer({id:'perem',type:'fill',source:'perem',layout:{visibility:'none'},paint:{'fill-color':'#ccc','fill-opacity':.85,'fill-outline-color':'#555'}});
  map.on('click','perem',e=>{ if(VIEW==='ipartopografia') permInfo(e.features[0]); });
  map.on('mouseenter','perem',()=>{ map.getCanvas().style.cursor='pointer'; }); map.on('mouseleave','perem',()=>{ map.getCanvas().style.cursor=''; });
}
function permPaint(){ if(!map.getLayer('perem')) return; let e;
  if(IPABR==='forro'&&PERM){ const d=PERM.forro[FPS]; e=['match',['id']]; if(d){ const ff=new Set(d.ff); const f=d.f.filter(i=>!ff.has(i)); if(d.ff.length) e.push(d.ff,'#a50f15'); if(f.length) e.push(f,'#ef6548'); if(d.h.length) e.push(d.h,'#2c7fb8'); } if(e.length===2) e='#e6e6e6'; else e.push('#e6e6e6'); }
  else e=['match',['get','tipus'],1,TIPUS[0].szin,2,TIPUS[1].szin,3,TIPUS[2].szin,4,TIPUS[3].szin,5,TIPUS[4].szin,TIPUS[5].szin];
  map.setPaintProperty('perem','fill-color',e); }
function permInfo(f){ const p=f.properties, pr=typeof p.profil==='string'?JSON.parse(p.profil):p.profil; const n=p.tetelek;
  const rows=Object.entries(pr).sort((a,b)=>b[1]-a[1]).map(([k,v])=>`<div class="bar"><span style="width:200px">${esc(tA(k))}</span><span>${v} (${Math.round(100*v/n)}%%)</span></div>`).join('');
  openWin(esc(p.telepules),'%s',`<div class="bar"><span style="width:200px">%s</span><span>${esc(TIPUS[p.tipus-1].nev)}</span></div><div class="bar"><span style="width:200px">%s</span><span>${n}</span></div><h4 style="margin:8px 0 4px">%s</h4>${rows}`); }
'''%(pre,T['win'],T['typ'],T['tet'],T['prof'])
r("async function c41Load(){", js+"async function c41Load(){")
# cellPaint hook: also repaint perem
r("function cellPaint(){ if(!map.getLayer('cell')) return;","function cellPaint(){ permPaint(); if(!map.getLayer('cell')) return;")
# checkbox
a="""<div class="sect"><h3>"""
i=s.index('id="c41chk"'); j=s.index('</div>',i)
s=s[:j]+'<label class="chk" style="margin-top:6px"><input type="checkbox" id="permchk" ${permOn?\'checked\':\'\'}> '+T['chk']+'</label><p class="muted" style="margin:4px 0 0">'+T['chkm']+'</p>'+s[j:]
# load + bind after c41 handling
r("  await c41Load(); if(VIEW!=='ipartopografia') return; setVis(['c41'],c41on);","  await c41Load(); if(VIEW!=='ipartopografia') return; setVis(['c41'],c41on);\n  await permLoad(); if(VIEW!=='ipartopografia') return; permPaint(); setVis(['perem'],permOn);\n  { const pc=document.getElementById('permchk'); if(pc) pc.onchange=()=>{ permOn=pc.checked; try{ localStorage.setItem('hb-perem',permOn?'1':'0'); }catch(e){} setVis(['perem'],permOn); }; }")
# res text after forró pontok download paragraph: insert before the ">Rács nélküli sűrűségalapú" image? put after the forro section's last <p class="muted"> line
k=s.index('forro_pontok_200.json'); k=s.index('</p>',k)+4
s=s[:k]+'\n   '+T['res'].replace("${'DATA'}","${'"+pre+"data/'}")+s[k:]
# sources
r(T['num7'][0],T['num7'][1])
s=s.replace('<div class="src">'+T['num7'][1], T['src']+'<div class="src">'+T['num7'][1],1)
assert T['src'][:40] in s
open(p,'w',encoding='utf-8').write(s); print(L,'ok')
