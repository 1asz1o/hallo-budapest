# N033b – a térképi pöttyök újraépítése (az N031n javított változata): áthelyezés a végleges (N030) helyre csak akkor,
# ha az új hely független ellenőrzésen átmegy; új pont csak ellenőrzött hellyel.
#  Ellenőrzés (≥200 m-es áthelyezésnél és minden új pontnál):
#   kerület: az új hely 250 m-es környezetében az ugyanazon kötet (N031 előtti) pontjainak ≥30%-a a nyomtatott kerületben (kevés szomszédnál nem dönt);
#   utca: 60 m-en belül van a nyomtatott utcanévvel (vagy igazolt átnevezés szerinti mai nevével) egyező utca.
#  Áthelyezés: ha az új hely mindkettőn átmegy; különben ha a régi átmegy, a régi marad; ha egyik sem, a régi marad (jelölve).
#  Új pont: csak ha mindkettőn átmegy.
import json, pandas as pd, numpy as np, re, os, hashlib
M='/mnt/user-data/uploads/AI_BP_TELEFON/08_honlap/hallo-budapest/data/'
KI='/home/claude/N033/w/site/data/'; os.makedirs(KI,exist_ok=True)
O=pd.read_pickle('pontok/mozgatas_elo.pkl')
A=pd.read_pickle('/home/claude/N016/out_a.pkl')
V=pd.read_pickle('/home/claude/N030/V_telefonkonyv_vegleges_hely.pkl')
G={1906:'068_BPTEL_1906-11',1917:'075_BPTEL_1917',1929:'035_BPTEL_1929-05',1936:'077_BPTEL_1936',1945:'196_BPTEL_1945',1946:'196_BPTEL_1946',
   1947:'196_BPTEL_1947',1948:'077_BPTEL_1948',1949:'077_BPTEL_1949',1950:'077_BPTEL_1950'}
NEV=pd.read_pickle('pontok/nevek_vegleges.pkl') if os.path.exists('pontok/nevek_vegleges.pkl') else None
t29=pd.read_csv('/mnt/user-data/uploads/AI_BP_TELEFON/04_adat_ocr/031_BPTEL_1929-05_tetelek_v26.csv',sep=';',dtype=str,encoding='utf-8-sig').drop_duplicates('id').set_index('id')
exec(open('N031_gyanus.py').read())
exec(open('/home/claude/N033/N033_ellenorzes.py').read())
DONTES=[]
KIHAGY=[]
KERRE=re.compile(r'^\s*([IVXL]{1,5})\.\s*')
STAT={}; NAPLO=[]
for ev,(j,uj) in O.items():
    S=json.load(open(M+f'elofizetok_{ev}.json')); mz=S['mezok']; ix={c:k for k,c in enumerate(mz)}
    kd_epit(ev,S,ix)
    J=j.set_index('id')
    st=dict(pont_elotte=len(S['tetelek']),athelyezve=0,athelyezve_500m_felett=0,kerulet_atirva=0,nev_potolva=0,uj_pont=0)
    for t in S['tetelek']:
        sid=t[ix['id']]
        if sid not in J.index: continue
        r=J.loc[sid]
        if pd.notna(r.v_lat) and r.d>=50 and gyanus(t[ix['cim']],r.v_mai_utca,r.d,r.v_forras):
            KIHAGY.append(dict(ev=ev,id=sid,cim=t[ix['cim']],cel_mai_utca=r.v_mai_utca,tav_m=round(r.d),forras=r.v_forras,mit='áthelyezés kihagyva')); st['gyanus_kihagyva']=st.get('gyanus_kihagyva',0)+1; continue
        if pd.notna(r.v_lat) and r.d>=200:
            dn=dontes_mozgat(ev,t[ix['cim']],r.v_mai_utca,(t[ix['lon']],t[ix['lat']]),(float(r.v_lon),float(r.v_lat)))
            DONTES.append(dict(ev=ev,id=sid,cim=t[ix['cim']],mai_utca=r.v_mai_utca,tav_m=round(r.d),forras=r.v_forras,**dn))
            if not dn['mozgat']: st['ellenorzes_utan_marad']=st.get('ellenorzes_utan_marad',0)+1; continue
        if pd.notna(r.v_lat) and r.d>=5:
            regi=(t[ix['lon']],t[ix['lat']])
            t[ix['lon']]=round(float(r.v_lon),5); t[ix['lat']]=round(float(r.v_lat),5)
            t[ix['hazszampontos']]=1 if r.v_pontossag=='hazszam' else 0
            if r.d>=50: t[ix['utca_id']]=-1          # más utcára került: a régi utcakapcsolat nem érvényes
            st['athelyezve']+=1; st['athelyezve_500m_felett']+=int(r.d>=500)
            vk=r.v_kerulet if isinstance(r.v_kerulet,str) else ''
            c=t[ix['cim']] or ''; mk=KERRE.match(c)
            if vk and r.d>=500 and (not mk or mk.group(1)!=vk):
                t[ix['cim']]=vk+'. '+(c[mk.end():] if mk else c); st['kerulet_atirva']+=1
            NAPLO.append(dict(ev=ev,id=sid,regi_lon=regi[0],regi_lat=regi[1],uj_lon=t[ix['lon']],uj_lat=t[ix['lat']],tav_m=round(r.d),
                              cim=t[ix['cim']],mai_utca=r.v_mai_utca,pontossag=r.v_pontossag,forras=r.v_forras))
    # új pontok (eddig hely nélküli tételek, amelyek az N016–N030 javítások után helyet kaptak)
    g=pd.read_csv(f'/home/claude/N016/geo_v2/{G[ev]}_geokodolt_N016.csv',sep=';',dtype=str,low_memory=False)
    g['i']=range(len(g))
    a=A[A.ev==ev].reset_index(drop=True); v=V[V.ev==ev].reset_index(drop=True)
    if ev in (1906,1917): gi=dict(zip(g.i.astype(str),g.i))
    else: gi={}; [gi.setdefault(x,k) for k,x in zip(g.i,g.id)]
    uj=uj.copy(); UJNYERS={}; LETEZO={t[ix['id']] for t in S['tetelek']}
    for _,r in uj.iterrows():
        k=gi.get(str(r.id))
        if k is None: continue
        gr=g.iloc[k]
        lap=int(gr.page if ev==1929 else gr.oldal)
        nid=r.id if ev==1929 else f"{ev}-{lap:04d}-{k:05d}"
        while nid in LETEZO: nid+='u'
        LETEZO.add(nid)
        ker=r.kerulet if isinstance(r.kerulet,str) and r.kerulet else ''
        if ev==1929:
            p=t29.loc[r.id] if r.id in t29.index else None
            nev=(p.nev if p is not None and isinstance(p.nev,str) else '') ; jel=(p.jelleg if p is not None and isinstance(p.jelleg,str) else '')
            cim=(ker+'. ' if ker else '')+f"{p.utca if p is not None and isinstance(p.utca,str) else ''} {p.hazszam if p is not None and isinstance(p.hazszam,str) else ''}.".strip()
            tel=(((p.kozpont+' ') if p is not None and isinstance(p.kozpont,str) else '')+(p.szam if p is not None and isinstance(p.szam,str) else '')).strip()
        else:
            nev=gr.teljes_nev if isinstance(gr.teljes_nev,str) else (r.nev_a if isinstance(r.nev_a,str) else ''); jel=''
            c0=(gr.cim_jav if 'cim_jav' in g and isinstance(gr.get('cim_jav'),str) and gr.get('cim_jav') else gr.cim)
            cim=(ker+'. ' if ker else '')+(c0 if isinstance(c0,str) else '')
            tel=gr.szam if isinstance(gr.szam,str) else ''
        if gyanus(cim,r.mai_utca,None,r.forras):
            KIHAGY.append(dict(ev=ev,id=nid,cim=cim,cel_mai_utca=r.mai_utca,tav_m=None,forras=r.forras,mit='új pont kihagyva')); st['gyanus_uj_kihagyva']=st.get('gyanus_uj_kihagyva',0)+1; continue
        dn=dontes_uj(ev,cim,r.mai_utca,(float(r.lon),float(r.lat)))
        DONTES.append(dict(ev=ev,id=nid,cim=cim,mai_utca=r.mai_utca,tav_m=None,forras=r.forras,**dn))
        if not dn['mozgat']: st['uj_pont_elvetve']=st.get('uj_pont_elvetve',0)+1; continue
        rec={'lon':round(float(r.lat*0+r.lon),5),'lat':round(float(r.lat),5),'nev':nev,'jelleg':jel,'cim':cim,'tel':tel,'agazat':-1,'rovatok':'',
             'hazszampontos':1 if r.pontossag=='hazszam' else 0,'id':nid,'utca_id':-1,'foglalkozas_agazat':-1}
        S['tetelek'].append([rec[c] for c in mz]); st['uj_pont']+=1; UJNYERS[nid]=r.id
        NAPLO.append(dict(ev=ev,id=nid,regi_lon=None,regi_lat=None,uj_lon=rec['lon'],uj_lat=rec['lat'],tav_m=None,cim=cim,mai_utca=r.mai_utca,pontossag=r.pontossag,forras=r.forras,uj=1))
    # nevek (a nyers tételazonosító szerint)
    if NEV is not None:
        nv=NEV[NEV.ev==ev].drop_duplicates('nyers_id').set_index('nyers_id')
        nyers={sid:(J.at[sid,'k'] if sid in J.index else None) for sid in [t[ix['id']] for t in S['tetelek']]}
        nyers.update(UJNYERS)
        for t in S['tetelek']:
            rid=nyers.get(t[ix['id']])
            if rid is not None and rid in nv.index and not (t[ix['nev']] or '').strip():
                x=nv.loc[rid]
                t[ix['nev']]=x.nev
                if ev==1929 and isinstance(x.jelleg,str): t[ix['jelleg']]=x.jelleg
                st['nev_potolva']+=1
    st['pont_utana']=len(S['tetelek'])
    json.dump(S,open(KI+f'elofizetok_{ev}.json','w'),ensure_ascii=False,separators=(',',':'))
    STAT[ev]=st; print(ev,st)
O3='/home/claude/N033/'
pd.DataFrame(KIHAGY).to_csv(O3+'N033_gyanus_celhely_kihagyva.csv',index=False,sep=';')
pd.DataFrame(NAPLO).to_csv(O3+'N033_potty_athelyezes_naplo.csv',index=False,sep=';')
pd.DataFrame(DONTES).to_csv(O3+'N033_potty_ellenorzes.csv',index=False,sep=';')
json.dump(STAT,open(O3+'N033_potty_stat.json','w'),ensure_ascii=False,indent=1)
