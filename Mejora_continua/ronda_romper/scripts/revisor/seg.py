from mini import *
from collections import Counter
civ,el=pickle.load(open('avisos.pkl','rb'))
pre="ANTE EL JUEZ PARTIDOR Pedro Soto, rematará el inmueble de calle Uno 1, Maipú. Mínimo 1.000 UF. Bases correo pedro@abogados.cl "
per=[]
for e,a in civ:
    t=a[0]; b=re.sub(r'^(?:EXTRACTO|REMATE|AVISO)\W+','',t); b=b[:45].title()+b[45:]
    r=E.procesar([[('B1',pre+b)]],e,usar_ia=False)
    if not any(c['rol']==a[1] for c in r['causas']) : per.append((e,a[1],a[2],b[:330]))
print(V[-12:],'encabezado sin mayúsculas tras partidor. callados',len(per),'de',len(civ))
if V=='t14':
    v=re.compile(r'\b(?:remat|subast)\w*',re.I); print(Counter((v.search(x[3]) or [''])[0].lower() for x in per).most_common(12)); [print('  ',x) for x in per[:6]]
