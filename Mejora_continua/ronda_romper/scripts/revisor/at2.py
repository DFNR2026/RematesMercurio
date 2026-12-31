from mini import *
A="REMATE. 1° JUZGADO CIVIL DE Santiago, rol %s, rematará inmueble de calle Los Alerces 1234, comuna de Ñuñoa, inscrito a fojas 100 número 200 del Registro de Propiedad del año 2010. Mínimo $90.000.000. Bases a@b.cl segundo juzgado civil de San Miguel, rematará calle Uno 32, comuna de San Miguel, inscrito fojas 5 número 6 del Registro de Propiedad del año 2012. Mínimo $5.000.000. Rol C-574-2025."
for x in ('C-11901-24. Se','c-11901-24','C11901-24','C-11901-24','N° 11901-24','C-11901- 24.'): pas('medias '+x,(A%x).replace('Se, rem','Se rem'),ia=False)
part="REMATE ANTE JUEZ PARTIDOR, Pedro Soto, remata calle Uno 1, Maipú, inscrito fojas 9 número 9 año 1995. Mínimo 1.000 UF. Bases "
cv=", ubicado en María Ester Garay 135, rol C-574-2025, rematará el 17 de diciembre de 2026 calle Uno 32, comuna de Peñaflor, inscrito a fojas 247, Número 209 del Registro de Propiedad del año 2010. Mínimo $15.960.356. Secretaría."
civ1="REMATE. 5° JUZGADO CIVIL DE Santiago, rol C-1234-2024, rematará calle Dos 2, Maipú, inscrito fojas 5 N° 6 año 2012. Mínimo 1.000 UF. "
for n,c in (('coma','a@b.cl, '),('torre A','en Bandera 84, torre A '),('con','a@gmail.con ')):
    pas('A_MEDIAS partidor '+n,part+c+"JUZGADO LETRAS PEÑAflor"+cv,ia=False)
    pas('A_MEDIAS civil + arbitro '+n,civ1+'Consultas '+c+"JUEZ ÁRBITRO PEDRO SOto rematará calle Tres 3, inscrito fojas 77 número 8 año 1990. Mínimo 5 UF",ia=False)
pas('A_MEDIAS civil sin remata',part+"a@b.cl, JUZGADO LETRAS PEÑAflor"+cv.replace('rematará el','saldrá a remate el'),ia=False)
for n,h in (('28 sin grado','28 JUZGADO CIVIL SANtiago'),('2DO','2DO JUZGADO CIVIL SANtiago'),('(13°)','DÉCIMO TERCERO (13°) JUZGADO CIvil de Santiago'),('17°CIVIL','17°JUZGADO CIVIL SANtiago')):
    pas('ordinal '+n,part+'a@b.cl '+h+cv,ia=False)
S="REMATE. 1° JUZGADO CIVIL DE Santiago, rol C-1234-2024, rematará %s, inscrito a fojas 100 número 200 del Registro de Propiedad del año 2022. Mínimo $90.000.000."
for x in ('casa C-101-10 del Condominio Los Robles, comuna de Ñuñoa','departamento C-304, bodega C-115/16, comuna de Ñuñoa','departamento C-101 - 45 metros cuadrados, comuna de Ñuñoa','calle Uno 1, plano C-1234-95'): pas('sano '+x[:25],S%x,ia=False)
for m in ('comuna de ÑUÑOA JUEZ ÁRBITRO PEDRO SOto','DEPTO 504 ÑUÑOA JUEZ ÁRBITRO PEDRO SOto'): print(V,m,[x.texto for x in K.cortar('x'*100+' '+m,[(0,'B')])])
