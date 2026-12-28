import sys,json,os,hashlib,re
from pathlib import Path
raiz,sal=Path(sys.argv[1]).resolve(),os.path.abspath(sys.argv[2]); B=Path.home()/'auditoria'
sys.path.insert(0,str(raiz)); os.chdir(raiz)
from motor import direccion as DR, filtros as F
from motor.edicion import procesar,paginas_desde_captura
DR.CARPETA_RESPUESTAS=B/'datos/ia'
out={'avisos':{},'filas':{},'alarmas':{},'colores':{}}
for c in sorted((B/'datos/caps').iterdir()):
    ro,_=paginas_desde_captura(c); f=c.name; r=procesar(ro,f,cliente=None)
    out['alarmas'][f]=r['alarmas']; out['colores'][f]=dict(r['ia']['colores'],sin_ia=r['ia']['sin_ia'],cortados=r['avisos_cortados'])
    for av in [a for x in r['causas'] for a in x['avisos']]+r['sin_rol']:
        k=f"{f}/{av['rol']}-{av['anio']}/{hashlib.sha1(re.sub(r'\W+','',av['texto']).encode()).hexdigest()[:8]}"
        out['avisos'][k]={x:av[x] for x in ('tribunal','caratula','n_remates','direcciones','dir_color','alertas','texto')}|{'ins':[[i['fojas'],i['numero'],i['anio']] for i in av['inscripciones']]}
    t=F.aplicar([r],{})
    for tab in ('principal','excluidas_cbr','descartados','sin_rol','apartadas'):
        for x in t[tab]:
            k=f"{f}/{x.get('rol','')}-{x.get('año','')}/{x.get('tribunal','')}"
            out['filas'][k]={'tabla':tab,**{q:x.get(q) for q in ('direccion','comuna','observaciones','motivo','cbr_anio','corte')},'varias':x.get('_varias_unidades') or None}
    for x in t['terrenos_eliminados']: out['filas'][f"{f}/terreno/{x}"]={'tabla':'eliminado'}
json.dump(out,open(sal,'w'),ensure_ascii=False)
from collections import Counter
print(len(out['colores']),'ediciones',len(out['avisos']),'avisos',Counter(v['tabla'] for v in out['filas'].values()), Counter(a['dir_color'] for a in out['avisos'].values()))
