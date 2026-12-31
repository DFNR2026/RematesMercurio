from mini import *
for s in ("780 JUZGADO DE LETRAS DE COLINA, Avenida Interprovincial N° 130, rol C-1-2024","JUZGADO DE LETRAS DE COLINA, Avenida Interprovincial N° 130, rol C-1-2024","1344 5° JUZGADO CIVIL DE SAntiago, rol C-1-2024","140.000.000 5° JUZGADO CIVIL DE SAntiago, rol C-1-2024","$140.000.000 JUZGADO DE LETRAS DE COlina, rol C-1-2024"):
    print(s[:40],'->',(E._extraer(s,'2026-12-01')['tribunal'] or {}).get('valor'))
g1=g('118','REMATE ONLINE')
col="JUZGADO DE LETRAS DE COLINA, Av. Interprovincial N° 130, Colina, rol C-574-2025, rematará el 17 de diciembre de 2026 la propiedad ubicada en calle Uno N° 32, comuna de Colina, inscrito a fojas 247, Número 209 del Registro de Propiedad del año 2010. Mínimo $15.960.356."
pas('780',g1.rstrip('.')+' '+col,ia=False)
pas('fono','REMATE ANTE JUEZ PARTIDOR, Pedro Soto, remata calle Uno 1, Maipú. Mínimo 1.000 UF. Consultas al fono 226955712 '+col,ia=False)
