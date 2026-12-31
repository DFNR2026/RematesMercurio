exec(open(__import__('pathlib').Path.home()/'rr/tr/com.py').read())
t=0; mx=0
for e in EDS:
    ro,al=E.paginas_desde_captura(CAPS/e)
    a=time.time(); 
    for p in ro: K.cortar(*K.construir_rollo(p))
    d=time.time()-a; t+=d; mx=max(mx,d)
print(V,'cortar 75 ediciones',round(t,2),'s, peor',round(mx,3))
