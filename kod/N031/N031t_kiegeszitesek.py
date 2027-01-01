# N031t – kísérő frissítések a pöttyök új változatához: (1) idoretegek.json tételszámai; (2) a Módszer oldal új lépése, 4 nyelven
import json, sys, re
ST=json.load(open('N031_potty_stat.json')); NV=json.load(open('N031_nev_stat.json'))
d=json.load(open('site/data/idoretegek.json'))
for r in d['retegek']:
    ev=str(r['ev'])
    if ev in ST: r['tetel']=ST[ev]['pont_utana']
for ev in list(d['osszes']):
    if ev in ST: d['osszes'][ev]=ST[ev]['pont_utana']
json.dump(d,open('site_ki/data/idoretegek.json','w'),ensure_ascii=False,separators=(',',':'))
uj=sum(v['uj_pont'] for v in ST.values()); at=sum(v['athelyezve'] for v in ST.values()); nv=sum(v['nev_potolva'] for v in ST.values())
f=lambda n: f'{n:,}'.replace(',', ' ')
T={'':('<li>Utcanév-javítás:',f'<li>Helyjavítás és névpótlás (2026. december): a térképi pontok a javított utcanevek és a kerülethez kötött keresés alapján a végleges helyükre kerültek ({f(at)} pont), és pontot kapott {f(uj)} olyan tétel is, amely korábban nem volt térképre tehető. Ahol a gépi tételbontás a név sorát leválasztotta, a nevet a lapkép újraolvasásából, az 1929-es kötetben a közvetlenül előtte álló főtételből, más esetben a más kötetben ugyanazon a hívószámon álló névből pótoltuk ({f(nv)} tétel); a módszereket szemrevételezett mintán ellenőriztük (a pótolt nevek legalább 95%-a helyes). A biztosan nem pótolható tételek név nélkül maradtak.</li>'),
   'en/':('<li>Street-name correction:',f'<li>Location correction and name recovery (December 2026): map points were moved to their final positions on the basis of the corrected street names and a district-bound search ({f(at)} points), and {f(uj)} entries that could not be mapped before received a point. Where the automatic entry segmentation had detached the name line, the name was recovered from a re-reading of the page image, in the 1929 volume from the main entry directly above, otherwise from the name under the same telephone number in another volume ({f(nv)} entries); each method was checked on a visually inspected sample (at least 95% of the recovered names are correct). Entries whose name could not be recovered reliably remain without a name.</li>'),
   'de/':('<li>Straßennamenkorrektur:',f'<li>Ortskorrektur und Namensergänzung (Dezember 2026): Die Kartenpunkte wurden anhand der korrigierten Straßennamen und einer bezirksgebundenen Suche an ihre endgültige Stelle verschoben ({f(at)} Punkte), und {f(uj)} bisher nicht kartierbare Einträge erhielten einen Punkt. Wo die automatische Eintragszerlegung die Namenszeile abgetrennt hatte, wurde der Name aus einer erneuten Lesung des Seitenbildes, im Band 1929 aus dem unmittelbar darüberstehenden Haupteintrag, sonst aus dem Namen unter derselben Rufnummer in einem anderen Band ergänzt ({f(nv)} Einträge); jede Methode wurde an einer visuell geprüften Stichprobe kontrolliert (mindestens 95% der ergänzten Namen sind korrekt). Einträge, deren Name sich nicht sicher ergänzen ließ, bleiben ohne Namen.</li>'),
   'fr/':('<li>Correction des noms de rue',f'<li>Correction des emplacements et restitution des noms (décembre 2026) : les points ont été déplacés à leur emplacement définitif d’après les noms de rue corrigés et une recherche limitée à l’arrondissement ({f(at)} points), et {f(uj)} entrées auparavant non cartographiables ont reçu un point. Là où le découpage automatique avait détaché la ligne du nom, celui-ci a été restitué par une nouvelle lecture de l’image de la page, dans le volume de 1929 à partir de l’entrée principale située juste au-dessus, sinon à partir du nom figurant sous le même numéro dans un autre volume ({f(nv)} entrées) ; chaque méthode a été contrôlée sur un échantillon vérifié visuellement (au moins 95 % des noms restitués sont corrects). Les entrées dont le nom ne pouvait être restitué de façon sûre restent sans nom.</li>')}
for l,(jel,li) in T.items():
    p=f'site/hallo-budapest/{l}index.html'; s=open(p,encoding='utf-8').read()
    if 'Helyjavítás és névpótlás' in s or 'Location correction and name recovery' in s or 'Ortskorrektur und Namensergänzung' in s or 'Correction des emplacements' in s:
        s=re.sub(r'<li>(?:Helyjavítás és névpótlás|Location correction and name recovery|Ortskorrektur und Namensergänzung|Correction des emplacements).*?</li>','',s,flags=re.S)
    a=s.index('function viewModszer(){'); i=s.index(jel,a); j=s.index('</li>',i)+5
    s=s[:j]+'\n  '+li+s[j:]
    open(p,'w',encoding='utf-8').write(s); print(p,'kész')
print(dict(uj=uj,athelyezve=at,nev=nv))
