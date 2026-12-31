import json,glob,re,statistics as st
from pathlib import Path
from collections import Counter
def bordes(it):
    an=[i for i in it if re.fullmatch(r'1[5-9]\d\d',str(i[0]).strip())]
    if not an: return [],0
    y=max(a[2] for a in an); b=[]
    for x in sorted(a[1] for a in an if a[2]>=y-5):
        if not b or x-b[-1]>15: b.append(x)
    return b,y
tot=0; hist=Counter(); anch=Counter(); sosp=[]
for d in sorted(glob.glob(str(Path.home()/'rr/datos/caps/*'))):
    for f in sorted(glob.glob(d+'/*.geo.json')):
        g=json.load(open(f)); it=[i for i in g['items'] if i and str(i[0]).strip()]; b,y0=bordes(it)
        if len(b)<3: hist['pocas columnas']+=1; continue
        tot+=1; w=[b[i+1]-b[i] for i in range(len(b)-1)]; m=st.median(w)
        anch.update([len(b)])
        if max(w)>1.5*m: sosp.append((f[-40:],'columna faltante',[round(x) for x in w]))
        ym=min(i[2] for i in it); 
        for k,x in enumerate(b):
            ys=sorted({round(i[2],1) for i in it if x-3<=i[1]<x+m-4 and i[2]<y0+20},reverse=True)
            if not ys: sosp.append((f[-40:],'vacia',k)); continue
            gaps=[(ys[j]-ys[j+1],ys[j]) for j in range(len(ys)-1)]+[(ys[-1]-ym,ys[-1])]
            G=max(gaps); 
            tiene='1616' in {str(i[0]).strip() for i in it if x-3<=i[1]<x+m-4}
            hist[('gap',min(int(G[0]//25)*25,400),'con1616' if tiene else 'sin')]+=1
            if G[0]>60 and tiene: sosp.append((f[-40:],'hueco col',k,round(G[0]),'en y',round(G[1]),'de',round(y0),round(ym)))
print(tot,anch); 
for k,v in sorted(hist.items(),key=str): print(k,v)
print(len(sosp)); [print(s) for s in sosp[:45]]
