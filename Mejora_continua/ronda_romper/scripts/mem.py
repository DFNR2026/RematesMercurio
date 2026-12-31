exec(open(__import__('pathlib').Path.home()/'rr/tr/com.py').read())
from motor.clave import _clave_causa
H={}; tot=Counter(); P={}
for e in EDS:
    ro,al=E.paginas_desde_captura(CAPS/e); r=E.procesar(ro,e,cliente=None); t=F.aplicar([r],H)
    for tab in('principal','ya_informadas','apartadas','sin_rol'): tot[tab]+=len(t[tab])
    for x in t['principal']: P[f"{e}/{x['rol']}-{x['año']}"]=x['observaciones'][:60]
    for x in t['principal']+t['ya_informadas']: H.setdefault(_clave_causa(x['rol'],x['año'],x['tribunal']),[]).append(e)
json.dump(P,open(B/f'mem_{V}.json','w')); print(V,dict(tot))
