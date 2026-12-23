"""Tanda 11 (23 de Diciembre de 2026, auditoría integral). Dos viviendas rematadas juntas, embargo tomado como dominio, año pegado,
tribunal cortado o sin número, remate de derechos "respecto del", página sin la cornisa exacta, partes del diario que no se
pudieron leer, juzgado de otra región sin comuna legible, e inciti colgado o con la cuenta rechazada. Sin internet y sin cobro.
Uso python pruebas/test_tanda11.py desde la raíz del proyecto."""
import os
import sys
import tempfile
from datetime import date
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
os.chdir(RAIZ)
os.environ.pop("INCITI_API_KEY", None)
from motor import cortador as C, extraccion as X, filtros as F, tasacion as T  # noqa: E402
import modulo1_mercurio as M  # noqa: E402

fallas = 0


def revisar(nombre, condicion, detalle=""):
    global fallas
    fallas += not condicion
    print(("OK    " if condicion else "FALLA ") + nombre, "" if condicion else detalle)


# 1. Dos viviendas con un solo mínimo
u = F.unidades_juntas
revisar("9083-2024, 912 con 1.114", u("rematará el departamento n° 912 del 9° piso conjuntamente con el departamento N° 1.114 del 11° piso del "
        "edificio. Mínimo $ 186.654.734") == ["departamento 912", "departamento 1114"])
revisar("Lista en plural", u("rematará los departamentos 602 y 603 del edificio. Mínimo") == ["departamento 602", "departamento 603"])
for t in ("rematará el departamento N° 57 del quinto piso y el Estacionamiento N° 45; inscritos el Depto 57 y a fojas 53192. Mínimo",
          "rematará la casa veintidós de la manzana R, que deslinda Norte, con casa veintitrés y casa 8. Mínimo",
          "rematará el departamento 1109 piso 11, Bodega 11 piso 1. Mínimo"):
    revisar("No son dos. " + t[9:45], u(t) == [], u(t))


def causa(corte_texto, color, direccion=None, comuna=None, texto="rematará el inmueble. Mínimo"):
    av = {"texto": texto, "n_remates": 1, "dir_color": color, "edicion": "2026-12-23", "inscripciones": [{"anio": "2010", "fojas": "1"}],
          "direcciones": [{"direccion": direccion, "comuna": comuna, "tipo": "calle", "dir_base": direccion}] if direccion or comuna else None}
    c = {"clave": "1-2024|x", "rol": "1", "año": "2024", "tribunal": corte_texto, "caratula": "Banco X con Y", "avisos": [av], "alertas": []}
    return F.aplicar([{"fecha": "2026-12-23", "causas": [c], "sin_rol": []}], {}, corte_de=lambda t: "C.A. de Santiago" if "Santiago" in t else "C.A. de Talca")


# 2. Juzgado de otra región sin comuna legible
r = causa("Juzgado de Letras de Molina", "rojo")
revisar("Comuna ilegible, a la principal con Observación", len(r["principal"]) == 1 and F.OBS_COMUNA_ILEGIBLE in r["principal"][0]["observaciones"], r)
r = causa("Juzgado de Letras de Molina", "verde", "calle Uno 1")
revisar("El aviso no trae comuna, decide la Corte", not r["principal"] and r["descartados"][0]["motivo"] == "Solo RM", r)
r = causa("Juzgado de Letras de Molina", "rojo", None, "Molina")
revisar("Comuna comprobada fuera de la RM, se descarta", not r["principal"], r)

# 3. La causa con dos viviendas lleva Observación y no se tasa
r = causa("7° Juzgado Civil de Santiago", "verde", "Portugal 451, departamento 912", "Santiago",
          "rematará el departamento 912 conjuntamente con el departamento 1.114. Mínimo")
p = r["principal"][0]
revisar("Observación de las dos", "el departamento 912 y el departamento 1114" in p["observaciones"], p["observaciones"])


class Api:
    busquedas = 0

    def buscar(self, *a):
        raise AssertionError("no tenía que buscar")


tmp = Path(tempfile.mkdtemp())
T.tasar_causas([p], api=Api(), archivo=tmp / "t.csv", resumen=tmp / "r.json")
revisar("No se tasa", T.T_VARIAS in str([v for k, v in p.items() if k.startswith("tas_")]), {k: v for k, v in p.items() if k.startswith("tas_")})

# 4. Inscripción y tribunal
i = X.inscripcion("inscrito a fojas 100 N° 200 del Registro de Propiedad del Año2021. Embargo inscrito a fojas 9592 N° 14705 del Registro de "
                  "Interdicciones y Prohibiciones del año 2025.")["inscripcion"]
revisar("Año pegado y sin el embargo", [(x["fojas"], x["anio"]) for x in i] == [("100", "2021")], i)
i = X.inscripcion("inscrito a fojas 1435 N° 1260 CBR Talagante 2020")["inscripcion"]
revisar("CBR Talagante 2020", i[0]["anio"] == "2020", i)
t = X.tribunal("x" * 370 + " 28° Juzgado Civil de Santiago, Huérfanos 1409")
revisar("La ciudad no se corta en 400", t["tribunal"]["valor"] == "28° Juzgado Civil de Santiago", t)
t = X.tribunal("REMATE TRECE JUZGADO CIVIL DE Santiago, Huérfanos 1409")
revisar("Sin número queda con alerta", t["alertas"] and F.traducir_alerta(t["alertas"][0][1]) == (F.OBS_NUM_JUZGADO, True), t)
revisar("Año máximo del dominio no vence", F._CBR_ANIO_MAX == date.today().year + 1)

# 5. Derechos
revisar("Respecto del departamento", F.remate_de_derechos("se rematarán los derechos respecto del departamento N° 1406. Mínimo") is not None)
revisar("Derechos y acciones del ejecutado", F.remate_de_derechos("rematará los derechos y acciones que el ejecutado tiene en el inmueble. Mínimo") is not None)
revisar("La propiedad con sus bienes comunes no", F.remate_de_derechos("rematará el departamento 12 y los derechos en proporción en los bienes comunes. Mínimo") is None)

# 6. Página sin la cornisa exacta
cuerpo = "REMATE 7° JUZGADO CIVIL DE Santiago. Rol C-1234-2024. El Secretario."
for nombre, texto in (("tres renglones", "otra cosa\n1616\nRemates de\npropiedades\n" + cuerpo), ("un renglón", "otra cosa\n1616 Remates de propiedades\n" + cuerpo)):
    rollo, _ = C.construir_rollo([("F9", texto)])
    revisar("Cornisa en " + nombre, rollo == cuerpo, rollo)
rollo, _ = C.construir_rollo([("F9", cuerpo)])
revisar("Sin cornisa se lee entera", cuerpo in rollo, rollo)

# 7. Partes del diario que faltan
N = "23 de diciembre del 2026"
revisar("Flecha a página que no existe es una falla", M._fallo_flecha("B11 dice que siguen avisos en C8, pero esa página no existe en la edición", N))
revisar("Flecha a cuerpo que no se lee es una falla", M._fallo_flecha("B11 dice que siguen avisos en E3, que está en el cuerpo E. Ese cuerpo no se lee "
        "porque nunca había traído remates. Avise a Diego para volver a leerlo", N))
revisar("Otra alarma sigue como nota", M._fallo_flecha("B11 apunta a C8, pero C8 no confirma que vienen de B11", N) is None)
revisar("Cuerpo que no se pudo pedir", "el cuerpo C del diario" in M._fallo_pagina("No se pudo leer el cuerpo C (completo). respuesta 503", N))


def leer(informe):
    M._leer = lambda f, u: informe
    try:
        M.extraer_mercurio("2026-12-23", dry_run=True)
        return M.obtener_metricas()["fallos"]
    except M.EdicionNoDisponible:
        return "no publicada"


revisar("Edición con todas las páginas ilegibles no es 'no publicada'", isinstance(leer({"rollos": [], "paginas_leidas": 0,
        "alarmas": ["No se pudo leer B1 (X). tiempo agotado"]}), list))
revisar("Edición que no está sigue siendo 'no publicada'", leer({"rollos": [], "paginas_leidas": 0, "alarmas": []}) == "no publicada")
fuente = (RAIZ / "modulo1_mercurio.py").read_text(encoding="utf-8")
revisar("Ningún texto le pide al abogado volver a ejecutar", "uelva a ejecutar" not in fuente)

# 8. inciti colgado o con la cuenta rechazada
T.ESPERA_BUSQUEDA = 0
T.time.sleep = lambda s: None
pedidos = []


def urlopen(req, timeout=0):
    pedidos.append(1)
    raise RESPUESTA


T.urllib.request.urlopen = urlopen
causas = lambda: [{"rol": str(k), "año": "2024", "tribunal": "x", "_textos": [""], "_tasar": [{"direccion": f"calle Uno {k}00, departamento 5", "dir_base": f"calle Uno {k}00, departamento 5",  # noqa: E731
                   "calle": "calle Uno", "comuna": "Santiago", "dir_ok": True, "tipo": "calle"}]} for k in range(1, 9)]
RESPUESTA = TimeoutError()
r = T.tasar_causas(causas(), api=T.Inciti("k"), archivo=tmp / "t2.csv", resumen=tmp / "r2.json")
revisar("inciti colgado, se deja de insistir", len(pedidos) == 6 and r["fallas"] == 8 and r["rechazo"] is None, (len(pedidos), r))
import io  # noqa: E402
import urllib.error  # noqa: E402
pedidos.clear()
RESPUESTA = urllib.error.HTTPError("u", 401, "x", {}, io.BytesIO(b"{}"))
r = T.tasar_causas(causas(), api=T.Inciti("k"), archivo=tmp / "t3.csv", resumen=tmp / "r3.json")
revisar("Cuenta rechazada, un solo pedido", len(pedidos) == 1 and r["rechazo"] == 401, (len(pedidos), r))
T.TIEMPO_MAX = -1
pedidos.clear()
r = T.tasar_causas(causas(), api=T.Inciti("k"), archivo=tmp / "t4.csv", resumen=tmp / "r4.json")
revisar("Pasado el tiempo no se busca más", not pedidos and r["tope_alcanzado"], r)

print("TODO OK" if not fallas else f"{fallas} FALLA(S)")
sys.exit(1 if fallas else 0)
