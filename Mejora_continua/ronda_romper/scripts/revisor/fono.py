from mini import *
col="JUZGADO LETRAS PEÑAflor, ubicado en María Ester Garay 135, Peñaflor, rol C-574-2025, rematará el 17 de diciembre de 2026 el inmueble de calle Uno 32, comuna de Peñaflor, inscrito a fojas 247, Número 209 del Registro de Propiedad del año 2010. Mínimo $15.960.356. Secretaría."
pas('fono partidor','REMATE ANTE JUEZ PARTIDOR, Pedro Soto, remata calle Uno 1, Maipú. Mínimo 1.000 UF. Consultas al fono 226955712 '+col,ia=False)
pas('fono civil','REMATE. 5° JUZGADO CIVIL DE Santiago, rol C-1234-2024, rematará calle Uno 1, Maipú, inscrito fojas 5 N° 6 año 2012. Mínimo 1.000 UF. Consultas al fono 226955712 '+col,ia=False)
pas('fono con punto','REMATE. 5° JUZGADO CIVIL DE Santiago, rol C-1234-2024, rematará calle Uno 1, Maipú, inscrito fojas 5 N° 6 año 2012. Mínimo 1.000 UF. Consultas al fono 226955712. '+col,ia=False)
print({t:F.buscar_corte(t) for t in ('80° Juzgado de Letras de Colina','12° Juzgado de Letras de Peñaflor','Juzgado de Letras de Peñaflor')})
import pickle
civ,el=pickle.load(open('avisos.pkl','rb'))
print('acaban en numero suelto',sum(bool(re.search(r"(?<![\d-])\d[\d ]*$",a[0].rstrip('. '))) and not re.search(r"-(19|20)\d\d$",a[0].rstrip('. ')) for x in (civ+[(e,a) for k,e,a in el]) for a in [x[1]]),'de',len(civ)+len(el))
