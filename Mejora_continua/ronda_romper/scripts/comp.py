exec(open(__import__('pathlib').Path.home()/'rr/tr/com.py').read())
out={'filas':{},'av':{},'n':{}}
for e in EDS:
    ro,al=E.paginas_desde_captura(CAPS/e); r=E.procesar(ro,e,cliente=None); t=F.aplicar([r],{})
    out['n'][e]=[r['avisos_cortados'],len(r['partidores']),len(r['voluntarias']),len(r['policia_local']),len(r['no_civiles']),r['ia']['sin_ia'],r['alarmas']]
    for tab in('principal','excluidas_cbr','descartados','apartadas','sin_rol'):
        for x in t[tab]: out['filas'][f"{e}/{x.get('rol')}-{x.get('año')}/{x.get('tribunal')}/{'' if x.get('rol') else x.get('direccion') or x.get('caratula')}"]=[tab]+[x.get(k) for k in('direccion','comuna','observaciones','motivo','cbr_anio')]
    for x in t['terrenos_eliminados']: out['filas'][f'{e}/{x}/']=['eliminado']
json.dump(out,open(B/f'comp_{V}.json','w'),ensure_ascii=False); print(V,len(out['filas']))
