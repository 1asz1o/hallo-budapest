import csv,re,unicodedata,difflib
def rd(f): return list(csv.DictReader(open(f,encoding='utf-8-sig'),delimiter=';'))
def nz(s): return re.sub(r'[\s.,]','',s or '').lower()
def na(s): return ''.join(c for c in unicodedata.normalize('NFD',nz(s)) if unicodedata.category(c)!='Mn')
GOLD=rd('/home/claude/work/gold/gold1929.csv')
def score(rows,verbose=False):
    """rows: bontott tételek (dict) a teljes kötetből vagy csak az etalonoldalakról"""
    st=dict(n=0,szam=0,nev=0,nev_ekezet_nelkul=0,ker=0,utca=0,utca_ekezet_nelkul=0,hsz=0,cim=0,mind=0); miss=[]
    for g in GOLD:
        C=[r for r in rows if str(r['page'])==g['page'] and str(r['col'])==g['col'] and r.get('type') in('fo','al')]
        t=next((r for r in C if r.get('szam')==g['szam'] and (r.get('kozpont') or '')==g['kozpont']),None)
        ok_szam=t is not None
        if t is None and g['nev']:
            best=max(C,key=lambda r:difflib.SequenceMatcher(None,na(r.get('nev','')),na(g['nev'])).ratio()+ (0.2 if r.get('utca') and na(r['utca'])==na(g['utca']) else 0),default=None)
            if best and difflib.SequenceMatcher(None,na(best.get('nev','')),na(g['nev'])).ratio()>.8 and na(best.get('hazszam',''))==na(g['hazszam']): t=best
        st['n']+=1
        if t is None: miss.append(g['nev'] or 'al:'+g['szam']); continue
        o=dict(szam=ok_szam,nev=g['type']=='al' or nz(t['nev'])==nz(g['nev']),nev_ekezet_nelkul=g['type']=='al' or na(t['nev'])==na(g['nev']),
               ker=t['kerulet']==g['kerulet'],utca=nz(t['utca'])==nz(g['utca']),utca_ekezet_nelkul=na(t['utca'])==na(g['utca']),hsz=nz(t['hazszam'])==nz(g['hazszam']))
        o['cim']=o['ker'] and o['utca_ekezet_nelkul'] and o['hsz']; o['mind']=o['szam'] and o['nev'] and o['ker'] and o['utca'] and o['hsz']
        for k,v in o.items(): st[k]+=bool(v)
        if verbose and not o['mind']: print('  ',g['nev'][:22],'|',{k:v for k,v in o.items() if not v and k in('szam','nev','ker','utca','hsz')},'|',t['nev'][:22],t['kerulet'],t['utca'],t['hazszam'],t.get('kozpont'),t['szam'])
    if verbose: print('  nincs meg:',miss)
    return st
if __name__=='__main__':
    import sys; print(score(rd(sys.argv[1]),verbose=len(sys.argv)>2))
