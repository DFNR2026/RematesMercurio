exec(open(__import__('pathlib').Path.home()/'rr/tr/comienzos.py').read().split("if __name__")[0])
CL=re.compile(r'JUZGADO|JUEZ|[ÁA]RBITRO|PARTIDOR|REMATE|EXTRACTO|CAUSA|LLAMADO|NOTIFICACI|PARTICION|INMUEBLE|ERRATAS')
for e in EDS:
    ro,al=E.paginas_desde_captura(CAPS/e); r=E.procesar(ro,e,cliente=None); t=F.aplicar([r],{})
    donde={}
    for tab in ('principal','excluidas_cbr','descartados','apartadas'):
        for x in t[tab]: donde[(x['rol'],x['año'])]=(tab,x.get('observaciones') or x.get('motivo') or x.get('cbr_anio'),x.get('direccion'))
    for x in t['terrenos_eliminados']: donde[tuple(str(x).split('|')[0].split('-'))]=('eliminado terreno','','')
    ro2,_=E.unir_continuaciones(ro); vis=set()
    for p in ro2:
        for a in K.cortar(*K.construir_rollo(p)):
            h=E.huella(a.texto)
            if h in vis: continue
            vis.add(h); ex=[s for q,s in comienzos(a.texto) if q>60 and CL.search(s)]
            if ex or len(a.roles)>1:
                tr=(X.tribunal(a.texto)['tribunal'] or {}).get('valor')
                if es_partidor(tr,a.texto) and not a.roles: continue
                print(e,a.paginas[0],[f'{x[1]}-{x[2]}' for x in a.roles],tr,'| pegado:',[x[:34] for x in ex],'|','PARTIDOR elim' if es_partidor(tr,a.texto) else [donde.get((x[1],x[2]),'no esta') for x in a.roles][:2])
