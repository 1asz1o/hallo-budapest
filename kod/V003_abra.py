import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
Y=[1928,1929,1930,1931,1932,1933,1934]
def s(d): return [d.get(y) for y in Y]
P=[
 ('A) Építés és ingatlanforgalom',[
  ('Új házak – projekt (1942-es kötet)',{1928:132,1929:100,1930:82,1931:94,1932:120,1933:106,1934:87},'#1b6ca8','-'),
  ('Új lakóházak – Szigeti',{1928:107,1929:100,1930:84,1931:98,1932:121,1933:114},'#1b6ca8','--'),
  ('Ingatlan-adásvételek – Szigeti',{1928:99,1929:100,1930:84,1931:100,1932:127},'#c26a1b','--')]),
 ('B) Cégek',[
  ('Közjegyzői cégokiratok – projekt',{1928:101,1929:100,1930:83,1931:73,1932:68,1933:58,1934:61},'#2e7d32','-'),
  ('Cégbejegyzések – Szigeti',{1928:105,1929:100,1930:77,1931:69,1932:78,1933:98},'#2e7d32','--'),
  ('Cégtörlések – Szigeti',{1928:90,1929:100,1930:71,1931:78,1932:46,1933:51},'#7a7a7a','--')]),
 ('C) Fizetésképtelenség: Budapest és Ausztria',[
  ('Új fizetésképtelenségek – Budapest',{1928:81,1929:100,1930:117,1931:147,1932:71,1933:32,1934:31},'#b23a48','--'),
  ('Kényszeregyezségek – Ausztria',{1929:100,1930:136,1931:177,1932:226,1933:162,1934:96},'#6a4c93',':'),
  ('Csődök – Ausztria',{1929:100,1930:119,1931:140,1932:188,1933:165,1934:121},'#9c89b8',':')]),
 ('D) Telefon',[
  ('Helyi beszélgetések – Szigeti',{1928:88,1929:100,1930:111,1931:111,1932:114,1933:110},'#1b6ca8','--'),
  ('Távolsági, kezdeményezett – Szigeti',{1928:88,1929:100,1930:98,1931:88,1932:81,1933:78},'#5fa8d3','--')]),
]
fig,ax=plt.subplots(2,2,figsize=(12,8),sharex=True)
for a,(t,L) in zip(ax.flat,P):
    for n,d,c,ls in L: a.plot(Y,s(d),ls,color=c,marker='o',ms=4,label=n,lw=2)
    a.axhline(100,color='#999',lw=.8); a.axvspan(1931,1933,color='#eee',zorder=0)
    a.set_title(t,loc='left',fontsize=11); a.legend(fontsize=8,frameon=False); a.grid(alpha=.3)
fig.text(.01,.01,'1929 = 100. Folytonos vonal: a projekt saját mérése; szaggatott: Szigeti Gyula (1935 k.); pontozott: Statistisches Jahrbuch für das Deutsche Reich 1938. Szürke sáv: 1931–33. CC BY 4.0, Ferenczi László',fontsize=8)
plt.tight_layout(rect=[0,.03,1,1])
plt.savefig('/mnt/user-data/outputs/AI_BP_TELEFON/valsag/V003_abra1_indexek.png',dpi=150)
