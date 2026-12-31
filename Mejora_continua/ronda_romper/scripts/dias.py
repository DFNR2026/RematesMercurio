exec(open(__import__('pathlib').Path.home()/'rr/tr/com.py').read())
from motor.clave import _clave_causa
H={}; n=0; d=[]
for e in EDS:
    ro,al=E.paginas_desde_captura(CAPS/e); r=E.procesar(ro,e,cliente=None); t=F.aplicar([r],H)
    if not t['principal'] and not t['sin_rol']:
        n+=1
        if t['apartadas']: d.append((e,[(x['rol'],x['año'],x['motivo'][:40]) for x in t['apartadas']]))
    for x in t['principal']+t['ya_informadas']: H.setdefault(_clave_causa(x['rol'],x['año'],x['tribunal']),[]).append(e)
print(V,'dias sin Excel',n,'de',len(EDS),'| con tabla aparte que nadie ve',len(d),d)
