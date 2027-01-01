# 281 – mely részek nem szerkeszthetők a szerkesztőben (Ipar fülek és a többi nézet), tükör
import asyncio, sys, json
from playwright.async_api import async_playwright
PORT=sys.argv[1]; NEZ=sys.argv[2].split(',')
STUB="""window.claude={use:async n=>{ if(n==='db') return {collection:()=>({onSnapshot:cb=>{cb({docs:[]});}}),doc:p=>({set:async d=>{},delete:async()=>{}})};
 if(n==='user') return {isOwner:async()=>true}; return null; }};"""
JS=r"""()=>{
 const r=document.getElementById('res'); const out=[];
 const szerk=e=>e.closest('.edsec[contenteditable=true]')||e.closest('.edh-on');
 const walk=(par,depth)=>{ [...par.childNodes].forEach(n=>{
   if(n.nodeType===3){ const t=n.textContent.trim(); if(t&&!szerk(par)) out.push({d:depth,tag:'#text',cls:'',t:t.slice(0,160)}); return; }
   if(n.nodeType!==1) return;
   if(n.matches('.edsec[contenteditable=true],.edh-on')) return;
   if(n.tagName==='DETAILS'||n.classList.contains('edblokk')){ out.push({d:depth,tag:n.tagName,cls:n.className,t:(n.querySelector(':scope>summary')?.innerText||'').slice(0,100)}); walk(n,depth+1); return; }
   if(n.tagName==='SUMMARY') return;
   const tx=(n.innerText||'').replace(/\s+/g,' ').trim();
   out.push({d:depth,tag:n.tagName,id:n.id||'',cls:(n.className||'').toString().slice(0,60),t:tx.slice(0,220),ctl:!!n.querySelector('input,select,button,textarea,canvas,svg')||n.matches('input,select,button,textarea,canvas,svg'),img:!!n.querySelector('img')});
 }); };
 walk(r,0); return out; }"""
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(channel='chrome')
    for v in NEZ:
      pg=await b.new_page(viewport={'width':1500,'height':950})
      await pg.add_init_script(script=STUB)
      await pg.route('https://cdn.jsdelivr.net/npm/dompurify@3.5.0/dist/purify.min.js', lambda r: r.fulfill(path='/tmp/dp/node_modules/dompurify/dist/purify.min.js', content_type='application/javascript'))
      await pg.goto(f'http://localhost:{PORT}/index.html#{v}',wait_until='load'); await pg.wait_for_timeout(5000)
      ok=await pg.evaluate("()=>{const b=document.getElementById('edbtn'); if(!b) return 'nincs gomb'; b.click(); return document.body.classList.contains('ed-szerk');}")
      await pg.wait_for_timeout(1200)
      res=await pg.evaluate(JS)
      print('=====',v,'szerkesztő:',ok)
      for x in res: print(json.dumps(x,ensure_ascii=False))
      await pg.close()
    await b.close()
asyncio.run(main())
