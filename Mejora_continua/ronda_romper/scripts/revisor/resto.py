from base import *
import pickle
b=pickle.load(open(B/'rev/cortes_t14.pkl','rb'))
vis=set()
# encabezados de 20 caracteres que quedaron dentro de un aviso
H=re.compile(r"(?<=\s)[^a-záéíóúñ\s][^a-záéíóúñ]{14,40}(?=[a-záéíóúñ])")
n=0
for e in b:
  for r,av in b[e]:
    for t,rol,an,rev,ini in av:
      for m in H.finditer(t):
        if m.start()<30: continue
        s=m.group(0)
        if len(re.findall('[A-ZÁÉÍÓÚÑ]',s))<12: continue
        if s in vis: continue
        vis.add(s); print(e,rol,an,m.start(),len(t),'|',t[max(0,m.start()-40):m.start()],'>>',s,'<<',t[m.end():m.end()+25])
