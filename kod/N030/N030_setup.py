# N030 – közös előkészítés: a pont() házszám-geokódoló (N016/N022 eljárás) betöltése
import pandas as pd, numpy as np, json, collections, os, re, sys
_cwd = os.getcwd()
os.chdir('/home/claude/N016')
src = open('/home/claude/N015/N015b_ocr_es_kerulet.py').read().split('# ---------- visszatartásos próba')[0]
exec(src.replace("A = pd.read_pickle('/home/claude/N014/out_feloldott.pkl')", "A = pd.read_pickle('/home/claude/N015/out_d.pkl')"))
b22 = open('/home/claude/N022/N022b_ujralokalizalas.py').read()
exec(b22[b22.index('def pont(mai, h):'):b22.index("os.chdir('/home/claude/N022')")])
os.chdir(_cwd)
