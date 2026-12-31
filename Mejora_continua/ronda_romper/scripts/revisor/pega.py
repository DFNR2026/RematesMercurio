from base import *
import pickle
from collections import Counter
b=pickle.load(open(B/'rev/cortes_t14.pkl','rb')); vis={}
for e in b:
  for r,av in b[e]:
    for a in av:
      if len(a[0])>300 and re.match('[A-ZÁÉÍÓÚÑ0-9]',a[0]): vis.setdefault(E.huella(a[0]),(e,a))
AV=list(vis.values())
civ=[];el=[]
for e,a in AV:
    ex=E._extraer(a[0],e); tri=(ex['tribunal'] or {}).get('valor') or ''
    imp=next((x[4] for x in K.roles_en(a[0])),None)
    k='P' if E.es_partidor(tri,a[0]) else 'V' if E.es_voluntaria(a[1],imp,a[0]) else 'L' if re.search('(?i)polic',tri) else 'N' if re.search('(?i)cobranza|familia|trabajo',tri) else ''
    if k: el.append((k,e,a))
    elif a[1] and re.search('Juzgado (Civil|de Letras)',tri) and not a[3]: civ.append((e,a))
print(len(AV),'civiles',len(civ),'elim',Counter(x[0] for x in el))
pre="REMATE. ANTE EL JUEZ PARTIDOR Pedro Soto, rematará el inmueble de calle Uno 1, Maipú. Mínimo 1.000 UF. Bases correo pedro@abogados.cl"
for nom,sep in (('correo',' '),):
    mal=[(e,a) for e,a in civ if len(K.cortar(pre+sep+a[0],[(0,'B1')]))<2]
    print(nom,'sin cortar',len(mal)); 
    for e,a in mal[:25]: print('   ',e,a[1],a[2],a[0][:80])
    # y de esos, eliminados callados
    mu=[]
    for e,a in mal:
        r=E.procesar([[('B1',pre+sep+a[0])]],e,usar_ia=False)
        if not r['causas'] : mu.append((e,a))
    print('eliminados callados',len(mu)); [print('   ',e,a[1],a[2],a[0][:80]) for e,a in mu[:20]]
pickle.dump((civ,el),open('avisos.pkl','wb'))
