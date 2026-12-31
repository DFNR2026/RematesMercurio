exec(open(__import__('pathlib').Path.home()/'rr/tr/arnes.py').read())
from motor.clave import _clave_causa
T=cargar(); usa_texto(); rnd=random.Random(11); tip=defaultdict(list); buenos=[]
for e,a,p,s in T:
    t=a.texto; ex=E._extraer(t,e); tr=(ex['tribunal'] or {}).get('valor')
    if len(a.roles)>1 or a.revisar: continue
    if E.es_partidor(tr,t): tip['partidor'].append((e,a)); continue
    if E.es_voluntaria(a.rol,a.rol_impreso,t): tip['causa voluntaria'].append((e,a)); continue
    if tr and re.search('(?i)polic',tr): tip['Policía Local'].append((e,a)); continue
    if tr and re.search(r'(?i)cobranza\s+laboral|familia|del\s+trabajo',tr): tip['Cobranza, Familia o Trabajo'].append((e,a)); continue
    if t not in SANAS or not a.rol: continue
    CAND[:]=[t]; r=filas(t,e); v=r['f'].get((a.rol,a.anio))
    if not v: continue
    tab=v['tabla']; k={'eliminado':'terreno sin calle','apartadas':'oficina o sitio (tabla aparte)','excluidas_cbr':'excluida por dominio','principal':'principal'}.get(tab)
    if tab=='descartados': k='derechos' if 'derechos' in v['obs'] else 'Banco Estado' if 'Banco' in v['obs'] else 'fuera de la RM' if 'RM' in v['obs'] else None
    if k=='principal' and v['direccion'] and not v['obs']: buenos.append((e,a)); tip['principal'].append((e,a)); tip['ya informada en los 4 días'].append((e,a))
    elif k and k!='principal': tip[k].append((e,a))
print('buenos',len(buenos),{k:len(v) for k,v in tip.items()})
INI=re.compile(r"^\W*(?:EXTRACTO\W+|AVISO\s+(?:DE\s+)?)?REMATE\b\W*")
def fin(t,modo):
    if modo=='correo': return re.sub(r"[\s.’'”\"“,;-]+$",'',t)+' Consultas al correo remates@estudio.cl'
    return re.sub(K.CIERRE.pattern+r'\W*$','',t,flags=re.I).rstrip(" .’'”")   # sin "El Secretario." ni punto
import textwrap
for modo in ('correo','sin cierre'):
    print('\nEL PRIMERO TERMINA',modo)
    for k,v in tip.items():
        n=c=0; w=Counter()
        for e,b in rnd.sample(buenos,150):
            e1,x=rnd.choice(v)
            if (x.rol,x.anio)==(b.rol,b.anio): continue
            for pref in ('sinREMATE',):
                txt=fin(x.texto,modo)+' '+INI.sub('',b.texto); CAND[:]=[x.texto,b.texto]
                hist={}
                if k.startswith('ya'): hist={_clave_causa(x.rol,x.anio,(E._extraer(x.texto,e)['tribunal'] or {}).get('valor')):['2026-11-30']}
                CANDh=filas(b.texto,'2026-12-01'); CAND[:]=[x.texto,b.texto]
                r=filas(txt,'2026-12-01',hist); j=[q for q in juzga(CANDh,r) if q[0]==(b.rol,b.anio)]
                n+=1
                for q in j: w[q[2]]+=1; c+=q[2].startswith('CALLADO')
        print(f'  primero = {k:34} casos {n:4}  la causa buena se pierde callada {c:4}   ',dict(w))
