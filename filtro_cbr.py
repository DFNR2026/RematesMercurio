"""Año de corte del dominio (Conservador de Bienes Raíces).

Dominio inscrito desde este año, la causa va a Excluidas. Antes de este año sigue. Sin año legible queda en la tabla principal
con su Observación. La regla vive en motor/filtros.py (_cbr). Hasta el 23 de Diciembre de 2026 este archivo traía además una
función vieja que buscaba el año en el texto del aviso, que nadie usaba y seguía otra regla.
"""

_CBR_ANIO_CORTE = 2019   # hasta el 10 de Noviembre de 2026 era 2020 (pedido de los abogados, deuda muy cerca del valor comercial)
