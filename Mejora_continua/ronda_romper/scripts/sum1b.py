import json,glob,sys
from collections import Counter
from pathlib import Path
d=sys.argv[1]; T=Counter(); M=Counter(); Pd=Counter(); R={}
fs=glob.glob(str(Path.home()/'rr'/d/'*.json'))
for f in fs:
    x=json.load(open(f)); T.update(x['casos']); M.update(x['marc']); Pd.update(x['ped'])
    for n,c in x['res'].items(): R.setdefault(n,Counter()).update(c)
print(len(fs),'ediciones. sanas marcadas incompletas',M['sana'])
for n,c in R.items():
    if T[n]:
        g=lambda q,s: sum(v for k,v in c.items() if k.startswith(q+'|'+s))
        print(f"{n:42} casos {T[n]:4} incompleto {M[n]:4} | casos con pérdida callada en principal {Pd[n]:4} | causas desap {g('P','CALLADO desap'):4} otro rol {g('P','CALLADO sale'):3} tabla {g('P','CALLADO cambia'):3} dato {g('P','CALLADO dato'):4} | con aviso {g('P','con obs')+g('P','a la')+g('P','incomp'):4} | otras tablas callado {g('o','CALLADO'):4}")
