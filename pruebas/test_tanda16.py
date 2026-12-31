"""Tanda 16 (31 de Diciembre de 2026). Nada ante un árbitro sale en el Excel (decisión de Diego de ese día).

Los de "juez árbitro" ya se eliminaban. Se escapaban los que dicen "TRIBUNAL ARBITRAL" o nombran al árbitro lejos del comienzo.
Una causa civil que lleve pegado un aviso arbitral no se puede perder. No usa internet ni cobra nada.
"""
import os
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
os.chdir(RAIZ)
from motor import filtros as F  # noqa: E402
from motor.edicion import procesar  # noqa: E402
from motor.partidor import es_arbitral, es_partidor  # noqa: E402

fallas = 0


def revisar(nombre, ok, detalle=""):
    global fallas
    if not ok:
        fallas += 1
        print("FALLA", nombre, detalle)


OLIVERO = ("REMATE TRIBUNAL ARBITRAL Marcelo Chandia Peña, con domicilio en Compañía de Jesús N° 1390 Of.902 Santiago, se subastará el viernes 8 de "
           "enero de 2027 a las 15:00 horas, inmueble ubicado en la Comuna de La Granja, inscrito fojas 7854 N° 6019 Registro Propiedad Conservador "
           "Bienes Raíces San Miguel año 2012. Mínimo subasta: $ 54.503.288.- Garantía mediante un vale vista a nombre del juez Arbitro. "
           "Juicio arbitral Rol A-01-2024 ’Olivero con Oliveros’. Bases Remate disposición interesados.")
NOTARIA = ("REMATE CON FECHA 7 DE ENERO de 2027 a las 13:30 horas, en dependencias del Notario Público de la 14° Notaría de Santiago Sergio Rodríguez "
           "Uribe ubicadas en Amunátegui 391 (Amunátegui esquina Compañía), por resolución de fecha 23 de noviembre de 2026 dictada por Sra. Arbitro "
           "Carmen Gloria Antúnez Reed, designada por 1° Juzgado Civil de San Miguel, se rematará calle Fuenzalida Urrejola 1077, La Cisterna. "
           "Mínimo 2.000 UF. Vale vista a nombre de la Sra. Árbitro.")
ONCE = ("REMATE JUDICIAL DE 11 propiedades, martes 27 de octubre de 2026, 16:00 hrs. Casas, departamentos y oficinas desde 291,33 UF. Se rematan: Casa de "
        "José Tomás Ramos N° 254 al 266, Valparaíso, mínimo 5.937,07 UF. Rol N° C-4079-2023, Bravo con Bravo. Juez árbitro partidor Julio Reyes Madariaga.")
CIVIL = ("REMATE 6° JUZGADO CIVIL DE Santiago, Huérfanos 1409, piso 2, se rematará el 20 de enero de 2027, a las 12:00 horas, el departamento N° 125, "
         "calle Claudio Arrau N° 7050, Pudahuel, inscrito a fojas 100 N° 200 del año 2015. Mínimo $ 60.000.000. Causa Rol C-20069-2024, Banco con Pérez. Secretario. ")

for nombre, t in (("Tribunal arbitral", OLIVERO), ("Sra. Arbitro, en una notaría", NOTARIA), ("11 propiedades, árbitro al final", ONCE)):
    revisar(nombre + " se elimina", es_partidor(None, t))
    r = procesar([[("B11", "1616\nRemates de\npropiedades\n" + t)]], "2026-12-31", usar_ia=False)
    x = F.aplicar([r], {}, corte_de=lambda c: "C.A. de Santiago")
    revisar(nombre + " no sale en ninguna tabla", not any(x[k] for k in ("principal", "sin_rol", "descartados", "excluidas_cbr", "apartadas")) and len(r["partidores"]) == 1, x)
revisar("Solo la palabra arbitraje", es_arbitral("REMATE. Centro de Arbitraje, se subastará el inmueble. Mínimo 100 UF"))
revisar("Remate civil sigue", not es_partidor("6° Juzgado Civil de Santiago", CIVIL))
for pegado in (OLIVERO, NOTARIA[90:], ONCE):
    revisar("Civil con uno arbitral pegado detrás no se elimina", not es_arbitral(CIVIL + pegado), pegado[:40])
revisar("Civil que solo dice juez de letras", not es_arbitral("REMATE. Juez de Letras de Colina rematará. Se designó árbitro en otra causa"))
revisar("El Código de Procedimiento Civil no lo salva", es_arbitral("REMATE. El árbitro, según el Código de Procedimiento Civil, rematará. Pago en Banco Estado"))
r = procesar([[("B11", "1616\nRemates de\npropiedades\n" + CIVIL + "\n" + OLIVERO)]], "2026-12-31", usar_ia=False)
revisar("En la misma página queda solo la civil", [c["rol"] for c in r["causas"]] == ["20069"] and not r["sin_rol"], r["causas"])

print("Tanda 16. " + ("BIEN" if not fallas else f"{fallas} FALLAS"))
sys.exit(1 if fallas else 0)
