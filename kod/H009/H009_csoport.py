# H009 – a tiszta személyi minta megmaradása foglalkozási csoportonként és kerületenként (név szerinti párosítás),
# a három egyéves szakaszban; a foglalkozás a kiinduló év „jelleg” mezőjéből, kulcsszavasan.
import sys, pickle, csv, re, collections, json
sys.argv=[sys.argv[0]]
P='/mnt/user-data/uploads/AI_BP_TELEFON/04_adat_ocr/'
F={1947:'1947/196_tetelek_1947.csv',1948:'1948/077_tetelek_1948.csv',1949:'1949/077_tetelek_1949.csv'}
CS=[('kereskedő, üzlet',r'keresk|üzlet|uzlet|bolt|áruház|aruhaz|divat|nagyker|kisker|cégtul|cegtul|vendéglő|kávéház|cukrász|fűszer'),
    ('iparos, műhely',r'mester|műhely|muhely|szabó|szabo|asztalos|lakatos|cipész|fodrász|nyomda|szerelő|üzem|gyár|kisipar'),
    ('ügyvéd, orvos, mérnök',r'ügyvéd|ugyved|orvos|fogorvos|mérnök|mernok|gyógysz|közjegyző|építész|szakorvos'),
    ('tisztviselő, alkalmazott',r'tisztv|igazgató|vezető|vez\.|előadó|titkár|könyvelő|alkalmazott|tanár|tanító|osztály'),
    ('magánlakás (jelleg nélkül)',r'^$')]
ki={}
for a_,b_ in ((1947,1948),(1948,1949),(1949,1950)):
    A,B,mod,par,S=pickle.load(open(f'out/k_{a_}_{b_}.pkl','rb'))
    R={r['id']:r for r in csv.DictReader(open(P+F[a_],encoding='utf-8-sig'),delimiter=';')}
    c=collections.defaultdict(lambda:[0,0]); k=collections.defaultdict(lambda:[0,0])
    for i in S:
        j=R[A[i]['id']]['jelleg'].lower().strip(); m=mod[i] is not None
        g=next((n for n,p in CS if re.search(p,j)),'egyéb')
        c[g][0]+=1; c[g][1]+=m
        kk=A[i]['ker'] or '?'; k[kk][0]+=1; k[kk][1]+=m
    ki[f'{a_}-{b_}']=dict(csoport={g:dict(n=v[0],arany=round(v[1]/v[0],3)) for g,v in c.items()},
                         kerulet={g:dict(n=v[0],arany=round(v[1]/v[0],3)) for g,v in sorted(k.items()) if v[0]>=150})
    print(a_,b_); [print('  ',g,v) for g,v in ki[f'{a_}-{b_}']['csoport'].items()]
    print('  ker',{g:v['arany'] for g,v in ki[f'{a_}-{b_}']['kerulet'].items()})
json.dump(ki,open('out/H009_csoportok.json','w'),ensure_ascii=False,indent=1)
