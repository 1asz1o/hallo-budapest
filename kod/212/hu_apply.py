import re
p='/home/claude/fs/site/index.html'; s=open(p,encoding='utf-8').read()
def r(a,b,n=1):
    global s
    c=s.count(a); assert c==n,(c,a[:80]); s=s.replace(a,b)
r('<h4>A számformák idővonala</h4>','<h4>Számformátumok</h4>')
r('<h4>Amit a kötetek maguk írnak</h4>','<h4>A kötetek megjegyzései</h4>')
r('Az előzetes adatpróba szerint a számcsoportok 1906-ban és 1917-ben alig, 1929-től egyre élesebben különülnek el térben (1936-ban pl. az 1-51/1-52-es csoport mintegy 90%-a az I–II. kerületben van).','A számcsoportok 1906-ban és 1917-ben alig, 1929-től egyre élesebben különülnek el térben. 1936-ban pl. az 1-51/1-52-es csoport mintegy 90%-a az I–II. kerületben van.')
i=s.index('<p class="muted">Források: a telefonkönyvek bevezető oldalai'); j=s.index('</p>',i)+4
s=s[:i]+s[j:]
r('r.innerHTML=`<h2>Háztulajdon, 1933 <span class="evbadge">1933</span></h2>','r.innerHTML=`<h2>Ingatlantulajdon</h2>')
r('<h4>Városszövet: bérszint-tördeltség (új mutatók)</h4>','<h4>Városszövet és bérszint-tördeltség</h4>')
r('<p>A kérdés: egységes-e a városszövet','<p>Egységes-e a városszövet')
r('13 499 házszámra térképezett','A bérsűrűség 13 499 házszámra volt térképezhető')
r('a cellán belüli szóródás nagysága – mekkora a különbség a legolcsóbb és a legdrágább házak között.','a cellán belüli szóródás nagysága; a különbség a legolcsóbb és a legdrágább házak között.')
r('<p><b>Első eredmény:</b> a tördeltség a bérszinttel','<p>A tördeltség a bérszinttel')
r('<h4>Lakók és tőke: hálózati eredmények</h4>','<h4>Lakók és tőke</h4>')
r('társadalmi arca eltér:','társadalmi vetülete eltérő:')
r('<span>Történeti térképek<small>','<span>Alaptérképek<small>')
r("r.innerHTML=`<h2>Történeti térképek</h2>","r.innerHTML=`<h2>Alaptérképek</h2>")
r('<a href="#torteneti-terkepek">Történeti térképek</a> lapon','<a href="#torteneti-terkepek">Alaptérképek</a> lapon')
r("'torteneti-terkepek':'Történeti térképek'","'torteneti-terkepek':'Alaptérképek'")
i=s.index('<h2>Feldolgozott források és irodalom</h2>'); a=s.index('<div class="jvinfo">',i); b=s.index('</div>',a)+6
assert a-i<60
s=s[:a]+s[b:]
a=s.index('<p>A honlap két részből álló forrásbázisra épül.',i); b=s.index('</p>',a)+4
assert a-i<120, a-i
s=s[:a]+s[b:]
open(p,'w',encoding='utf-8').write(s); print('ok')
