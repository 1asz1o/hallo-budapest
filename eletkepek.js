/* Halló, Budapest! – Életképek: Fortepan-fotók, amelyeken a telefonkönyvek egy-egy előfizetőjének üzlete, műhelye látszik.
   Adat: data/eletkepek.json · képek: img/eletkepek/ (FORTEPAN / adományozó, CC BY-SA 3.0)
   A nézet a #eletkepek címen nyílik: a térkép felett adatkártya-mozaik, kattintásra nagyított adatlap beépített Fortepan-böngészővel. */
(function(){
  const L=(document.documentElement.lang||'hu').slice(0,2);
  const T=(L==='hu'?{
    menu:'Életképek',menuf:'Életképek (Fortepan)',menuk:'üzletek, műhelyek a Fortepan fotóin',
    bev:'Fortepan-fotók, amelyeken a telefonkönyvek egy-egy előfizetőjének saját üzlete vagy műhelye látszik: a felirat neve és címe egyezik a telefonkönyvi bejegyzéssel. Kattints egy kártyára a teljes adatlaphoz.',
    temak:'Témák',mind:'mind',lista:'Jelenetek',becsuk:'Mozaik elrejtése',kinyit:'Mozaik megjelenítése',
    fotozva:'Fotó',cim:'Cím',felirat:'A Fortepan felirata',cimkek:'Kulcsszavak',szemely:'Telefonkönyvi bejegyzések',
    itt:'ezen a címen',haz:'Telefon-előfizetők a házban',fo:'előfizető',bong:'Fortepan-böngésző: fotók ugyanerről a helyről és a környékről (200 m-en belül, 1950-ig)',
    nincsk:'A környékről nincs több 1950 előtti fotó.',ugyanitt:'ugyanez a ház',megnyit:'Megnyitás a Fortepanon',
    jog:'Fotó: FORTEPAN / ',lic:'CC BY-SA 3.0',vissza:'Vissza a fő fotóhoz',elozo:'Előző',kov:'Következő',bezar:'Bezárás',
    megj:'A kapcsolás gépi: a fotófelirat nevét és címét vetettük össze a telefonkönyvekkel. Ugyanaz a név két forrásban – feltevés, nem bizonyíték.',
    m:'m',fulj:'Életképek',fuls:'Szereplők',kereso:'Keresés név, foglalkozás, cím szerint',idoszak:'Telefonkönyvekben',tl:'Telefonkönyvi bejegyzések',mas:'Más források (névegyezés alapján)',fotok:'Fotók a házról (Fortepan)',nincsf:'nincs',
    film:'film',lejatsz:'Mozgókép lejátszása',ujra:'Újra',mi:'A mozgás MI-rekonstrukció (Kling); az utolsó képkocka az eredeti Fortepan-fotó.',
    megj2:'Az adatlap gépi összeállítás: telefonkönyvek, háztulajdonosi címtárak (1926–1942), az 1921-es cégmutató és közjegyzői okiratok névegyezései, valamint a Fortepan címkapcsolatai. Ugyanaz a név több forrásban – feltevés, nem bizonyíték; a „Más források” sorai más, azonos nevű személyre is vonatkozhatnak.'}:{
    menu:'Street life',menuf:'Street life (Fortepan)',menuk:'shops and workshops in Fortepan photos',
    bev:'Fortepan photos showing the shop or workshop of a telephone subscriber: the name and address in the caption match the phonebook entry. Click a card for the full record.',
    temak:'Themes',mind:'all',lista:'Scenes',becsuk:'Hide mosaic',kinyit:'Show mosaic',
    fotozva:'Photo',cim:'Address',felirat:'Fortepan caption',cimkek:'Keywords',szemely:'Phonebook entries',
    itt:'at this address',haz:'Telephone subscribers in this building',fo:'subscribers',bong:'Fortepan browser: photos of the same place and its surroundings (within 200 m, up to 1950)',
    nincsk:'No further photos before 1950 nearby.',ugyanitt:'same building',megnyit:'Open on Fortepan',
    jog:'Photo: FORTEPAN / ',lic:'CC BY-SA 3.0',vissza:'Back to the main photo',elozo:'Previous',kov:'Next',bezar:'Close',
    megj:'The linking is automatic: caption name and address were matched with the phonebooks. The same name in two sources is a hypothesis, not proof.',
    m:'m',fulj:'Street life',fuls:'People',kereso:'Search by name, trade, address',idoszak:'In phonebooks',tl:'Phonebook entries',mas:'Other sources (by name match)',fotok:'Photos of the building (Fortepan)',nincsf:'none',
    film:'film',lejatsz:'Play moving image',ujra:'Replay',mi:'The motion is an AI reconstruction (Kling); the last frame is the original Fortepan photo.',
    megj2:'This data sheet is compiled automatically from the phonebooks, house-owner directories (1926–1942), the 1921 company index, notarial deeds (all matched by name) and Fortepan address links. The same name in several sources is a hypothesis, not proof; rows under Other sources may refer to a namesake.'});
  if(typeof viewVaros!=='function'||typeof base!=='function') return;
  const ROOT=/\/(en|fr|de)\/[^\/]*$/.test(location.pathname)?'../':'';
  const FPL=L==='hu'?'hu':'en';
  const e=s=>String(s??'').replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
  let VID={}, VBE=false, D=null, P=null, TEMA='', NYIT=true, AKT=-1, LISTA=[], MOD='j', Q='';
  try{ MOD=localStorage.getItem('hb-elk-mod')||'j'; }catch(_){}
  try{ NYIT=localStorage.getItem('hb-elk-mozaik')!=='0'; }catch(_){}

  /* stílus */
  const st=document.createElement('style'); st.textContent=`
  #elk{position:fixed;top:0;left:var(--lw);right:0;height:min(58vh,560px);z-index:4;display:none;flex-direction:column;background:linear-gradient(#0b1424f2,#0b1424e6);border-bottom:1px solid #3a4a68;box-shadow:0 10px 30px rgba(0,0,0,.45)}
  #elk header{display:flex;align-items:center;gap:12px;padding:10px 16px 6px;color:#e6edf7}
  #elk header h2{margin:0;font:600 18px/1.2 'Playfair Display',Georgia,serif;color:#ffd68c}
  #elk header .muted{font-size:12px;opacity:.7;flex:1}
  #elk header button{background:#1d2a44;color:#e6edf7;border:1px solid #3a4a68;border-radius:8px;padding:5px 10px;cursor:pointer;font:inherit;font-size:12px}
  #elk .mz{flex:1;overflow:auto;padding:4px 16px 16px;display:grid;grid-template-columns:repeat(auto-fill,minmax(190px,1fr));grid-auto-rows:max-content;gap:12px;align-content:start}
  #elk .kt{background:#101b30;border:1px solid #2b3a57;border-radius:10px;overflow:hidden;cursor:pointer;color:#e6edf7;text-align:left;padding:0;font:inherit;display:flex;flex-direction:column;transition:transform .15s,border-color .15s}
  #elk .kt:hover,#elk .kt:focus-visible{transform:translateY(-2px);border-color:#ffd68c;outline:none}
  #elk .kt .im{position:relative;overflow:hidden;aspect-ratio:4/3;background:#1a2640 center/cover no-repeat}
  #elk .kt .ev{position:absolute;left:8px;top:8px;background:#0b1424d9;color:#ffd68c;border-radius:6px;padding:1px 7px;font-size:12px;font-weight:600}
  #elk .kt .tx{padding:8px 10px 10px}
  #elk .kt b{display:block;font-size:14px}
  #elk .kt span{display:block;font-size:12px;opacity:.75}
  #elk .kt .tm{font-size:11px;color:#9fd3c7;opacity:1;margin-top:3px}
  #elkbtn{position:fixed;top:10px;left:calc(var(--lw) + 12px);z-index:4;display:none;background:#101b30;color:#ffd68c;border:1px solid #3a4a68;border-radius:8px;padding:6px 12px;cursor:pointer;font:inherit;font-size:13px}
  #elkm{position:fixed;inset:0;z-index:60;background:rgba(5,9,18,.86);display:none;align-items:center;justify-content:center;padding:2vh 2vw}
  #elkm .lap{background:#f6f3ec;color:#2b2620;border-radius:12px;width:min(1240px,100%);height:min(96vh,880px);display:grid;grid-template-columns:minmax(0,1.35fr) minmax(0,1fr);grid-template-rows:minmax(0,1fr);overflow:hidden;box-shadow:0 20px 60px rgba(0,0,0,.6)}
  #elkm .kep{background:#111;display:flex;flex-direction:column;min-height:0;overflow:hidden}
  #elkm .kep .fo{flex:1;min-height:0;display:flex;align-items:center;justify-content:center;padding:10px}
  #elkm .kep .fo img{max-width:100%;max-height:100%;object-fit:contain;display:block}
  #elkm .kep .ph{display:flex;align-items:center;justify-content:center;width:100%;aspect-ratio:4/3;max-height:calc(96vh - 190px);border:1px solid #ffd68c;color:#ffd68c;border-radius:6px;text-decoration:none;font-size:15px}
  #elkm .kep .kr{color:#cfc8b8;font-size:12px;padding:4px 12px 8px}
  #elkm .kep .kr a{color:#ffd68c}
  #elkm .sav{display:flex;gap:6px;overflow-x:auto;padding:8px 10px;background:#1a1a1a;scroll-snap-type:x mandatory}
  #elkm .sav button{flex:none;width:92px;border:2px solid transparent;border-radius:5px;padding:0;background:#222;cursor:pointer;color:#ddd;font:inherit;font-size:10.5px;scroll-snap-align:start}
  #elkm .sav button.on{border-color:#ffd68c}
  #elkm .sav img,#elkm .sav .p{width:100%;aspect-ratio:4/3;object-fit:cover;display:block;border-radius:3px 3px 0 0}
  #elkm .sav .p{display:flex;align-items:center;justify-content:center;background:#2a2a2a;color:#ffd68c;font-size:10px}
  #elkm .adat{overflow:auto;min-height:0;padding:18px 22px 22px;font-size:14px;line-height:1.5}
  #elkm .adat h2{margin:0 0 2px;font:600 24px/1.15 'Playfair Display',Georgia,serif}
  #elkm .adat .al{color:#6b6358;margin-bottom:12px}
  #elkm .adat h4{margin:16px 0 6px;font-size:12px;letter-spacing:.06em;text-transform:uppercase;color:#7a6a52}
  #elkm .adat table{border-collapse:collapse;width:100%;font-size:13px}
  #elkm .adat td{border-bottom:1px solid #e2dccf;padding:4px 6px;vertical-align:top}
  #elkm .adat td.y{white-space:nowrap;font-weight:600;width:3.5em}
  #elkm .adat tr.itt td{background:#fbefd5}
  #elkm .adat .tg{display:inline-block;font-size:11px;padding:1px 7px;border-radius:9px;margin:0 4px 4px 0;background:#e9e3d4}
  #elkm .adat details{border-bottom:1px solid #e2dccf;padding:3px 0}
  #elkm .adat summary{cursor:pointer;font-weight:600}
  #elkm .adat .ls{font-size:12.5px;max-height:150px;overflow:auto;padding:2px 0 6px}
  #elkm .nav{position:absolute;top:50%;transform:translateY(-50%);background:#101b30cc;color:#fff;border:1px solid #3a4a68;border-radius:50%;width:44px;height:44px;cursor:pointer;font-size:20px}
  #elkm .x{position:absolute;top:14px;right:18px;background:#101b30;color:#fff;border:1px solid #3a4a68;border-radius:8px;padding:6px 12px;cursor:pointer;font:inherit}
  #elk .im .spr{position:absolute;left:0;right:0;top:50%;transform:translateY(-50%);aspect-ratio:1;background-size:400% 400%;background-repeat:no-repeat}
  #elkm .fo .big{width:min(100%,calc(96vh - 200px));aspect-ratio:1;background-size:400% 400%;background-repeat:no-repeat}
  #elkm .sav .spr{width:100%;aspect-ratio:4/3;background-size:400% 400%;background-repeat:no-repeat;background-color:#111}
  #elkm .megj{font-size:12px;color:#7a7266;margin-top:14px}
  @media(max-width:900px){#elkm .lap{grid-template-columns:minmax(0,1fr);grid-template-rows:auto auto;height:auto;max-height:96vh;overflow:auto}#elkm .kep .fo img{max-height:50vh}}
  `; document.head.appendChild(st);
  /* kísérőszöveg: a Kravár-lap tipográfiája (Poiret One címek, Josefin Sans szöveg, jáde alap, sárgaréz vonalak) */
  const st2=document.createElement('style'); st2.id='elk-kravar'; st2.textContent=`
  @font-face{font-family:'HB Poiret';font-style:normal;font-weight:400;font-display:swap;src:url(${ROOT}fonts/poiret-ext.woff2) format('woff2');unicode-range:U+0100-02BA, U+02BD-02C5, U+02C7-02CC, U+02CE-02D7, U+02DD-02FF, U+0304, U+0308, U+0329, U+1D00-1DBF, U+1E00-1E9F, U+1EF2-1EFF, U+2020, U+20A0-20AB, U+20AD-20C4, U+2113, U+2C60-2C7F, U+A720-A7FF}
  @font-face{font-family:'HB Poiret';font-style:normal;font-weight:400;font-display:swap;src:url(${ROOT}fonts/poiret.woff2) format('woff2');unicode-range:U+0000-00FF, U+0131, U+0152-0153, U+02BB-02BC, U+02C6, U+02DA, U+02DC, U+0304, U+0308, U+0329, U+2000-206F, U+20AC, U+2122, U+2191, U+2193, U+2212, U+2215, U+FEFF, U+FFFD}
  @font-face{font-family:'HB Josefin';font-style:normal;font-weight:300 700;font-display:swap;src:url(${ROOT}fonts/josefin-ext.woff2) format('woff2');unicode-range:U+0100-02BA, U+02BD-02C5, U+02C7-02CC, U+02CE-02D7, U+02DD-02FF, U+0304, U+0308, U+0329, U+1D00-1DBF, U+1E00-1E9F, U+1EF2-1EFF, U+2020, U+20A0-20AB, U+20AD-20C4, U+2113, U+2C60-2C7F, U+A720-A7FF}
  @font-face{font-family:'HB Josefin';font-style:normal;font-weight:300 700;font-display:swap;src:url(${ROOT}fonts/josefin.woff2) format('woff2');unicode-range:U+0000-00FF, U+0131, U+0152-0153, U+02BB-02BC, U+02C6, U+02DA, U+02DC, U+0304, U+0308, U+0329, U+2000-206F, U+20AC, U+2122, U+2191, U+2193, U+2212, U+2215, U+FEFF, U+FFFD}
  #elkm .lap{background:#0c1f1c;color:#ece6d8;border-radius:4px;box-shadow:0 0 0 1px #c9a55a66,0 0 0 7px #0b1513,0 0 0 8px #c9a55a40,0 24px 70px rgba(0,0,0,.7)}
  #elkm .kep{background:#0b1513}
  #elkm .kep .kr{font:300 12.5px/1.45 'HB Josefin',system-ui,sans-serif;color:#a9a18e}
  #elkm .kep .kr a,#elkm .adat a{color:#d8bd7b}
  #elkm .sav{background:#0b1513;border-top:1px solid #c9a55a40}
  #elkm .sav button{font-family:'HB Josefin',system-ui,sans-serif;background:#10292a;color:#c8c0ad}
  #elkm .sav button.on{border-color:#c9a55a}
  #elkm .adat{background:#0c1f1c;color:#ece6d8;font:300 16px/1.6 'HB Josefin',system-ui,sans-serif;padding:26px 30px 30px}
  #elkm .adat h2{font:400 clamp(28px,2.6vw,38px)/1.08 'HB Poiret',Georgia,serif;color:#ece6d8;text-wrap:balance;margin:0 0 10px;padding-bottom:12px;border-bottom:1px solid #c9a55a}
  #elkm .adat .al{color:#c8c0ad;font-size:14.5px;letter-spacing:.02em;margin-bottom:18px}
  #elkm .adat h4{font:400 22px/1.2 'HB Poiret',Georgia,serif;text-transform:none;letter-spacing:0;color:#e2c47e;margin:24px 0 8px}
  #elkm .adat table{display:block;position:relative;font-size:15px;border:0}
  #elkm .adat table::before{content:"";position:absolute;left:4.55em;top:8px;bottom:8px;width:1px;background:#c9a55a}
  #elkm .adat tbody{display:block}
  #elkm .adat tr{display:grid;grid-template-columns:3.6em minmax(0,1fr);gap:1.6em;padding:6px 0;position:relative}
  #elkm .adat tr::after{content:"";position:absolute;left:4.3em;top:13px;width:9px;height:9px;border-radius:50%;background:#0c1f1c;border:2px solid #c9a55a;box-sizing:border-box}
  #elkm .adat td{border:0;padding:0}
  #elkm .adat td.y{font:400 20px/1.2 'HB Poiret',Georgia,serif;text-align:right;width:auto;color:#ece6d8}
  #elkm .adat tr.itt td{background:none;color:#e2c47e}
  #elkm .adat tr.itt::after{background:#c9a55a}
  #elkm .adat tr.itt small{color:#c9a55a}
  #elkm .adat .tg{background:none;border:1px solid #c9a55a66;border-radius:0;color:#d8cfba;font-size:12.5px;padding:2px 9px}
  #elkm .adat details{border-bottom:1px solid #24413b;padding:5px 0}
  #elkm .adat summary{font-weight:400;color:#ece6d8}
  #elkm .adat summary::marker{color:#c9a55a}
  #elkm .adat .ls{font-size:13.5px;color:#c8c0ad}
  #elkm .megj{font-size:13px;color:#a9b2ab;border-top:1px solid #c9a55a66;padding-top:12px;margin-top:22px}
  #elkm .x{background:#0b1513;border-color:#c9a55a;color:#ece6d8;font-family:'HB Josefin',system-ui,sans-serif}
  #elkm .nav{background:#0b1513cc;border-color:#c9a55a;color:#e2c47e}

  #elk .kt .vb{position:absolute;right:8px;bottom:8px;z-index:2;background:#0b1513e0;color:#e2c47e;border:1px solid #c9a55a;border-radius:3px;padding:1px 7px;font-size:11.5px;letter-spacing:.03em}
  #elkm .vw{position:relative;width:100%;height:100%;display:flex;align-items:center;justify-content:center;min-height:0}
  #elkm .vw img,#elkm .vw video{max-width:100%;max-height:100%;object-fit:contain;display:block}
  #elkm .vplay{position:absolute;right:12px;bottom:12px;width:58px;height:58px;border-radius:50%;border:1.5px solid #c9a55a;background:#0b1513b8;color:#e2c47e;font-size:22px;line-height:1;cursor:pointer;box-shadow:0 0 0 4px #c9a55a26,0 6px 20px #000a;transition:transform .15s,background .15s;display:flex;align-items:center;justify-content:center}
  #elkm .vplay span{transform:translateX(3px)}
  #elkm .vplay:hover,#elkm .vplay:focus-visible{transform:scale(1.08);background:#0b1513e6;outline:none}
  #elkm .vw.jatszik .vplay{display:none}
  #elkm .vlab{position:absolute;left:12px;bottom:12px;max-width:calc(100% - 100px);background:#0b1513d9;color:#d8cfba;border:1px solid #c9a55a66;font:300 12px/1.35 'HB Josefin',system-ui,sans-serif;padding:4px 10px;text-align:left;pointer-events:none}
  @media(max-width:900px){#elkm .vw video{max-height:50vh}}
  `; document.head.appendChild(st2);

  /* menüpont: a Telefonkönyvek csoportban, a Technikatörténet után */
  const tech=document.querySelector('nav a[data-v="technika"]');
  if(tech&&!document.querySelector('nav a[data-v="eletkepek"]')){
    const a=document.createElement('a'); a.href='#eletkepek'; a.dataset.v='eletkepek';
    a.innerHTML=`<span class="ico n">◉</span><span>${T.menuf||T.menu}<small>${T.menuk}</small></span>`;
    tech.after(a);
  }
  const ov=document.createElement('div'); ov.id='elk'; document.body.appendChild(ov);
  const nb=document.createElement('button'); nb.id='elkbtn'; nb.textContent=T.kinyit; document.body.appendChild(nb);
  const md=document.createElement('div'); md.id='elkm'; md.setAttribute('role','dialog'); md.setAttribute('aria-modal','true'); document.body.appendChild(md);
  /* mozgókép: a kép közepén lejátszás gomb; a végén visszaáll az eredeti fotó */
  /* a gomb és a felirat a látható kép jobb/bal alsó sarkához igazodik */
  function vhely(w){ const im=[...w.querySelectorAll('img,video')].find(x=>x.style.display!=='none'); if(!im) return;
    const r=im.getBoundingClientRect(), R=w.getBoundingClientRect(); if(!r.width) return;
    const b=w.querySelector('.vplay'), l=w.querySelector('.vlab'), bt=(R.bottom-r.bottom+12)+'px';
    if(b){ b.style.right=(R.right-r.right+12)+'px'; b.style.bottom=bt; }
    if(l){ l.style.left=(r.left-R.left+12)+'px'; l.style.bottom=bt; l.style.maxWidth=Math.max(120,r.width-100)+'px'; } }
  md.addEventListener('load',ev=>{ const w=ev.target.closest&&ev.target.closest('.vw'); if(w) vhely(w); },true);
  md.addEventListener('loadedmetadata',ev=>{ const w=ev.target.closest&&ev.target.closest('.vw'); if(w) vhely(w); },true);
  window.addEventListener('resize',()=>md.querySelectorAll('.vw').forEach(vhely));
  new MutationObserver(()=>md.querySelectorAll('.vw').forEach(w=>requestAnimationFrame(()=>vhely(w)))).observe(md,{childList:true,subtree:true});
  md.addEventListener('click',ev=>{
    const b=ev.target.closest('.vplay'); if(!b) return; ev.stopPropagation();
    const w=b.closest('.vw'), v=VID[w.dataset.vid]; if(!v) return;
    const img=w.querySelector('img'); w.classList.add('jatszik');
    const vd=document.createElement('video'); vd.src=ROOT+v.src; vd.playsInline=true; vd.preload='auto'; vd.setAttribute('aria-label',T.mi);
    if(img){ vd.poster=img.src; img.style.display='none'; }
    w.insertBefore(vd,w.firstChild);
    vd.onclick=()=>{ vd.paused?vd.play():vd.pause(); };
    vd.onended=()=>{ setTimeout(()=>{ vd.remove(); if(img) img.style.display=''; w.classList.remove('jatszik'); b.querySelector('span').textContent='↻'; b.setAttribute('aria-label',T.ujra); b.title=T.ujra; },700); };
    vd.play().catch(()=>{ vd.muted=true; vd.play().catch(()=>{}); });
  });

  async function load(){ if(!VBE){ VBE=true; try{ VID=await fetch(ROOT+'data/video.json').then(r=>r.ok?r.json():{}); }catch(_){ VID={}; } } if(!D) D=await fetch(ROOT+'data/eletkepek.json').then(r=>r.json()); if(!P) P=await fetch(ROOT+'data/adatlapok.json').then(r=>r.json()); return D; }
  const spr=(f,cls)=>f&&f.s?`<div class="${cls||'spr'}" style="background-image:url('${ROOT}img/adatlap/s${f.s[0]}.jpg');background-position:${f.s[1]*100/3}% ${f.s[2]*100/3}%"></div>`:'';
  const kep=(id,k)=>`${ROOT}img/eletkepek/${id}${k?'_k':''}.jpg`;
  const fpu=id=>`https://fortepan.hu/${FPL}/photos/?id=${id}`;
  const aktiv=()=>location.hash==='#eletkepek';

  function fulek(){ return `<span style="display:flex;gap:6px"><button class="ful" data-m="j" style="${MOD==='j'?'border-color:#ffd68c;color:#ffd68c':''}">${T.fulj} (${D.length})</button><button class="ful" data-m="s" style="${MOD==='s'?'border-color:#ffd68c;color:#ffd68c':''}">${T.fuls} (${P.length})</button></span>`; }
  function szurt(){ const q=Q.toLowerCase(); return P.filter(p=>!q||(p.nev+' '+p.foglalkozas+' '+p.cim).toLowerCase().includes(q)); }
  function mozaik(){
    if(MOD==='s'){
      LISTA=szurt();
      ov.innerHTML=`<header><h2>${T.menu}</h2>${fulek()}<input id="elkq" type="search" placeholder="${e(T.kereso)}" value="${e(Q)}" style="flex:1;min-width:120px;background:#0b1424;color:#e6edf7;border:1px solid #3a4a68;border-radius:8px;padding:5px 9px;font:inherit;font-size:13px"><span class="muted" style="flex:none">${LISTA.length}</span><button id="elkcsuk">${T.becsuk}</button></header>
      <div class="mz">${LISTA.map((p,i)=>`<button class="kt" data-i="${i}"><div class="im">${spr(p.fotok[0])}<span class="ev" style="z-index:1">${p.idoszak[0]}–${p.idoszak[1]}</span>${p.fotok.some(f=>VID[f.id])?`<span class="vb">▶ ${T.film}</span>`:''}</div>
      <div class="tx"><b>${e(p.nev)}</b><span>${e(p.foglalkozas)}</span><span class="tm">${e(p.cim)}</span></div></button>`).join('')}</div>`;
      const qi=ov.querySelector('#elkq'); qi.oninput=()=>{ Q=qi.value; clearTimeout(qi._t); qi._t=setTimeout(()=>{ mozaik(); const n=ov.querySelector('#elkq'); n.focus(); n.setSelectionRange(n.value.length,n.value.length); },250); };
    } else {
      LISTA=D.filter(c=>!TEMA||c.tema===TEMA);
      ov.innerHTML=`<header><h2>${T.menu}</h2>${fulek()}<span class="muted">${LISTA.length} · ${e(T.megj)}</span><button id="elkcsuk">${T.becsuk}</button></header>
      <div class="mz">${LISTA.map((c,i)=>`<button class="kt" data-i="${i}"><div class="im" style="background-image:url('${kep(c.id,1)}')"><span class="ev">${c.ev||''}</span>${VID[c.id]?`<span class="vb">▶ ${T.film}</span>`:''}</div>
      <div class="tx"><b>${e(c.nev)}</b><span>${e(c.cim)}</span><span class="tm">${e(c.tema)}</span></div></button>`).join('')}</div>`;
    }
    ov.querySelectorAll('.ful').forEach(b=>b.onclick=()=>{ MOD=b.dataset.m; try{localStorage.setItem('hb-elk-mod',MOD);}catch(_){} mozaik(); ctrl(); pontok(); });
    ov.querySelector('#elkcsuk').onclick=()=>{ NYIT=false; try{localStorage.setItem('hb-elk-mozaik','0');}catch(_){} megjelenit(); };
    ov.querySelectorAll('.kt').forEach(b=>b.onclick=()=>nyit(+b.dataset.i));
  }
  function ctrl(){
    const c=document.getElementById('ctrl'); if(!c) return;
    if(MOD==='s'){ c.innerHTML=`<div class="sect"><h3>${T.fuls}</h3><p class="muted">${e(T.megj2)}</p></div>`; return; }
    const tm=[...new Set(D.map(x=>x.tema))].sort();
    c.innerHTML=`<div class="sect"><h3>${T.menu}</h3><p class="muted">${T.bev}</p></div>
      <div class="sect"><h3>${T.temak}</h3>${['',...tm].map(t=>`<label class="chk"><input type="radio" name="elkt" value="${e(t)}" ${t===TEMA?'checked':''}> ${t?e(t):T.mind}</label>`).join('')}</div>
      <div class="sect"><h3>${T.lista}</h3><div id="elkl">${D.filter(x=>!TEMA||x.tema===TEMA).map((x,i)=>`<div data-i="${i}" style="cursor:pointer;padding:5px 0;border-bottom:1px solid rgba(255,255,255,.08)"><b>${x.ev||''}</b> · ${e(x.nev)}<br><small class="muted">${e(x.cim)}</small></div>`).join('')}</div></div>`;
    c.querySelectorAll('input[name=elkt]').forEach(r=>r.onchange=()=>{ TEMA=r.value; mozaik(); ctrl(); pontok(); });
    c.querySelector('#elkl').onclick=ev=>{ const d=ev.target.closest('[data-i]'); if(d) nyit(+d.dataset.i); };
  }
  function pontok(){
    const src=MOD==='s'?szurt().map((p,i)=>({c:p.c,id:i})):D.filter(c=>!TEMA||c.tema===TEMA).map(c=>({c:c.c,id:c.id}));
    const fc={type:'FeatureCollection',features:src.filter(c=>c.c).map(c=>({type:'Feature',properties:{id:c.id},geometry:{type:'Point',coordinates:c.c}}))};
    if(!map.getSource('elk')){
      map.addSource('elk',{type:'geojson',data:fc});
      map.addLayer({id:'elk',type:'circle',source:'elk',layout:{visibility:'none'},paint:{'circle-radius':['interpolate',['linear'],['zoom'],11,4,16,10],'circle-color':'#ffd68c','circle-stroke-color':'#0b1424','circle-stroke-width':2}});
      map.on('click','elk',ev=>{ if(!aktiv()) return; ev.originalEvent._done=1; const id=ev.features[0].properties.id; const i=MOD==='s'?id:LISTA.findIndex(c=>c.id===id); if(i>=0) nyit(i); });
      map.on('mouseenter','elk',()=>{ if(aktiv()) map.getCanvas().style.cursor='pointer'; });
      map.on('mouseleave','elk',()=>map.getCanvas().style.cursor='');
    } else map.getSource('elk').setData(fc);
  }
  let PO=null;
  function halvany(v){ if(!map.getLayer('pts')) return; if(!PO) PO={p:map.getPaintProperty('pts','circle-opacity'),g:map.getPaintProperty('pts-glow','circle-opacity')};
    map.setPaintProperty('pts','circle-opacity',v?0.3:PO.p); map.setPaintProperty('pts-glow','circle-opacity',v?0.04:PO.g); }
  function lathato(v){ if(map.getLayer('elk')) map.setLayoutProperty('elk','visibility',v?'visible':'none'); }
  function megjelenit(){ ov.style.display=NYIT?'flex':'none'; nb.style.display=NYIT?'none':'block'; }
  nb.onclick=()=>{ NYIT=true; try{localStorage.setItem('hb-elk-mozaik','1');}catch(_){} megjelenit(); };

  /* nagyított adatlap + beépített Fortepan-böngésző */
  function vburok(id,belso){
    const v=VID[id]; if(!v) return belso;
    return `<div class="vw" data-vid="${id}">${belso}<button class="vplay" type="button" aria-label="${e(T.lejatsz)}" title="${e(T.lejatsz)}"><span>▶</span></button><span class="vlab">${e(T.mi)}</span></div>`;
  }
  function fokep(id,sajat){
    if(sajat) return vburok(id,`<img src="${kep(id)}" alt="">`);
    if(VID[id]) return vburok(id,`<img src="https://fortepan.download/file/fortepan-eu/480/fortepan_${id}.jpg" alt="">`);
    return `<img src="https://fortepan.download/file/fortepan-eu/480/fortepan_${id}.jpg" alt="" onerror="this.outerHTML='<a class=&quot;ph&quot; href=&quot;${fpu(id)}&quot; target=&quot;_blank&quot; rel=&quot;noopener&quot;>Fortepan ${id} ↗</a>'">`;
  }
  function nyit(i){
    if(MOD==='s') return lap(i);
    AKT=i; const c=LISTA[i]; if(!c) return;
    const pers=c.szemely.map(p=>`<tr class="${p.itt?'itt':''}"><td class="y">${p.ev}</td><td>${e(p.t)}${p.itt?` <small>(${T.itt})</small>`:''}</td></tr>`).join('');
    const haz=c.haz?Object.keys(c.haz.e).sort().map(v=>`<details><summary>${v} · ${c.haz.n[v]} ${T.fo}</summary><div class="ls">${c.haz.e[v].map(x=>`<div>${e(x)}</div>`).join('')}${c.haz.n[v]>c.haz.e[v].length?'<div>…</div>':''}</div></details>`).join(''):'';
    const sav=[[c.id,c.ev,c.cim,0,1],...c.kozel.map(k=>[k[0],k[1],k[2],k[3],0])];
    md.innerHTML=`<div class="lap" style="position:relative">
      <div class="kep"><div class="fo" id="elkfo">${fokep(c.id,1)}</div>
        <div class="kr" id="elkkr">${T.jog}${e(c.adomanyozo)} · ${T.lic} · <a href="${fpu(c.id)}" target="_blank" rel="noopener">${T.megnyit} ↗</a></div>
        <div class="sav" aria-label="${e(T.bong)}">${sav.map((s,j)=>`<button data-j="${j}" class="${j?'':'on'}" title="${e(s[2])}${s[3]?' · '+s[3]+' '+T.m:''}">${s[4]?`<img src="${kep(s[0],1)}" alt="">`:`<img src="https://fortepan.download/file/fortepan-eu/240/fortepan_${s[0]}.jpg" alt="" loading="lazy" onerror="this.outerHTML='<span class=&quot;p&quot;>Fortepan</span>'">`}${s[1]||''}${s[3]?' · '+s[3]+T.m:(j?' · '+T.ugyanitt:'')}</button>`).join('')}</div></div>
      <div class="adat"><h2>${e(c.nev)}</h2><div class="al">${e(c.tema)} · ${e(c.cim)} · ${T.fotozva}: ${c.ev||'?'}</div>
        <h4>${T.felirat}</h4><div>${e(c.leiras)}</div>
        ${c.cimkek.length?`<h4>${T.cimkek}</h4><div>${c.cimkek.map(t=>`<span class="tg">${e(t)}</span>`).join('')}</div>`:''}
        <h4>${T.szemely}</h4><table>${pers}</table>
        ${haz?`<h4>${T.haz}</h4>${haz}`:''}
        <h4>${T.bong}</h4><div style="font-size:12.5px">${c.kozel.length?c.kozel.map(k=>`<a href="${fpu(k[0])}" target="_blank" rel="noopener">${k[1]}</a> · ${e(k[2])}${k[3]?' ('+k[3]+' '+T.m+')':''}`).join('<br>'):T.nincsk}</div>
        <p class="megj">${e(T.megj)}</p></div>
      <button class="x" id="elkx">${T.bezar} ✕</button>
      <button class="nav" id="elkp" style="left:-6px" aria-label="${T.elozo}">‹</button><button class="nav" id="elkn" style="right:-6px" aria-label="${T.kov}">›</button></div>`;
    md.style.display='flex';
    md.querySelector('#elkx').onclick=zar; md.onclick=ev=>{ if(ev.target===md) zar(); };
    md.querySelector('#elkp').onclick=()=>nyit((AKT-1+LISTA.length)%LISTA.length);
    md.querySelector('#elkn').onclick=()=>nyit((AKT+1)%LISTA.length);
    md.querySelectorAll('.sav button').forEach(b=>b.onclick=()=>{ const s=sav[+b.dataset.j];
      md.querySelectorAll('.sav button').forEach(x=>x.classList.toggle('on',x===b));
      md.querySelector('#elkfo').innerHTML=fokep(s[0],s[4]);
      md.querySelector('#elkkr').innerHTML=`${s[4]?T.jog+e(c.adomanyozo)+' · ':''}FORTEPAN · ${T.lic} · ${s[1]||''} · ${e(s[2])} · <a href="${fpu(s[0])}" target="_blank" rel="noopener">${T.megnyit} ↗</a>`; });
    if(c.c) map.flyTo({center:c.c,zoom:Math.max(map.getZoom(),15.5),speed:1.2});
    md.querySelector('#elkx').focus();
  }
  function lap(i){
    AKT=i; const p=LISTA[i]; if(!p) return;
    const tl=p.tl.map(t=>`<tr class="${t.itt?'itt':''}"><td class="y">${t.ev}</td><td>${e(t.t)}</td></tr>`).join('');
    const mas=p.mas.map(o=>`<tr><td class="y">${o.ev}</td><td>${e(o.t)}</td></tr>`).join('');
    const j0=Math.max(0,p.fotok.findIndex(f=>VID[f.id])), f0=p.fotok[j0];
    const sav=p.fotok.map((f,j)=>[f.id,f.ev,f.d,j===0]);
    md.innerHTML=`<div class="lap" style="position:relative">
      <div class="kep"><div class="fo" id="elkfo">${f0&&f0.s&&!VID[f0.id]?spr(f0,'big'):f0&&VID[f0.id]?fokep(f0.id,0):(f0?fokep(f0.id,0):`<span class="ph">${T.nincsf}</span>`)}</div>
        <div class="kr" id="elkkr">${f0?`${T.jog}${e(f0.a)} · ${T.lic} · ${f0.ev||''} · ${e(f0.d)} · <a href="${fpu(f0.id)}" target="_blank" rel="noopener">${T.megnyit} ↗</a>`:''}</div>
        <div class="sav">${sav.map((s,j)=>`<button data-j="${j}" class="${j===j0?'on':''}" title="${e(s[2])}">${s[3]&&p.fotok[0].s?spr(p.fotok[0]):`<img src="https://fortepan.download/file/fortepan-eu/240/fortepan_${s[0]}.jpg" alt="" loading="lazy" onerror="this.outerHTML='<span class=&quot;p&quot;>Fortepan</span>'">`}${s[1]||''}</button>`).join('')}</div></div>
      <div class="adat"><h2>${e(p.nev)}</h2><div class="al">${e(p.foglalkozas)} · ${e(p.cim)} · ${T.idoszak}: ${p.idoszak[0]}–${p.idoszak[1]}</div>
        <h4>${T.tl}</h4><table>${tl}</table>
        ${mas?`<h4>${T.mas}</h4><table>${mas}</table>`:''}
        <h4>${T.fotok}</h4><div style="font-size:12.5px">${p.fotok.map(f=>`<a href="${fpu(f.id)}" target="_blank" rel="noopener">${f.ev||'?'}</a> · ${e(f.d)}`).join('<br>')}</div>
        <p class="megj">${e(T.megj2)}</p></div>
      <button class="x" id="elkx">${T.bezar} ✕</button>
      <button class="nav" id="elkp" style="left:-6px" aria-label="${T.elozo}">‹</button><button class="nav" id="elkn" style="right:-6px" aria-label="${T.kov}">›</button></div>`;
    md.style.display='flex';
    md.querySelector('#elkx').onclick=zar; md.onclick=ev=>{ if(ev.target===md) zar(); };
    md.querySelector('#elkp').onclick=()=>nyit((AKT-1+LISTA.length)%LISTA.length);
    md.querySelector('#elkn').onclick=()=>nyit((AKT+1)%LISTA.length);
    md.querySelectorAll('.sav button').forEach(b=>b.onclick=()=>{ const s=sav[+b.dataset.j], f=p.fotok[+b.dataset.j];
      md.querySelectorAll('.sav button').forEach(x=>x.classList.toggle('on',x===b));
      md.querySelector('#elkfo').innerHTML=(s[3]&&f.s&&!VID[f.id])?spr(f,'big'):fokep(s[0],0);
      md.querySelector('#elkkr').innerHTML=`${T.jog}${e(f.a)} · ${T.lic} · ${f.ev||''} · ${e(f.d)} · <a href="${fpu(f.id)}" target="_blank" rel="noopener">${T.megnyit} ↗</a>`; });
    if(p.c) map.flyTo({center:p.c,zoom:Math.max(map.getZoom(),15.5),speed:1.2});
    md.querySelector('#elkx').focus();
  }
  function zar(){ md.style.display='none'; md.innerHTML=''; }
  document.addEventListener('keydown',ev=>{ if(md.style.display!=='flex') return;
    if(ev.key==='Escape') zar(); else if(ev.key==='ArrowRight') nyit((AKT+1)%LISTA.length); else if(ev.key==='ArrowLeft') nyit((AKT-1+LISTA.length)%LISTA.length); });

  async function be(){
    BE=true; await load(); mozaik(); ctrl(); pontok(); lathato(true); megjelenit();
    document.querySelectorAll('nav a').forEach(a=>a.classList.toggle('on',a.dataset.v==='eletkepek'));
    halvany(true);
    const cnt=document.getElementById('count'); if(cnt) cnt.style.display='none';
  }
  let BE=false;
  function ki(){ const volt=BE; BE=false; ov.style.display='none'; nb.style.display='none'; zar(); lathato(false); if(volt) halvany(false); }
  const _vv=viewVaros; viewVaros=function(){ const r=_vv.apply(this,arguments); if(aktiv()) be(); else ki(); return r; };
  const _b=base; base=function(){ ki(); return _b.apply(this,arguments); };
  window.addEventListener('hashchange',()=>{ if(!aktiv()) ki(); });
  if(aktiv()&&typeof map!=='undefined'&&map.loaded&&map.loaded()&&map.getLayer('pts')) be();
})();
