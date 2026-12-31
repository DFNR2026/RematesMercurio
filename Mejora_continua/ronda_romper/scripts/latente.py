exec(open(__import__('pathlib').Path.home()/'rr/tr/com.py').read())
from motor.partidor import es_partidor
vis=set(); C=Counter()
VERB=re.compile(r"\b(?:se\s+)?(?:rematar[áa]n?|subastar[áa]n?|remátese)\b",re.I); MIN=re.compile(r"m[ií]nimo",re.I)
todos={}
for e in EDS:
    ro,al=E.paginas_desde_captura(CAPS/e); ro,_=E.unir_continuaciones(ro)
    for p in ro:
        for a in K.cortar(*K.construir_rollo(p)):
            h=E.huella(a.texto)
            todos.setdefault(h,(e,a))
print('distintos',len(todos))
orden=lambda t:[ (r[1],r[2],r[4]) for r in E.roles_en(t)]
for h,(e,a) in todos.items():
    tr=(X.tribunal(a.texto)['tribunal'] or {}).get('valor'); 
    k=None
    if es_partidor(tr,a.texto): k='partidor'
    elif E.es_voluntaria(a.rol,a.rol_impreso,a.texto): k='voluntaria'
    elif tr and re.search(r'(?i)polic[ií]a\s+local',tr): k='policia'
    elif tr and re.search(r"(?i)cobranza\s+laboral|juzgado\s+de\s+familia|letras\s+del\s+trabajo",tr): k='nociv'
    rs=E.roles_del_aviso(a.texto); nt=len(set(x.start() for x in X._TRIBUNAL.finditer(a.texto)))
    C[(k,'roles',min(len(rs),3))]+=1
    if k and (len(rs)>1 or len(a.texto)>2600):
        print('\n##',e,k,a.rol,a.paginas,'roles',[r[2] for r in rs],'largo',len(a.texto),'tribunales',nt,'\n',a.texto[:260],'\n ...',a.texto[-260:])
for k,v in sorted(C.items(),key=str): print(k,v)
print('\n==== partidores/eliminados con UN rol, donde esta el rol y si nombra juzgado civil')
for h,(e,a) in todos.items():
    tr=(X.tribunal(a.texto)['tribunal'] or {}).get('valor')
    if es_partidor(tr,a.texto) or (tr and re.search(r"(?i)cobranza\s+laboral|juzgado\s+de\s+familia|letras\s+del\s+trabajo|polic[ií]a",tr)):
        rs=K.roles_en(a.texto)
        if rs: 
            m=X._TRIBUNAL.search(a.texto); print(e,a.paginas,tr,rs[0][4],'pos',rs[0][3],'/',len(a.texto),'|',a.texto[:70],'| civil:',[x.group(0)[:50] for x in X._TRIBUNAL.finditer(a.texto)][:3])
