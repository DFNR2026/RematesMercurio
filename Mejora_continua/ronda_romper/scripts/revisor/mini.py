from base import *
import pickle
_c=__import__('functools').lru_cache(999)(F.buscar_corte)
b=pickle.load(open(B/'rev/cortes_t14.pkl','rb'))
civ,el=pickle.load(open('avisos.pkl','rb'))
def g(rol,ini=''):
    return next(a[0] for e in b for r,av in b[e] for a in av if a[1]==rol and a[0].startswith(ini))
def pas(nom,t,fecha='2026-12-01',ia=True):
    r=E.procesar([[('B1',t)]],fecha,usar_ia=ia); f=F.aplicar([r],{},corte_de=_c)
    print(f'[{V}] {nom}. trozos', [(len(x.texto),x.rol,x.texto[:45]) for x in K.cortar(t,[(0,"B1")])])
    print('    elim P/V/L/N',[len(r[k]) for k in('partidores','voluntarias','policia_local','no_civiles')],'alarmas',r['alarmas'])
    for k in ('principal','excluidas_cbr','descartados','sin_rol','apartadas','ya_informadas'):
        for x in f[k]: print('    ',k,{q:x.get(q) for q in('rol','año','tribunal','direccion','comuna','fojas','cbr_anio','observaciones','motivo') if x.get(q)})
    if f['terrenos_eliminados']: print('     terrenos',f['terrenos_eliminados'])
if __name__=='__main__':
    n=sum(bool(re.search(r"\d-(?:19|20)\d\d[.\s’'”]*$",a[0])) for e,a in civ); print('avisos civiles que terminan en su rol',n,'de',len(civ))
    arb=next(a[0] for k,e,a in el if a[0].startswith('ANTE ÁRBITRO DANIEL'))
    A=g('7314','REMATE. 30'); A2=re.sub(r'\s*Secretar[ií]a\.$','',A); print('fin',A2[-60:], '| rol aparece',A2.count('7314'))
    pas('rol final con punto + ANTE ÁRBITRO',A2+' '+arb)
    pas('JUZgado cortado 18383',"ANTE EL JUEZ PARTIDOR Pedro Soto, rematará el inmueble de calle Uno 1, Maipú. Mínimo 1.000 UF. Bases correo pedro@abogados.cl "+g('18383'))
    print(g('18383')[:1800])
