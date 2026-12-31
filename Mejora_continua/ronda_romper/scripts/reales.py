exec(open(__import__('pathlib').Path.home()/'rr/tr/com.py').read())
Q={('118','2026'),('8703','2020'),('12507','2023'),('10','2025'),('574','2025'),('7314','2015')}
ver={('2026-11-14','118'),('2026-11-26','8703'),('2026-11-07','7314')}
for e in EDS:
    ro,al=E.paginas_desde_captura(CAPS/e); r=E.procesar(ro,e,cliente=None); t=F.aplicar([r],{})
    for tab in ('principal','excluidas_cbr','descartados','apartadas'):
        for x in t[tab]:
            if (x['rol'],x['año']) in Q: print(e,x['rol'],x['tribunal'],tab,'|',x.get('direccion'),'|',x.get('comuna'),'| cbr',x.get('cbr_anio'),'|',x.get('motivo') or x.get('observaciones'))
    for x in t['terrenos_eliminados']:
        if tuple(str(x).split('|')[0].split('-')) in Q: print(e,x,'TERRENO')
    for c in r['causas']:
        for a in c['avisos']:
            if (e,a['rol']) in ver: print('   >>>',a['inscripciones'],a['direcciones'],'\n',a['texto'][:1100],'\n ... ',a['texto'][-700:])
