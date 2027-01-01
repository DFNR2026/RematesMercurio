"""Tanda 18 (1 de Enero de 2027). El N° de la unidad impreso como "N 3" ("departamento N 3 123", rol 9747-2025). No usa internet ni cobra."""
import os
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
os.chdir(RAIZ)
from motor.direccion import resolver, unidad_clave, unidad_en_cifras  # noqa: E402

fallas = 0


def revisar(nombre, obtenido, esperado=True):
    global fallas
    if obtenido != esperado:
        fallas += 1
        print("FALLA", nombre, "| salió", repr(obtenido), "| esperado", repr(esperado))


for t, esperado in (("departamento N 3 123", "departamento N° 123"), ("departamento N° 3", "departamento N° 3"), ("departamento N 3", "departamento N 3"),
                    ("casa 3 12", "casa 3 12"), ("departamento 403", "departamento 403")):
    revisar(f"unidad {t}", unidad_en_cifras(t), esperado)
revisar("las dos formas son la misma unidad", unidad_clave("departamento N 3 123"), unidad_clave("departamento 123"))
revisar("sin unidad", unidad_en_cifras(None), None)


T = ("se subastará departamento N 3 123 del 12 3 piso, la bodega N° 16 y el estacionamiento N° 52, ubicado en calle César Cascabel N° 4387, "
     "comuna Las Condes, Región Metropolitana")
for u in ("departamento N 3 123", "departamento 123"):
    lec = [{"inmuebles": [{"tipo": "calle", "calle": "calle César Cascabel", "numero": "4387", "unidad": x, "comuna": "Las Condes",
                           "frase_direccion": "calle César Cascabel N° 4387", "frase_unidad": "departamento N 3 123", "frase_comuna": "comuna Las Condes"}]}
           for x in ("departamento N 3 123", u)]
    r = resolver(lec, T, 1)
    revisar(f"9747-2025 con {u}", (r["color"], r["inmuebles"][0]["direccion"] if r["color"] == "verde" else None),
            ("verde", "calle César Cascabel 4387, departamento N° 123"))

print("test_tanda18", "BIEN" if not fallas else f"{fallas} FALLA(S)")
sys.exit(1 if fallas else 0)
