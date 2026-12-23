"""Tanda 12 (23 de Diciembre de 2026). Corte de Colina, dominio con dos años a cada lado del corte y sitios de una población de
la RM que ya no desaparecen. Sin internet y sin cobro. Uso python pruebas/test_tanda12.py desde la raíz del proyecto."""
import os
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
os.chdir(RAIZ)
from motor import filtros as F  # noqa: E402

fallas = 0


def revisar(nombre, condicion, detalle=""):
    global fallas
    fallas += not condicion
    print(("OK    " if condicion else "FALLA ") + nombre, "" if condicion else detalle)


# 1. Corte de Colina
revisar("Colina es de la Corte de Santiago", F.buscar_corte("Juzgado de Letras de Colina") == "C.A. de Santiago", F.buscar_corte("Juzgado de Letras de Colina"))
for t in ("Juzgado de Letras de Peñaflor", "1° Juzgado de Letras de Melipilla", "2° Juzgado Civil de Puente Alto"):
    revisar(t + " sigue en San Miguel", F.buscar_corte(t) == "C.A. de San Miguel", F.buscar_corte(t))


def causa(anios, direccion="calle Uno 1", comuna="Lampa", tipo="calle", cita=None):
    av = {"texto": "rematará el inmueble. Mínimo", "n_remates": 1, "dir_color": "verde", "edicion": "2026-12-23",
          "inscripciones": [{"anio": a, "fojas": "1"} for a in anios],
          "direcciones": [{"direccion": direccion, "comuna": comuna, "tipo": tipo, "dir_base": direccion, "cita": cita or direccion}]}
    c = {"clave": "1-2024|x", "rol": "1", "año": "2024", "tribunal": "1° Juzgado Civil de Santiago", "caratula": "Banco X con Y",
         "avisos": [av], "alertas": []}
    return F.aplicar([{"fecha": "2026-12-23", "causas": [c], "sin_rol": []}], {}, corte_de=lambda t: "C.A. de Santiago")


# 2. Dominio con dos años (10806-2025)
r = causa(["2018", "2024"])
revisar("2018 y 2024, principal con los dos años", len(r["principal"]) == 1 and "de 2018 y 2024" in r["principal"][0]["observaciones"], r)
r = causa(["2010", "2015"])
revisar("Dos años antes del corte, sin Observación", "inscripciones de dominio" not in r["principal"][0]["observaciones"], r)
r = causa(["2020", "2024"])
revisar("Dos años después del corte, a Excluidas", len(r["excluidas_cbr"]) == 1 and not r["principal"], r)

# 3. Sitios de una población
SITIO = "sitio número quince de la Manzana seis de la Población Batuco II"
r = causa(["2000"], SITIO, "Lampa", "sin_calle")
revisar("12275-2022, a la tabla aparte", len(r["apartadas"]) == 1 and "población" in r["apartadas"][0]["motivo"], r)
r = causa(["2000"], SITIO, "La Ligua", "sin_calle")
revisar("Fuera de la RM se elimina como antes", not r["apartadas"] and len(r["terrenos_eliminados"]) == 1, r)
r = causa(["2000"], "Parcela 21 del Proyecto de Parcelación Talagante", "Talagante", "sin_calle")
revisar("Parcela sin calle se elimina como antes", not r["apartadas"] and len(r["terrenos_eliminados"]) == 1, r)
r = causa(["2000"], "sitio H del plano de la Chacra María Mercedes", "Maipú", "sin_calle")
revisar("Sitio que no es de una población se elimina como antes", not r["apartadas"], r)
r = causa(["2000"], SITIO, "Lampa", "sin_calle", "casa y " + SITIO)
revisar("Si la frase dice casa, a la principal", len(r["principal"]) == 1, r)

print(f"\n{'TODO OK' if not fallas else str(fallas) + ' FALLAS'}")
sys.exit(1 if fallas else 0)
