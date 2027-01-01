# N018a – Időgép-kérdéslista: a nem illeszthető, szabályos (tiszta) alakú utcanevek
import pandas as pd, re, json
E = pd.read_csv('/home/claude/N017/out/N017_ellenorzendo.csv')
TISZTA = r'^[A-ZÁÉÍÓÖŐÚÜŰ][a-záéíóöőúüű]+(?: [A-ZÁÉÍÓÖŐÚÜŰ][a-záéíóöőúüű]+)*[- ](?:utca|út|tér|köz|körút|sor|rakpart|utcza|útja|fasor|lejtő|sétány)$'
n = E[(E['Osztály'] == 'Nem illeszthető') & E['Leggyakoribb alak'].str.match(TISZTA)].copy()
def q(a):
    a = a.replace('utcza', 'utca')
    a = re.sub(r'-(utca|út|tér|köz|körút|sor|rakpart|útja|fasor|lejtő|sétány)$', r' \1', a)
    return a
n['q'] = n['Leggyakoribb alak'].map(q)
n.to_csv('N018_kerdes_csoportok.csv', index=False, encoding='utf-8-sig')
Q = sorted(set(n.q)); json.dump(Q, open('kerdesek.json', 'w'), ensure_ascii=False)
open('inject.js', 'w').write('window.__Q=' + json.dumps(Q, ensure_ascii=False) + ";window.__R={};window.__done=false;(async()=>{for(const q of window.__Q){try{const r=await fetch('/hu/budapest-idogep/search/?q='+encodeURIComponent(q)).then(r=>r.json());window.__R[q]=(r.results||[]).filter(x=>x.type==='place').map(x=>[x.year,x.title,+x.x.toFixed(6),+x.y.toFixed(6)]);}catch(e){window.__R[q]='ERR'}} window.__done=true;})(); 'started '+window.__Q.length")
print(len(n), n['Tétel'].sum(), len(Q)); print(Q[:15])
