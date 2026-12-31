from mini import *
civ,el=pickle.load(open('avisos.pkl','rb')); 
a=next(x for e,x in civ if x[1]=='35144')[0]; pl=next(x for k,e,x in el if x[1]=='6162')[0].rstrip('. ')
print(pl[-40:]); pas('autos + 35144',pl+' '+a,ia=False)
L="REMATE. 5° JUZGADO CIVIL DE Santiago, rol C-1234-2024, rematará calle Dos 2, comuna de Maipú, inscrito a fojas 5 número 6 del Registro de Propiedad del año 2012. Mínimo 1.000 UF. "+"Los interesados deberán rendir garantía por el 10% mediante vale vista. "*3
for c in ('Consultas a@b.cl, ','Bases aprobadas en autos '):
    pas('largo '+c,L+c+"JUEZ ÁRBITRO PEDRO SOto rematará calle Tres 3, inscrito a fojas 77 número 8 año 1990. Mínimo 5 UF",ia=False)
