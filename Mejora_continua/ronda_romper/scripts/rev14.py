exec(open(__import__('pathlib').Path.home()/'rr/tr/com.py').read())
def p(nom,t):
    r=E.procesar([[('B1',t)]],'2026-12-01',usar_ia=False); f=F.aplicar([r],{},corte_de=lambda x:'C.A. de Santiago')
    print(f'{nom:34}',V,[(c['rol'],c['año'],c['tribunal'],[i['fojas'] for a in c['avisos'] for i in a['inscripciones']]) for c in r['causas']],'sin rol',len(r['sin_rol']),'elim',len(r['partidores']+r['voluntarias']+r['policia_local']+r['no_civiles']),'| obs',[x['observaciones'][:70] for x in f['principal']])
A="REMATE. 1° JUZGADO CIVIL DE Santiago, "+"Huérfanos 1409, por videoconferencia de la plataforma Zoom, con los requisitos que fija el tribunal en sus bases. "*3+"rematará el inmueble de calle Uno 1, inscrito a fojas 100 número 200 del año 2010. Mínimo $10.000.000. "
Bt=", rematará el inmueble de calle Dos 2, inscrito a fojas 5 número 6 del año 2011. Mínimo $20.000.000. Rol C-574-2025. Secretaria."
p('H1 telefono',A+"Rol C-1234-2024. Consultas al fono 226955712 JUZGADO LETRAS PEÑAflor"+Bt)
p('H1 RNM',A+"Rol C-1234-2024. Martillero RNM 780 JUZGADO DE LETRAS DE COLINA"+Bt)
p('H2 rol 24',A.replace('Santiago,','Santiago, rol C-11901-24,')+"Bases a@b.cl segundo juzgado civil de San Miguel"+Bt)
p('H3 rol al final',A+"Rol C-1234-2024 5° JUZGADO CIVIL DE SAntiago"+Bt)
p('H3b arbitro',A+"Rol C-1234-2024. SEÑOR JUEZ ÁRBITRO CArlos Munizaga rematará. Mínimo $5.000.000")
p('H4 mayusculas',"REMATE. 1° JUZGADO CIVIL DE Santiago, causa Rol C-1234-2024, caratulado BANCO DE CHILE CON JUEZ PÉREZ, rematará calle Uno 1. Mínimo $10.000.000.")
p('H7 tope 36',A+"Rol C-1234-2024 JUEZ ÁRBITRO JUAN MANUEL VAlenzuela rematará, fojas 59224 N° 52598 año 1991. Mínimo $5.000.000")
PA="REMATE ANTE JUEZ PARTIDOR Pedro Soto, rematará calle Tres 3. Mínimo $9.000.000. Bases a@b.cl "
p('H8 JUZgado',PA+"ANTE EL DÉCIMO TERCER JUZgado Civil de Santiago"+Bt)
p('H8 CAUSA ROL',PA+"CAUSA ROL: C-3459-2020 CARATUlado Banco X con Y, 1° Juzgado Civil de Santiago, rematará calle Dos 2. Mínimo $20.000.000.")
p('H9 rematese',PA+"primer juzgado civil de Santiago, remátese el inmueble. Mínimo $20.000.000. Rol C-574-2025.")
p('H6 partidor legitimo',PA+"Designado por el 21° Juzgado Civil de Santiago, Rol C-17546-2020. Para participar en la subasta se exige 10% del mínimo.")
for t in ('Rol C-39902025-28° Juzgado','Rol C-39902025 - 28 de diciembre','Rol C-39902025/12:00','Rol C-11901-24','Rol C-11901-2O24','Rol C-11901-20 24','Rol C-12019.25','Rol C-39902025. 15 días'): print(V,t,[(x[1],x[2]) for x in K.roles_en(t)])
