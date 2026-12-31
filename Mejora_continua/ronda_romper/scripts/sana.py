exec(open(__import__('pathlib').Path.home()/'rr/tr/com.py').read())
tot=Counter(); tab=Counter(); col=Counter(); cub=[]; t0=time.time(); hs=set()
for e in EDS:
    ro,al=E.paginas_desde_captura(CAPS/e); r=E.procesar(ro,e,cliente=None)
    n=len(r['causas']); tot['avisos']+=r['avisos_cortados']; tot['sin_ia']+=r['ia']['sin_ia']; tot['leidos']+=r['ia']['leidos']
    if r['ia']['sin_ia']==0: cub.append(e)
    for k in ('partidores','voluntarias','policia_local','no_civiles'): tot[k]+=len(r[k])
    if r['ia']['sin_ia']==0:
        t=F.aplicar([r],{})
        for k in ('principal','excluidas_cbr','descartados','sin_rol','apartadas','terrenos_eliminados'): tab[k]+=len(t[k])
        for av in [a for c in r['causas'] for a in c['avisos']]+r['sin_rol']: col[av['dir_color']]+=1; hs.add(E.huella(av['texto']))
print(len(EDS),dict(tot),'\ncon IA completa',len(cub),cub[0],cub[-1],cub,'\n',dict(tab),dict(col),'distintos',len(hs),round(time.time()-t0,1),'s')
