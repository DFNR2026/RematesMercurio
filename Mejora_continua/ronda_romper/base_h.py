import sys,os,json,re,random,logging,tempfile,shutil,time,hashlib,copy
from pathlib import Path
from datetime import date
V=sys.argv[1]; A=Path.home()/'auditoria/agente'; R=A/V; sys.path.insert(0,str(R)); os.chdir(R)
import socket
def _no(*a,**k): raise OSError('sin internet')
socket.socket.connect=_no
import modulo1_mercurio as M1, modulo5_reporte as M5
from motor import lector_mercurio as L, navegacion_logica as N, direccion as DR, filtros as F
DR.CARPETA_RESPUESTAS=Path.home()/'auditoria/datos/ia'
M1._cliente_haiku=lambda:(None,None)
M1._setup_logging=lambda:Path('x'); M1.log.setLevel(logging.CRITICAL); M1.log.addHandler(logging.NullHandler())
logging.disable(logging.CRITICAL)
CAPS=Path.home()/'auditoria/datos/caps'
tmp=Path(tempfile.mkdtemp(dir=A)); L.CAPTURAS=tmp/'cap'; M5.REPORTES_DIR=str(tmp/'inf')
M1._cargar_causas_historico=lambda:{}
def base(ed):
    c=CAPS/ed; nav=json.loads((c/'navegacion.json').read_text())
    out=[]
    for p in nav['paginas_con_remates']:
        t=(c/p['archivo']).read_text(encoding='utf-8'); g=c/(p['archivo'][:-4]+'.geo.json')
        geo=json.loads(g.read_text()) if g.exists() else None
        m=re.match(r'([A-Z])(\d+)',p['pagina']); out.append([m[1],int(m[2]),p['id'],t,geo])
    return out
def lector(pags,fecha,alarmas=()):
    ps=[]
    for c,n,i,t,g in pags:
        p=N.analizar_pagina(N.Pagina(c,n,i,t)); p.geo=g; ps.append(p)
    r=N.ordenar(ps,sin_leer=L.CUERPOS_SIN_LECTURA)
    car=L.CAPTURAS/fecha
    if car.exists(): shutil.rmtree(car)
    car.mkdir(parents=True)
    if hasattr(L,'guardar_paginas'): rs=L.guardar_paginas(car,ps,r.rollos)
    else:
        rs=[]
        for p in ps:
            if p.cornisas or p.salidas or p.entradas:
                nm=f"{p.cuerpo}{p.numero:02d}_{p.id_pagina}.txt"
                (car/nm).write_text(p.texto,encoding='utf-8',newline=''); (car/nm.replace('.txt','.geo.json')).write_text(json.dumps(p.geo))
                rs.append({'pagina':p.nombre,'archivo':nm})
    inf={'fecha':fecha,'paginas_leidas':len(ps),'paginas_con_remates':rs,'rollos':[[p.nombre for p in x] for x in r.rollos],'alarmas':list(alarmas)+r.alarmas,'notas':r.notas}
    (car/'navegacion.json').write_text(json.dumps(inf,ensure_ascii=False)); return inf
def correr(pags,fecha,excel=True,alarmas=()):
    """devuelve dict con filas, fallos, avisos, rollos"""
    inf=lector(pags,fecha,alarmas)
    M1._leer=lambda f,u:inf
    M1._ultimas_metricas={}
    causas=M1.extraer_mercurio([fecha]); m=M1.obtener_metricas()
    ruta=None
    if excel and m.get('ediciones') and (causas or m.get('sin_rol')): 
        ruta=M5.generar_reporte(causas,metricas=m)
    fil={}
    for x in causas: fil[(x['rol'],x['año'],x['tribunal'])]=('principal',x.get('direccion'),x.get('observaciones'))
    for k in ('excluidos_cbr','descartados','apartadas'):
        for x in m.get(k) or []: fil[(x['rol'],x['año'],x['tribunal'])]=(k,x.get('motivo') or x.get('cbr_anio'),'')
    return {'filas':fil,'sin_rol':[(s['tribunal'],s['caratula'],s['direccion']) for s in m.get('sin_rol') or []],'fallos':m.get('fallos') or [],'notas':m.get('avisos_programa') or [],'rollos':inf['rollos'],'alarmas':inf['alarmas'],'cortados':m.get('avisos_cortados'),'ruta':ruta,'causas':causas,'m':m}
def roles(pags):
    from motor.cortador import roles_en
    s=set()
    for p in pags: s|={(r[1],r[2]) for r in roles_en(re.sub(r'\s+',' ',p[3]))}
    return s
EDS=sorted(x.name for x in CAPS.iterdir())
