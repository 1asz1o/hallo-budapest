()=>{const out=[]; const add=(lab,r)=>{ if(!r||!r.offsetParent&&lab!=='RES'||!r.innerText.trim()) return; out.push('=== '+lab);
const walk=(n)=>{ for(const c of n.children){ const t=c.tagName; if(c.offsetParent===null && t!=='svg') continue;
 if(['H1','H2','H3','H4','H5','SUMMARY'].includes(t)) out.push('['+t+'] '+c.innerText.trim().replace(/\s+/g,' '));
 else if(t==='IMG') out.push('[IMG] '+(c.getAttribute('alt')||''));
 else if(t==='svg'||t==='SVG') out.push('[SVG] '+(c.getAttribute('aria-label')||''));
 else if(c.classList&&(c.classList.contains('idosik')||c.classList.contains('evbadge'))) out.push('['+c.className+'] '+c.innerText.trim().replace(/\s+/g,' '));
 else if(['P','LI','DT','DD','TD','TH','LABEL','BUTTON','SELECT'].includes(t) || (c.children.length===0 && c.innerText && c.innerText.trim())) out.push((t==='LI'?'  • ':'')+'<'+t.toLowerCase()+'> '+c.innerText.trim().replace(/\s+/g,' '));
 else walk(c);} }; walk(r); };
add('RES',document.getElementById('res')); add('PAGE',document.getElementById('page')); add('CTRL',document.getElementById('ctrl')); add('LEGEND',document.getElementById('mleg')); return out.join('\n');}
