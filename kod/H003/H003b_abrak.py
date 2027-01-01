# H003b – a Hálózatkutatás fül két hálózati ábrája a H003-as adatokból (cégek összefonódása; személy–cég–ház csoportok)
import json, sys, textwrap, collections
import networkx as nx, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
O = sys.argv[1] if len(sys.argv) > 1 else 'out/'
H = json.load(open(O + 'cegek_halo.json', encoding='utf-8')); S = json.load(open(O + 'H003_stat.json', encoding='utf-8'))
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 7})
CR = '© 2026 Ferenczi László, CC BY 4.0 · közjegyzői okiratok 1925–1935 (BFL), ingatlan-címtár 1933, telefonkönyv 1929'
def short(l, n=34): return '\n'.join(textwrap.wrap(l.replace(' Részvénytársaság', ' Rt'), n)[:2])
def panel(ax, G, lab, col, size, title):
    pos = nx.kamada_kawai_layout(G) if G.number_of_nodes() > 2 else nx.spring_layout(G, seed=1)
    nx.draw_networkx_edges(G, pos, ax=ax, width=[0.6 + 0.6 * G[a][b].get('w', 1) for a, b in G.edges()], edge_color='#bbbbbb')
    nx.draw_networkx_nodes(G, pos, ax=ax, node_color=[col(n) for n in G], node_size=[size(n) for n in G], linewidths=0.4, edgecolors='white')
    for n, (x, y) in pos.items():
        if lab(n): ax.text(x, y + 0.045, lab(n), fontsize=5.6, ha='center', va='bottom', color='#333')
    ax.set_title(title, fontsize=8.5, loc='left'); ax.set_axis_off()
# 1) cégek összefonódása: a 8 legnagyobb komponens
N, E = H['ff']['nodes'], H['ff']['edges']
fig, axs = plt.subplots(2, 4, figsize=(16, 8.6))
for g, ax in zip(range(8), axs.flat):
    ids = [i for i, n in enumerate(N) if n['g'] == g]; G = nx.Graph(); G.add_nodes_from(ids)
    for a, b, w in E:
        if a in G and b in G: G.add_edge(a, b, w=w)
    top = set(sorted(ids, key=lambda i: -N[i]['d'])[:8])
    panel(ax, G, lambda i: short(N[i]['l']) if i in top and N[i]['l'] != 'egyéni cég' else '', lambda i: '#d95f02' if N[i]['h'] else '#f28e2b',
          lambda i: 18 + 5 * N[i]['j'], f'{g + 1}. csoport · {len(ids)} cég')
fig.suptitle(f"Cégek összefonódása közös cégjegyzőkön keresztül, 1925–1935 – a 8 legnagyobb csoport (összesen {S['ff']['ceg']} cég, {S['ff']['el']} kapcsolat)", x=0.01, ha='left', fontsize=11)
fig.text(0.01, 0.005, 'Csomópont mérete: cégjegyzők száma; sötétebb narancs: saját házzal (1933). Felirat: a csoport legtöbb kapcsolatú cégei. ' + CR, fontsize=6.3, color='#777')
fig.tight_layout(rect=(0, 0.02, 1, 0.95)); fig.savefig(O + 'H003_abra3_ceg_osszefonodas.png', dpi=170); plt.close(fig)
# 2) személy–cég–ház: a 6 legnagyobb csoport
N, E = H['pfh']['nodes'], H['pfh']['edges']
COL = {'p': '#4e79a7', 'c': '#f28e2b', 'h': '#7f7f7f'}
fig, axs = plt.subplots(2, 3, figsize=(15, 9.4))
for g, ax in zip(range(6), axs.flat):
    ids = [i for i, n in enumerate(N) if n['g'] == g]; G = nx.Graph(); G.add_nodes_from(ids)
    for a, b in E:
        if a in G and b in G: G.add_edge(a, b)
    c = collections.Counter(N[i]['t'] for i in ids)
    top = set(sorted([i for i in ids if N[i]['t'] == 'c'], key=lambda i: -N[i]['d'])[:7])
    panel(ax, G, lambda i: short(N[i]['l'], 30) if i in top and N[i]['l'] != 'egyéni cég' else '', lambda i: COL[N[i]['t']],
          lambda i: 30 if N[i]['t'] == 'c' else 14, f"{g + 1}. csoport · {c['c']} cég, {c['p']} személy, {c['h']} ház")
fig.suptitle(f"Személy–cég–ház hálózatok, 1925–1935 – a 6 legnagyobb csoport", x=0.01, ha='left', fontsize=11)
fig.text(0.01, 0.005, 'Narancs: cég · kék: cégjegyző (névtelenül) · szürke: ház (1933). Csak a legalább két kapcsolattal bíró személyek. ' + CR, fontsize=6.3, color='#777')
fig.tight_layout(rect=(0, 0.02, 1, 0.95)); fig.savefig(O + 'H003_abra2_szemely_ceg_haz.png', dpi=170); plt.close(fig)
print('ok')
