from base import *
import pickle,random
from collections import Counter
civ,el=pickle.load(open('avisos.pkl','rb')); random.seed(7)
Tod=[('C',e,a) for e,a in civ]+el
res=Counter(); ej={}
heads=[]; vis=set()
for k,e,a in Tod:
    h=a[0][:22]
    if h not in vis: vis.add(h); heads.append((k,e,a))
print('encabezados',len(heads))
for modo in ('igual','sin punto','sin cola'):
  c=Counter(); ej=[]
  random.seed(7)
  for k,e,a in Tod:
    A=a[0]
    if modo!='igual': A=re.sub(r'[\s.]+$','',A)
    if modo=='sin cola': A=re.sub(r"[\s.]+(?:(?:El|La)\s+)?(?:Secretari\w*|Actuari\w*|Ministro de Fe)(?:\s*\(\w+\))?(?:/a)?$",'',A)
    for k2,e2,b in random.sample(heads,8):
        av=[x.texto for x in K.cortar(A+' '+b[0],[(0,'B1')])]
        c['n']+=1
        if av==[A,b[0]]: c['bien']+=1
        elif len(av)==1: c['pegado']+=1
        elif len(av)==2:
            c['corrido']+=1; ej.append((k,k2,a[1],a[2],'...'+av[0][-50:],'|',av[1][:60]))
        else: c['otro']+=1; ej.append(('otro',k,k2,[len(x) for x in av],av[1][:60]))
  print(V,modo,dict(c)); 
  if V=='t14' or modo=='sin cola': [print('   ',x) for x in ej[:14]]
