exec(open(__import__('pathlib').Path.home()/'rr/tr/com.py').read())
def avisos(e):
    ro,al=E.paginas_desde_captura(CAPS/e); ro,_=E.unir_continuaciones(ro)
    return [a for p in ro for a in K.cortar(*K.construir_rollo(p))]
for e,pat in (('2026-11-02','C-10-2025'),('2026-11-04','C-10-2025'),('2026-11-13','3-2025'),('2026-11-27','C-574-2025'),('2026-11-29','C-574-2025')):
    for a in avisos(e):
        if re.search(r'(?<!\d)'+re.escape(pat),a.texto): print('\n##',e,pat,a.paginas,'tribunal',X.tribunal(a.texto)['tribunal'],'rev',a.revisar,'\n',a.texto)
print('\n--- en que dias aparece cada rol y como quedo')
for pat in (('10','2025','eñaflor'),('574','2025','olina')):
    for e in EDS:
        ro,al=E.paginas_desde_captura(CAPS/e); r=E.procesar(ro,e,usar_ia=False)
        c=[x['tribunal'] for x in r['causas'] if (x['rol'],x['año'])==pat[:2]]
        d=[a for a in avisos(e) if any((q[1],q[2])==pat[:2] for q in a.roles)]
        if d or c: print(pat,e,'causas',c,'| trozos',[(x.texto[:50],len(x.texto)) for x in d])
