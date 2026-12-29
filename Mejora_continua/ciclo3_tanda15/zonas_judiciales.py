exec(open(__import__('pathlib').Path.home()/'rr/tr/com.py').read())
from motor.navegacion_logica import otra_seccion,_HUELLA_REMATES,normalizar
C=Counter();J=[];Rm=[]
for e in EDS:
    for r in E.paginas_desde_captura(CAPS/e)[0]:
        for n,t in r:
            ms=list(E._CORNISA_1616.finditer(t))
            if not ms: continue
            pre=t[:ms[0].start()]
            k=re.search(r'(?m)^\s*1611\s*\n?\s*Judiciales',pre)
            if k and len(pre)-k.start()>300:
                z=pre[k.start():]; s=otra_seccion(z); C['judiciales',bool(s)]+=1
                if not s: m=_HUELLA_REMATES.search(normalizar(z)); q=normalizar(z); J.append((e,n,q[max(0,m.start()-70):m.end()+50] if m else "fuera1612"))
            z='1611\nJudiciales\n'+K.CORNISA_LINEAS.sub('',re.sub(r'1616\s*Remates\s*de\s*propiedades','',t[ms[0].start():],flags=re.I))
            if len(z)>400:
                s=otra_seccion(z); C['remates con el titulo borrado, callada',bool(s)]+=1
                if s: Rm.append((e,n,len(z),z[:300]))
print(C); [print(x) for x in J[:25]]; [print('CALLA',x) for x in Rm[:15]]
