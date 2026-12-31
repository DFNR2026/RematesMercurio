from base import *
import pickle,random,functools
from collections import Counter
civ,el=pickle.load(open('avisos.pkl','rb'))
E._extraer=functools.lru_cache(400000)(E._extraer)
modo=sys.argv[1]
Tod=[('C',e,a) for e,a in civ]+el
heads=[]; vis=set()
for k,e,a in Tod:
    h=a[0][:22]
    if h not in vis: vis.add(h); heads.append((k,e,a))
def sal(t):
    r=E.procesar([[('B1',t)]],'2026-12-01',usar_ia=False); d={}
    for c in r['causas']:
        d[(c['rol'],c['año'])]=(c['tribunal'],tuple((i.get('fojas'),i.get('anio')) for av in c['avisos'] for i in av['inscripciones']),any('mismo trozo' in x for x in c['alertas']),c['caratula'])
    return d,len(r['sin_rol']),r['alarmas']
solo={}
random.seed(int(sys.argv[2])); out={}
for i,(k,e,a) in enumerate(Tod):
    A=a[0]
    if modo!='igual': A=re.sub(r'[\s.]+$','',A)
    if modo=='sincola': A=re.sub(r"[\s.]+(?:(?:El|La)\s+)?(?:Secretari\w*|Actuari\w*|Ministro de Fe)(?:\s*\(\w+\))?(?:/a)?$",'',A)
    for j in random.sample(range(len(heads)),3):
        k2,e2,b=heads[j]; t=A+' '+b[0]
        out[(i,j)]=(k,k2,sal(A),sal(b[0]),sal(t),[x.texto[:70] for x in K.cortar(t,[(0,'B1')])])
pickle.dump(out,open(f'par2_{V}_{modo}.pkl','wb'))
