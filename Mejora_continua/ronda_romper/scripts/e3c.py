src=open(__import__('pathlib').Path.home()/'rr/tr/e3a.py').read().split("print(Counter(k[0] for k in vis))")[0]; exec(src)
sel=sys.argv[1:]
for (tab,k),(e,x,av) in vis.items():
    if tab=='eliminado' and (k in sel or not sel):
        dias=[q[0] for q in T if f'{q[1].rol}-{q[1].anio}'==k]
        t=av['texto']; d=av['direcciones'][0]; p=t.find(d['cita'] or '~')
        print('\n##',k,e,av['tribunal'],'|',av['caratula'],'| ins',[(i['anio']) for i in av['inscripciones']],'| comuna',d['comuna'])
        print('  frase:',d['cita'][:300]); print('  aviso:',t[max(0,p-60):p+len(d['cita'])+430])
        otros=[q for q in vis if q[1]==k]; print('  tablas:',otros)
