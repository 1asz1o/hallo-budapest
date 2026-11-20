import re,glob,csv,sys,json,unicodedata
CFG={'1947':dict(phone=re.compile(r'(?<!\d)(\d{3})\s?[-–—]\s?(\d{3})\s*[.,:;!|\]\)]*\s*$'),exch=None),
     '1929':dict(phone=re.compile(r'\b([A-Za-zÁ]{1,4})\.?\s+(\d{3})\s?[-–—]\s?(\d{2})\s*[.,:;!|\]\)]*\s*$'),exch=True)}
ROM=r'(XIV|XIII|XII|XI|IX|IV|VIII|VII|VI|V|III|II|I|X)'
STREET=r'(u|ú|út|ut|utca|tér|tere|krt|körút|rkp|rakpart|köz|sor|fasor|part|udvar|lépcső|sétány|körönd|dűlő|liget)'
ADDR=re.compile(r'(?:\b'+ROM+r'\b\s?[.,]?\s*)?([A-ZÁÉÍÓÖŐÚÜŰ][\w .\-áéíóöőúüűÁÉÍÓÖŐÚÜŰ]{1,40}?[- ]'+STREET+r')\.?\s*(\d+[\w/.\-]*)',re.U)
SUB=re.compile(r'^(Lakás|Lakása|Főnök|Iroda|Városi iroda|Üzlet|Gyár|Raktár|Telep|Műhely|Fiók|Igazgató|Üzem|Központ|Rendel)',re.I)
XREF=re.compile(r'^[A-ZÁÉÍÓÖŐÚÜŰ][^,]{1,30},? [l1I]\. [A-ZÁÉÍÓÖŐÚÜŰ]')
SUBURB=re.compile(r'\b(Újpest|Kispest|Pestszenterzsébet|Pesterzsébet|Pestszentlőrinc|Rákospalota|Budafok|Csepel|Pestújhely|Sashalom|Mátyásföld|Rákosszentmihály|Albertfalva|Kelenföld)\b')
def split_name(t):
    toks=t.split(); name=[]
    for w in toks:
        if re.match(r'^[A-ZÁÉÍÓÖŐÚÜŰ]',w) or w in('és','dr.','dr.,','özv.','ifj.','id.','br.','gr.') or re.match(r'^dr\.?-?né',w) or w.startswith('-né'):
            name.append(w)
            if w.endswith(','): break
        else: break
    return ' '.join(name).rstrip(','),' '.join(toks[len(name):])
def parse(vol,indir):
    c=CFG[vol]; rows=[]; buf=[]; page=col=0; start=None
    for f in sorted(glob.glob(indir+'/p*.txt')):
        for ln in open(f):
            ln=ln.strip()
            if ln.startswith('##PAGE'): page=int(ln.split()[1]); continue
            if ln.startswith('##COL'): col=int(ln.split()[1]); continue
            if not ln or len(ln)<3: continue
            if not buf: start=(page,col)
            if XREF.match(ln) and not c['phone'].search(ln) and not buf:
                rows.append(dict(page=page,col=col,type='utalo',raw=ln)); continue
            buf.append(ln)
            m=c['phone'].search(ln)
            if m:
                raw=' '.join(buf)
                m=c['phone'].search(raw); body=raw[:m.start()]
                body=re.sub(r'- ?(?='+STREET+r'\b)','-',body)                       # „Sándor- u." -> „Sándor-u."
                body=re.sub(r'([a-záéíóöőúüű])- ([a-záéíóöőúüű])',r'\1\2',body)   # sorvégi elválasztás
                body=re.sub(r'\b(VIL|Vil|VIl)\b',r'VII',body); body=re.sub(r'\b(Il|ll|IL)\b(?=[.,]? [A-ZÁÉÍÓÖŐÚÜŰ])','II',body)
                body=re.sub(r'\b(TV|lV|1V)\b(?=[.,]? [A-ZÁÉÍÓÖŐÚÜŰ])','IV',body); body=re.sub(r'(?<=, )[1l]\.(?= [A-ZÁÉÍÓÖŐÚÜŰ])','I.',body)
                body=re.sub(r'\b(VIIL|VIll|Vill|VIIl)\b','VIII',body); body=re.sub(r'\b(lX|1X)\b','IX',body)
                body=body.strip(' ,.')
                r=dict(page=start[0],col=start[1],raw=raw)
                if c['exch']: r['kozpont']=m.group(1); r['szam']=m.group(2)+'-'+m.group(3)
                else: r['kozpont']=''; r['szam']=m.group(1)+'-'+m.group(2)
                a=None
                for a in ADDR.finditer(body): pass
                if a:
                    r['kerulet']=a.group(1) or ''; r['utca']=a.group(2).strip(); r['hazszam']=a.group(4).rstrip('.,')
                    head=body[:a.start()].strip(' ,.')
                else: r['kerulet']=r['utca']=r['hazszam']=''; head=body
                s=SUBURB.search(body); r['telepules']=s.group(1) if s else ('Budapest' if r['kerulet'] else '')
                r['type']='al' if SUB.match(head) or (head and head[0].islower()) else 'fo'
                r['nev'],r['jelleg']=split_name(head) if r['type']=='fo' else ('',head)
                r['lakas']='1' if re.search(r'\blak(ása|ás|\.)',body) else '0'
                rows.append(r); buf=[]
            elif len(buf)>7: rows.append(dict(page=start[0],col=start[1],type='hibas',raw=' '.join(buf))); buf=[]
    return rows
def key(s):
    s=unicodedata.normalize('NFD',s.lower()); return ''.join(ch for ch in s if ch.isalpha() and unicodedata.category(ch)!='Mn')
if __name__=='__main__':
    vol,indir,out=sys.argv[1:4]; rows=parse(vol,indir)
    cols=['page','col','type','nev','jelleg','lakas','telepules','kerulet','utca','hazszam','kozpont','szam','raw']
    w=csv.DictWriter(open(out,'w',newline='',encoding='utf-8-sig'),cols,delimiter=';',extrasaction='ignore'); w.writeheader(); w.writerows(rows)
    E=[r for r in rows if r['type'] in('fo','al')]; F=[r for r in E if r['type']=='fo']
    n=len(E); pc=lambda x:round(100*x/max(1,n),1)
    viol=sum(1 for a,b in zip(F,F[1:]) if key(a['nev'].split(' ')[0])[:4]>key(b['nev'].split(' ')[0])[:4])
    st=dict(kotet=vol,tetel=n,fo=len(F),al=n-len(F),utalo=sum(r['type']=='utalo' for r in rows),hibas_blokk=sum(r['type']=='hibas' for r in rows),
      kerulet_pct=pc(sum(bool(r['kerulet']) for r in E)),utca_hazszam_pct=pc(sum(bool(r['utca']) for r in E)),
      telepules_vagy_kerulet_pct=pc(sum(bool(r['telepules']) for r in E)),lakas_pct=pc(sum(r['lakas']=='1' for r in E)),
      nev_ures_pct=round(100*sum(not r['nev'] for r in F)/max(1,len(F)),1),abc_sorrend_sertes_pct=round(100*viol/max(1,len(F)),1))
    if vol=='1929':
        import collections; st['kozpontok']=collections.Counter(r['kozpont'] for r in E).most_common(12)
    print(json.dumps(st,ensure_ascii=False))
