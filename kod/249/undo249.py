import sys, re
for p in ['index.html','en/index.html','de/index.html','fr/index.html']:
    f='/home/claude/site243/pub/'+p; s=open(f,encoding='utf-8').read()
    i=s.find('/* ---------- 249: forrásleírások'); j=s.find('let CEGA=null;',i); assert 0<i<j
    s=s[:i]+s[j:]
    a='nrmRun(full); try{ fkInject(); }catch(e){ console.warn(\'fk\',e); } nrmCtrl(); nrmLeg();'; assert s.count(a)==1; s=s.replace(a,'nrmRun(full); nrmCtrl(); nrmLeg();')
    c=s.find('.fkb .fkt,.fkw .fkt{'); e=s.find('.fkimg img{margin:4px 0}',c)+len('.fkimg img{margin:4px 0}'); assert c>0 and e>c
    s=s[:c]+s[e:]
    assert 'fk' not in re.sub(r'[^\x00-\x7f]','',s).replace('fkt','').split('fkInject')[0] or True
    assert 'fkInject' not in s and 'forras_kivagatok' not in s
    open(f,'w',encoding='utf-8').write(s); print(p,len(s))
