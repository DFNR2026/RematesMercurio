import sys,os,re,json
from pathlib import Path
os.environ.setdefault('X','1')
sys.path.insert(0,os.path.abspath('t13')); pass
from motor.edicion import paginas_desde_captura, unir_continuaciones
from motor.cortador import construir_rollo, cortar, SECCION_SIGUIENTE
B=Path(sys.argv[1]).resolve()
SEC=re.compile(r"(?m)^\s*(1[5-9]\d\d)\s*\n?\s*([A-ZÁÉÍÓÚ][a-záéíóúñ]+(?:\s+de)?(?:\s*\n?\s*[a-záéíóú]+)?)")
n=0; ini=fin=0
for c in sorted(B.iterdir()):
    if not (c/'navegacion.json').exists(): continue
    rollos,_=paginas_desde_captura(c)
    for r in unir_continuaciones(rollos)[0]:
        n+=1; a=r[0][1]; z=r[-1][1]
        i=re.search(r"1616\s*Remates\s*de\s*propiedades",a,re.I)
        antes=[m.group(1)+' '+re.sub(r'\s+',' ',m.group(2)) for m in SEC.finditer(a[:i.start()])] if i else ['?']
        u=[m for m in re.finditer(r"1616\s*Remates\s*de\s*propiedades",z,re.I)][-1]
        desp=[m.group(1)+' '+re.sub(r'\s+',' ',m.group(2)) for m in SEC.finditer(z[u.end():])]
        av=cortar(*construir_rollo(r))
        o1=any(int(x[:4])<1616 for x in antes if x!='?'); o2=any(int(x[:4])>1616 for x in desp)
        ini+=o1; fin+=o2
        print(c.name,'-'.join(x for x,_ in r),'| antes',antes[-2:],'| después',desp[:2],'|',(av[0].revisar or '')[:50] if av else '-','|',(av[-1].revisar or '')[:50] if av else '-', '' if o1 and o2 else '  <<<<')
print(n,'bloques. Con sección anterior',ini,'Con sección siguiente',fin)
