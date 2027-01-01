# G009 – Foglalkozás → társadalmi osztály (egyszerűsített, HISCLASS-ihletésű 8 osztály) és mobilitás a G007 életutakon
import pandas as pd, re, json, sys, collections
P='/mnt/user-data/uploads/AI_BP_TELEFON/'; OUT='/home/claude/g009/'
OSZT=[('A','Nagypolgárság, birtokos és vezető réteg',r'nagykeresk|nagyiparos|gyáros|gyár\w* tul|gyára\b|vezérig|vezérigazg|\big\b|\big\.|igazgató|bankár|földbirtokos|birtokos|államtitkár|miniszter|tábornok|főispán|nagyvállalkoz|nagybérlő'),
      ('B','Szabadfoglalkozású értelmiség',r'ügyv|úgyvéd|űgyvéd|orvos|sebész|szülész|belgyógyász|fogász|mérn|mérnök|építész|gyógyszer|közjegyző|bíró|egyet|tanár|szerk|író\b|újságíró|művész|festő\b|szobrász|zeneszerz|énekes|énekmű|színész|vegyész|állatorvos|szakértő'),
      ('C','Tisztviselő, alkalmazott, katonatiszt',r'tisztv|tisztviselő|titkár|cégv|cégvezető|hivatalnok|főtan|tanító|máv|posta|könyvelő|pénztáros|ügynök|képv|ezredes|őrnagy|százados|főhadnagy|alezredes|tanácsos|jegyző|biztos\b|intéző|felügyelő|nyug\.'),
      ('D','Kisvállalkozó, kereskedő',r'keresk|kereskedő|vendéglő|kávés|kávéház|tul\b|tulajd|cukrász|dohány|üzlet|vállalk|bizom|bízom|szállító|fuvaroz|ügynöksé|raktár|kölcsönz|szálló|panzió'),
      ('E','Iparos mester',r'szabó|mészáros|hentes|bádogos|mázoló|szobafestő|asztalos|lakatos|cipész|fodrász|ékszerész|szerelő|órás|kovács|nyomd|építőm|mester|iparos|műhely|kárpitos|üveges|pék|sütő|kőfaragó|szűcs|kalapos|műszerész|villanyszer|könyvköt|fényképész'),
      ('F','Munkás, szolgáltató, cseléd',r'munkás|sofőr|soffőr|soför|portás|házmester|szolga|fuvaros|kocsis|altiszt|hordár|takarító|szakács'),
      ('G','Járadékos, magánzó, özvegy (foglalkozás nélkül)',r'magánzó|háztul|háztulajd|özv|özvegy|nyugdíjas')]
RX=[(k,n,re.compile(r,re.I)) for k,n,r in OSZT]
NEV={k:n for k,n,_ in OSZT}; NEV['X']='Ismeretlen (csak „lakása” vagy üres)'
def osztaly(txt):
    t=(txt or '').lower()
    for k,n,r in RX:
        if r.search(t): return k
    return 'X'
if __name__=='__main__':
    d=pd.read_csv(P+'05_geokodolas/035_BPTEL_1929-05_geokodolt.csv',sep=';',low_memory=False,encoding='utf-8-sig')
    d=d[(d.type=='fo')&(d.elofizeto_tipus=='szemely')].copy()
    d['oszt']=[osztaly(f"{j} {'dr' if dr==1 else ''} {n}") for j,dr,n in zip(d.jelleg.fillna(''),d.dr,d.nev.fillna(''))]
    S={'osztalyok':NEV}
    for nev,sub in (('varos',d),('V_kerulet',d[d.kerulet=='V'])):
        S[f'megoszlas_1929_{nev}']={k:round(v,4) for k,v in sub.oszt.value_counts(normalize=True).sort_index().items()}
        S[f'n_1929_{nev}']=len(sub)
    S['no_arany_osztalyonkent_1929_varos']={k:round(g.nev.fillna('').str.contains(r'n[eé]\b').mean(),3) for k,g in d.groupby('oszt')}
    # kerületi megoszlás: hol lakik melyik osztály (város)
    S['kerulet_x_osztaly_1929']={str(k):{kk:round(vv,3) for kk,vv in g.oszt.value_counts(normalize=True).items()} for k,g in d.groupby('kerulet') if len(g)>300}
    # mobilitás a G007 párokon
    g=pd.read_csv(P+'../../outputs/22_jatek/G007_jeloltek_V_BELSO.csv',sep=';') if False else pd.read_csv('/home/claude/g007/out/G007_jeloltek_V_BELSO.csv',sep=';')
    g['o29']=[osztaly(f"{f} {'dr' if dr==1 else ''} {n}") for f,dr,n in zip(g.foglalkozas_1929.fillna(''),g.dr,g.nev_1929.fillna(''))]
    def rest(row,ev):
        t=row[f'nev_{ev}'];
        return osztaly(t) if isinstance(t,str) else None
    mob={}
    for ev in (1906,1917,1936,1948,1950):
        pairs=[(a,rest(r,ev)) for a,(_,r) in zip(g.o29,g.iterrows())]
        pairs=[(a,b) for a,b in pairs if b is not None and a!='X' and b!='X']
        n=len(pairs); same=sum(a==b for a,b in pairs)
        m=collections.Counter(pairs)
        mob[ev]=dict(n=n,azonos_osztaly=round(same/n,3) if n else None,
                     atmenetek={f'{a}->{b}':c for (a,b),c in m.most_common() if a!=b and c>=2})
    S['mobilitas_1929_bol']=mob
    json.dump(S,open(OUT+'G009_osztaly_stat.json','w'),ensure_ascii=False,indent=1)
    print(json.dumps(S,ensure_ascii=False,indent=1))
