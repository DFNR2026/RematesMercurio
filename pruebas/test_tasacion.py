"""Tasación comercial con inciti (motor/tasacion.py, 24 de Noviembre de 2026). Sin internet y sin cobro. inciti se reemplaza
por respuestas grabadas. Incluye la repetición de la regla v2 sobre las 160 búsquedas reales del 24 de Noviembre.
1 de Diciembre de 2026. Columna Rol avalúo, precio del correo tomado de COSTO_UF y ensayo con el historial de antes de la
corrida real.
Uso python pruebas/test_tasacion.py desde la raíz del proyecto."""
import json
import os
import csv
import sys
import tempfile
from datetime import date
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
os.environ.pop("INCITI_API_KEY", None)
os.environ.pop("TASACION_TOPE", None)
os.environ.pop("TASACION_APAGADA", None)

from motor import tasacion as T  # noqa: E402

T.ESPERA_BUSQUEDA = 0
fallas = 0


def revisar(nombre, condicion, detalle=""):
    global fallas
    if not condicion:
        fallas += 1
    print(("OK    " if condicion else "FALLA ") + nombre, detalle)


class Falsa:
    """inciti de mentira. busquedas[(servicio, calle o rol)] = (estado, resultados). tasaciones = lista de (estado, datos)."""

    def __init__(self, busquedas=None, tasaciones=None):
        self.b = busquedas or {}
        self.t = list(tasaciones or [])
        self.busquedas = 0
        self.llamadas_tasar = []

    def buscar(self, servicio, cuerpo):
        self.busquedas += 1
        k = (servicio, cuerpo.get("rol") or cuerpo.get("street"))
        return self.b.get(k, (404, []))

    def tasar(self, cuerpo):
        self.llamadas_tasar.append(cuerpo)
        return self.t.pop(0) if self.t else (500, {})


def respuesta(uf, clp, pdf="https://ejemplo/informe.pdf"):
    return (200, {"ufValue": 41399.0, "pdfUrl": pdf, "valuation": {"sale": {"propertyValueUF": uf, "propertyValueCLP": clp}}})


def causa(rol, direccion, calle, comuna="Santiago", dir_ok=True, n=1, textos=None):
    props = [{"direccion": direccion, "calle": calle, "comuna": comuna, "dir_ok": dir_ok, "tipo": "calle"}] * n
    return {"rol": rol, "año": "2025", "tribunal": "1° Juzgado Civil de Santiago", "observaciones": "",
            "n_propiedades": n, "_tasar": props, "_textos": textos or ["REMATE ..."]}


DEP = {"rol": "490-279", "address": "NATANIEL COX 223 DP 2007", "useType": "HABITACIONAL", "util": 29, "total": 0,
       "comunaCode": "13101"}
tmp = Path(tempfile.mkdtemp())
MEM, RES = tmp / "tasaciones.csv", tmp / "hoy.json"
HOY = date(2026, 11, 25)

# --- Sin key no hace nada --------------------------------------------------------------------------------------------
c0 = causa("1", "calle Nataniel Cox 223, departamento 2007", "calle Nataniel Cox")
revisar("Sin key no tasa ni agrega columnas", T.tasar_causas([c0], archivo=MEM, resumen=RES) is None and "tas_uf" not in c0)
revisar("Sin key no crea la memoria", not MEM.exists())

# --- Lectura de la dirección del robot y del rol de avalúo -------------------------------------------------------------
p = T.partes_direccion({"direccion": "Avenida Vicuña Mackenna 4927, departamento 2605", "calle": "Avenida Vicuña Mackenna"})
revisar("Dirección con unidad", p == {"calle": "Avenida Vicuña Mackenna", "numero": "4927", "unidad": "departamento 2605"}, str(p))
p = T.partes_direccion({"direccion": "calle Las Acacias 02927", "calle": "calle Las Acacias"})
revisar("Dirección con cero inicial y sin unidad", p == {"calle": "calle Las Acacias", "numero": "02927", "unidad": None}, str(p))
p = T.partes_direccion({"direccion": "Edificio. calle Agustinas 1888, departamento 302 D, block D. Bodega 1",
                        "dir_base": "calle Agustinas 1888, departamento 302 D, block D", "calle": "calle Agustinas"})
revisar("Usa la dirección antes del formato de condominio y corta la unidad en la coma",
        p == {"calle": "calle Agustinas", "numero": "1888", "unidad": "departamento 302 D"}, str(p))
revisar("Calle sin número no se busca", T.partes_direccion({"direccion": "Pasaje Uno s/n", "calle": "Pasaje Uno"}) is None)
revisar("Rol de avalúo impreso", T.rol_avaluo(["... rol de avalúo N° 533-358 de la comuna ..."]) == "533-358")
revisar("Dos roles de avalúo distintos no se usan", T.rol_avaluo(["rol de avalúo 1-2", "rol de avaluo 3-4"]) is None)
revisar("Sin rol de avalúo", T.rol_avaluo(["ROL C-1234-2024"]) is None)
revisar("Códigos de comuna (Santiago, Ñuñoa, Tiltil, Buin)",
        [T.codigo_comuna(x) for x in ("Santiago", "Ñuñoa", "Til Til", "Buín")] == ["13101", "15105", "14203", "16403"])

# --- Con inciti de mentira -------------------------------------------------------------------------------------------
api = Falsa({("get_results_by_address", "Nataniel Cox"): (200, [DEP])}, [respuesta(7160.45, 296432383)])
c1 = causa("10", "calle Nataniel Cox 223, departamento 2007", "calle Nataniel Cox")
r = T.tasar_causas([c1], api=api, hoy=HOY, archivo=MEM, resumen=RES)
revisar("Departamento tasado con valor en UF, pesos e informe",
        c1["tas_uf"] == 7160.45 and c1["tas_clp"] == 296432383 and c1["tas_link"] == "https://ejemplo/informe.pdf", str(c1))
revisar("Pide la tasación con rol, comuna, tipo y metros", api.llamadas_tasar == [
    {"rol": "490-279", "comunaCode": "13101", "propertyType": "departamento", "usefulSquareMeters": 29}], str(api.llamadas_tasar))
mem = T.leer_memoria(MEM)
revisar("La memoria guarda una fila tasada y cobrada", len(mem) == 1 and mem[0]["resultado"] == "tasada" and mem[0]["cobrada"] == "si", str(mem))
revisar("La memoria solo trae los campos del diseño (sin datos de personas)", list(mem[0].keys()) == T.CAMPOS)
revisar("Rol avalúo de la propiedad tasada", c1["tas_rol"] == "490-279", str(c1.get("tas_rol")))
revisar("Resumen del día con 1 pagada", r["pagadas_hoy"] == 1 and json.loads(RES.read_text(encoding="utf-8"))["mes_total"] == 1)

api = Falsa({("get_results_by_address", "Nataniel Cox"): (200, [DEP])}, [respuesta(1, 1)])
c2 = causa("10", "calle Nataniel Cox 223, departamento 2007", "calle Nataniel Cox")
T.tasar_causas([c2], api=api, hoy=date(2026, 12, 2), archivo=MEM, resumen=RES)
revisar("La misma causa no se paga dos veces", not api.llamadas_tasar and c2["tas_uf"] == 7160.45 and not c2["tas_amarilla"])
revisar("Rol avalúo de una tasación reutilizada de la memoria", c2["tas_rol"] == "490-279", str(c2.get("tas_rol")))
revisar("Observación de tasación reutilizada", c2["observaciones"] == "Tasada el 25 de noviembre del 2026 (ver informe).", c2["observaciones"])

api = Falsa({("get_results_by_address", "Nataniel Cox"): (200, [DEP])}, [respuesta(1, 1)])
c3 = causa("99", "calle Nataniel Cox 223, departamento 2007", "calle Nataniel Cox")
T.tasar_causas([c3], api=api, hoy=date(2026, 12, 2), archivo=MEM, resumen=RES)
revisar("Otra causa con la misma propiedad (mismo rol de avalúo) tampoco se paga", not api.llamadas_tasar and c3["tas_uf"] == 7160.45)

api = Falsa({("get_results_by_address", "Nataniel Cox"): (200, [DEP])}, [respuesta(1, 1)])
c4 = causa("10", "calle Nataniel Cox 223, departamento 2007", "calle Nataniel Cox")
T.tasar_causas([c4], api=api, hoy=date(2027, 6, 26), archivo=MEM, resumen=RES)
revisar("Con más de 6 meses no se vuelve a tasar, va en amarillo", not api.llamadas_tasar and c4["tas_amarilla"] and c4["tas_uf"] == 7160.45)
revisar("Rol avalúo también en la tasación antigua", c4["tas_rol"] == "490-279")
revisar("Observación con la antigüedad", c4["observaciones"] ==
        "Esta propiedad se tasó el 25 de noviembre del 2026, hace 7 meses. Se recomienda volver a valorizarla.", c4["observaciones"])

CASA = {"rol": "89-39", "address": "PJ ASTURCON 1588", "useType": "HABITACIONAL", "util": 131, "total": 234, "comunaCode": "14158"}
api = Falsa({("get_results_by_address", "Asturcon"): (200, [CASA])}, [(404, {"error": "sin comparables"})])
c5 = causa("20", "Pasaje Asturcon 1588", "Pasaje Asturcon", comuna="Huechuraba")
T.tasar_causas([c5], api=api, hoy=HOY, archivo=MEM, resumen=RES)
revisar("Casa sin ventas parecidas (404, no se cobra)", c5["tas_uf"] == T.T_SIN_COMPARABLES and c5["tas_clp"] is None)
revisar("La casa pide también los metros de terreno", api.llamadas_tasar[0].get("totalSquareMeters") == 234 and
        api.llamadas_tasar[0]["propertyType"] == "casa", str(api.llamadas_tasar))
revisar("Sin ventas parecidas igual muestra el rol encontrado", c5["tas_rol"] == "89-39", str(c5.get("tas_rol")))
revisar("El 404 queda en la memoria como no cobrado", T.leer_memoria(MEM)[-1]["cobrada"] == "no")

api = Falsa({("get_results_by_address", "Asturcon"): (200, [dict(CASA, rol="89-40")])}, [(500, {})])
c6 = causa("21", "Pasaje Asturcon 1588", "Pasaje Asturcon", comuna="Huechuraba")
T.tasar_causas([c6], api=api, hoy=HOY, archivo=MEM, resumen=RES)
revisar("Falla de inciti en la tasación", c6["tas_uf"] == T.T_FALLA)
revisar("Falla en la tasación igual muestra el rol encontrado", c6["tas_rol"] == "89-40")

api = Falsa()
c7 = causa("30", "calle Apoquindo 3000", "calle Apoquindo", comuna="Las Condes")
c8 = causa("31", "calle Uno 1", "calle Uno", n=2)
c9 = causa("32", "calle Uno 1", "calle Uno", dir_ok=False)
T.tasar_causas([c7, c8, c9], api=api, hoy=HOY, archivo=MEM, resumen=RES)
revisar("Las Condes no se tasa", c7["tas_uf"] == T.T_COMUNA)
revisar("Más de 1 propiedad", c8["tas_uf"] == T.T_VARIAS)
revisar("Dirección no comprobada", c9["tas_uf"] == T.T_DIRECCION)
revisar("Esos tres casos quedan sin rol avalúo", c7["tas_rol"] is None and c8["tas_rol"] is None and c9["tas_rol"] is None)
revisar("Esos tres casos no buscan ni tasan", api.busquedas == 0 and not api.llamadas_tasar)

LOCAL = {"rol": "5-5", "address": "CALLE DOS 10", "useType": "COMERCIO", "util": 50, "total": 80, "comunaCode": "13101"}
api = Falsa({("get_results_by_address", "Dos"): (200, [LOCAL])})
c10 = causa("40", "calle Dos 10", "calle Dos")
T.tasar_causas([c10], api=api, hoy=HOY, archivo=MEM, resumen=RES)
revisar("Lo que calza es comercio, no es casa ni departamento", c10["tas_uf"] == T.T_NO_HAB and not api.llamadas_tasar)
revisar("El rol de un comercio no se muestra", c10["tas_rol"] is None)

api = Falsa({("get_results_by_rol", "533-358"): (200, [dict(DEP, rol="533-358", address="ARTURO PRAT 318 338 DP 1809")])},
            [respuesta(3000, 124000000)])
c11 = causa("50", "calle Arturo Prat 324, departamento 1809", "calle Arturo Prat",
            textos=["... rol de avalúo N° 533-358 ..."])
T.tasar_causas([c11], api=api, hoy=HOY, archivo=MEM, resumen=RES)
revisar("Con rol de avalúo impreso busca por rol (Arturo Prat 324)", c11["tas_uf"] == 3000 and api.llamadas_tasar[0]["rol"] == "533-358")
revisar("Rol avalúo del rol impreso", c11["tas_rol"] == "533-358")

api = Falsa({("get_results_by_address", "Tres"): (None, [])})
c12 = causa("60", "calle Tres 5", "calle Tres")
T.tasar_causas([c12], api=api, hoy=HOY, archivo=MEM, resumen=RES)
revisar("Si inciti no responde la búsqueda, falla del servicio", c12["tas_uf"] == T.T_FALLA and c12["tas_rol"] is None)

# --- Registro de búsquedas sin tasación (2 de Diciembre de 2026) ----------------------------------------------------
OTRA = {"rol": "8-8", "address": "CALLE SEIS 99", "useType": "HABITACIONAL", "util": 60, "total": 100, "comunaCode": "13101",
        "coordenadas": {"lat": 1}}
api = Falsa({("get_results_by_address", "Seis"): (200, [OTRA])})
c15 = causa("70", "calle Seis 12, departamento 4", "calle Seis")
T.tasar_causas([c15], api=api, hoy=HOY, archivo=MEM, resumen=RES)
BUSQ = MEM.with_name(T.NOMBRE_BUSQUEDAS)
filas_b = list(csv.DictReader(open(BUSQ, encoding="utf-8", newline=""))) if BUSQ.exists() else []
f15 = [f for f in filas_b if f["causa"].startswith("70-2025")]
revisar("Una búsqueda no encontrada queda anotada con lo que se buscó y lo que devolvió inciti", len(f15) == 1
        and f15[0]["resultado"] == T.T_NO_ENCONTRADA and f15[0]["motivo"] == "sin calce de número"
        and f15[0]["calle"] == "calle Seis" and f15[0]["numero"] == "12" and f15[0]["unidad"] == "departamento 4"
        and f15[0]["comuna_code"] == "13101" and f15[0]["n_resultados"] == "1" and "CALLE SEIS 99" in f15[0]["resultados"]
        and f15[0]["busquedas"].startswith("A 200 1"), str(f15))
f10 = [f for f in filas_b if f["causa"].startswith("40-2025")]
revisar("Lo que no es casa ni departamento también queda anotado", len(f10) == 1 and f10[0]["resultado"] == T.T_NO_HAB
        and f10[0]["motivo"] == "lo que calza es comercio", str(f10))
revisar("Una falla del servicio, una tasada o Las Condes no se anotan",
        not [f for f in filas_b if f["causa"].split("-")[0] in ("60", "10", "30", "20", "50")], str([f["causa"] for f in filas_b]))
revisar("El registro guarda solo columnas fijas, sin datos de personas", list(filas_b[0].keys()) == T.CAMPOS_BUSQUEDAS
        and "coordenadas" not in BUSQ.read_text(encoding="utf-8"))

os.environ["TASACION_TOPE"] = "1"
api = Falsa({("get_results_by_address", "Cuatro"): (200, [dict(DEP, rol="7-1", address="CUATRO 1")]),
             ("get_results_by_address", "Cinco"): (200, [dict(DEP, rol="7-2", address="CINCO 2")])},
            [respuesta(10, 10), respuesta(20, 20)])
c13, c14 = causa("70", "calle Cuatro 1", "calle Cuatro"), causa("71", "calle Cinco 2", "calle Cinco")
r = T.tasar_causas([c13, c14], api=api, hoy=HOY, archivo=MEM, resumen=RES)
revisar("Tope de tasaciones por corrida", c13["tas_uf"] == 10 and c14["tas_uf"] == T.T_TOPE and r["tope_alcanzado"]
        and len(api.llamadas_tasar) == 1)
revisar("Con el tope alcanzado igual muestra el rol encontrado", c13["tas_rol"] == "7-1" and c14["tas_rol"] == "7-2")
os.environ.pop("TASACION_TOPE")

os.environ["TASACION_APAGADA"] = "1"
api = Falsa()
c15 = causa("80", "calle Seis 1", "calle Seis")
T.tasar_causas([c15], api=api, hoy=HOY, archivo=MEM, resumen=RES)
revisar("Sin memoria de tasaciones no se tasa", c15["tas_uf"] == T.T_FALLA and api.busquedas == 0)
os.environ.pop("TASACION_APAGADA")

# --- Texto del correo de Diego ---------------------------------------------------------------------------------------
revisar("Plan de Diciembre, 0,0348 UF por tasación y 100 en la base", T.COSTO_UF == 0.0348 and T.BASE_PLAN == 100)
lin = T.texto_correo({"fecha": "2026-12-02", "pagadas_hoy": 6, "mes_total": 103, "uf_usada": 41399.0})
revisar("Correo con el plan de Diciembre", lin == ["Hoy se hicieron 6 tasaciones. En diciembre van 103. Las primeras 100 del mes "
        "entran en la base del plan y hoy 3 se cobran aparte. Costo de hoy 3 × 0,0348 = 0,10 UF más IVA, unos $5.100.",
        "En diciembre se cobran aparte 3 tasaciones, 0,10 UF más IVA, unos $5.100."], str(lin))
# Las revisiones de abajo se escribieron con el plan de Noviembre (27 en la base, 0,0371 UF) y se conservan así.
_plan = (T.COSTO_UF, T.BASE_PLAN)
T.COSTO_UF, T.BASE_PLAN = 0.0371, 27
lin = T.texto_correo({"fecha": "2026-11-25", "pagadas_hoy": 6, "mes_total": 30, "uf_usada": 41399.0})
revisar("Correo con cobro aparte", lin[0] == "Hoy se hicieron 6 tasaciones. En noviembre van 30. Las primeras 27 del mes "
        "entran en la base del plan y hoy 3 se cobran aparte. Costo de hoy 3 × 0,0371 = 0,11 UF más IVA, unos $5.500.", lin[0])
revisar("Correo con el total aparte del mes", lin[1] == "En noviembre se cobran aparte 3 tasaciones, 0,11 UF más IVA, unos $5.500.", lin[1])
lin = T.texto_correo({"fecha": "2026-11-25", "pagadas_hoy": 6, "mes_total": 10, "uf_usada": 41399.0})
revisar("Correo dentro de la base del plan", lin == ["Hoy se hicieron 6 tasaciones. En noviembre van 10. Todas las de hoy entran "
                                                     "en la base de 27 del plan, así que hoy no hay cobro aparte."], str(lin))
T.COSTO_UF, T.BASE_PLAN = _plan

_costo = (T.COSTO_UF, T.BASE_PLAN)
T.COSTO_UF, T.BASE_PLAN = 0.035, 27
lin = T.texto_correo({"fecha": "2026-12-05", "pagadas_hoy": 2, "mes_total": 28, "uf_usada": 40000.0})
T.COSTO_UF, T.BASE_PLAN = _costo
revisar("El precio del correo sale de COSTO_UF y no está escrito a mano", "Costo de hoy 1 × 0,035 = 0,04 UF más IVA" in lin[0]
        and "0,0371" not in " ".join(lin), str(lin))
revisar("Precio con hasta 4 decimales", [T._precio(x) for x in (0.0371, 0.035, 0.04, 1.0)] == ["0,0371", "0,035", "0,04", "1"])

# --- La regla v2 sobre las búsquedas reales del 24 de Noviembre de 2026 (sin internet) -------------------------------
datos = json.loads((RAIZ / "pruebas" / "datos_tasacion" / "regla_v2_24nov.json").read_text(encoding="utf-8"))
distintos = []
for f in datos:
    x, como = T.elegir_v2(f["candidatos"], f)
    if como != f["como"] or (x or {}).get("rol") != f["rol"]:
        distintos.append((f["causa"], como, f["como"]))
revisar(f"La regla del robot da lo mismo que la corrida v2 en los {len(datos)} casos con búsqueda", not distintos, str(distintos[:5]))

# --- Excel ------------------------------------------------------------------------------------------------------------
import openpyxl  # noqa: E402
import modulo5_reporte as M5  # noqa: E402

base = {"rol": "1", "año": "2025", "corte": "C.A. de Santiago", "tribunal": "1° Juzgado Civil de Santiago", "demandante": "Banco",
        "demandado": "Pérez", "direccion": "calle Uno 1", "comuna": "Santiago", "fojas": "1", "observaciones": ""}
M5.REPORTES_DIR = str(tmp)
ruta = M5.generar_reporte([dict(base)], metricas={"ediciones": ["2026-11-25"]})
ws = openpyxl.load_workbook(ruta)["Remates"]
cab = [c.value for c in ws[1]]
revisar("Sin tasación el Excel tiene las columnas de siempre (sin Fs. y con Tipo Inmu desde el 1 de Diciembre de 2026)",
        cab == ["ROL", "Año", "Corte", "Tribunal", "Demandante", "Demandado", "Dirección", "Tipo Inmu", "Comuna", "Observaciones"], str(cab))
con = [dict(base, tas_rol="89-39", tas_uf=7160.45, tas_clp=296432383, tas_link="https://ejemplo/informe.pdf", tas_amarilla=False),
       dict(base, rol="2", tas_uf=T.T_NO_ENCONTRADA, tas_clp=None, tas_link=None, tas_amarilla=False),
       dict(base, rol="3", tas_uf=100.5, tas_clp=4000000, tas_link=None, tas_amarilla=True)]
ruta = M5.generar_reporte(con, metricas={"ediciones": ["2026-11-26"]})
ws = openpyxl.load_workbook(ruta)["Remates"]
cab = [c.value for c in ws[1]]
revisar("Con tasación van las cuatro columnas entre Comuna y Observaciones",
        cab[7:] == ["Tipo Inmu", "Comuna", "Rol avalúo", "Valor UF", "Valor CLP", "Informe", "Observaciones"], str(cab))
revisar("Valor UF y Valor CLP centrados en horizontal y vertical, también el texto",
        all(ws.cell(row=i, column=c).alignment.horizontal == "center" and ws.cell(row=i, column=c).alignment.vertical == "center"
            for i in range(2, 5) for c in (11, 12)))
revisar("El rol avalúo va como texto", ws.cell(row=2, column=10).value in ("89-39", None, "")
        and any(ws.cell(row=i, column=10).value == "89-39" for i in range(2, 5)))
revisar("Sin rol la celda queda vacía", sum(1 for i in range(2, 5) if ws.cell(row=i, column=10).value in (None, "")) == 2)
fila = {ws.cell(row=i, column=1).value: i for i in range(2, 5)}
revisar("El valor va como número con formato", ws.cell(row=fila["1"], column=11).value == 7160.45
        and ws.cell(row=fila["1"], column=11).number_format == "#,##0.00")
revisar("El informe es un enlace que dice Ver informe", ws.cell(row=fila["1"], column=13).value == "Ver informe"
        and ws.cell(row=fila["1"], column=13).hyperlink.target == "https://ejemplo/informe.pdf")
revisar("El texto va en la celda del valor", ws.cell(row=fila["2"], column=11).value == "Tasación no encontrada")
revisar("Más de 6 meses en amarillo", ws.cell(row=fila["3"], column=11).fill.fgColor.rgb.endswith("FFFF00")
        and ws.cell(row=fila["3"], column=12).fill.fgColor.rgb.endswith("FFFF00"))
revisar("El rol avalúo no se pinta amarillo", not ws.cell(row=fila["3"], column=10).fill.fgColor.rgb.endswith("FFFF00"))
revisar("El filtro cubre las 14 columnas", ws.auto_filter.ref.startswith("A1:N"), ws.auto_filter.ref)

# --- servidor/diario.py. Memoria de tasaciones en Supabase y correo de Diego (Supabase y Gmail de mentira) -----------
os.environ.setdefault("CORREO_DIEGO", "diego@ejemplo")
from servidor import diario as D  # noqa: E402

nube, subidas, correos = {}, [], []
D.E.existe = lambda remoto: remoto in nube
D.E.bajar = lambda remoto, local: Path(local).write_bytes(nube[remoto])
D.E.subir = lambda local, remoto, tipo="": (subidas.append(remoto), nube.__setitem__(remoto, Path(local).read_bytes()))
D.enviar = lambda para, asunto, cuerpo, adjuntos=None, html=None: correos.append((para, asunto, cuerpo, html))
try:
    nube["estado/tasaciones.csv"] = "fecha,causa\n2026-11-24,1\n".encode("utf-8")
    revisar("Baja la memoria de tasaciones", D.bajar_tasaciones() and D.TASACIONES.read_bytes() == nube["estado/tasaciones.csv"])
    D.subir_tasaciones()
    revisar("Sin cambios no sube nada", subidas == [])
    with open(D.TASACIONES, "a", encoding="utf-8") as f:
        f.write("2026-11-25,2\n")
    D.subir_tasaciones()
    revisar("Con cambios sube la memoria con respaldo de la anterior", len(subidas) == 2 and subidas[0].startswith(f"{D.P}respaldos/tasaciones_antes_")
            and subidas[1] == f"{D.P}estado/tasaciones.csv", str(subidas))
    D.E.existe = lambda remoto: (_ for _ in ()).throw(RuntimeError("caída"))
    revisar("Si no se puede bajar, ese intento no tasa", D.bajar_tasaciones() is False)
    # Desde el 14 de Diciembre de 2026 (Diego) no hay correo aparte de tasaciones. El conteo va en una línea del correo
    # con Excel, que también recibe el abogado, y sin costos.
    from datetime import date as _date
    D.TAS_RESUMEN.write_text(json.dumps({"fecha": _date.today().isoformat(), "pagadas_hoy": 6, "mes_total": 30,
                                         "uf_usada": 41399.0, "reutilizadas": 1}), encoding="utf-8")
    D.correo_excel(Path("Reporte prueba.xlsx"), "Causas nuevas 3. Avisos sin rol 0", incompleto=False)
    cuerpo = correos[-1][2] if correos else ""
    revisar("Un solo correo, el del Excel", len(correos) == 1, str(len(correos)))
    revisar("El correo con Excel trae la línea de tasaciones", "Tasaciones de inciti. Hoy se hicieron 6 tasaciones, en "
            in cuerpo and "van 30. Además, 1 ya estaba tasada y no se pagó de nuevo." in cuerpo, cuerpo[-300:])
    revisar("La línea no trae costos", "UF" not in cuerpo.split("Tasaciones de inciti.")[-1].split("\n")[0] and "$" not in cuerpo)
    correos.clear()
    D.TAS_RESUMEN.write_text(json.dumps({"fecha": "2026-11-25", "pagadas_hoy": 6, "mes_total": 30}), encoding="utf-8")
    D.correo_excel(Path("Reporte prueba.xlsx"), "Causas nuevas 3. Avisos sin rol 0", incompleto=False)
    revisar("Un resumen de otro día no se usa", correos and "Tasaciones de inciti" not in correos[-1][2])
    correos.clear()
    D.TAS_RESUMEN.write_text(json.dumps({"fecha": _date.today().isoformat(), "pagadas_hoy": 0, "mes_total": 30}), encoding="utf-8")
    D.correo_excel(Path("Reporte prueba.xlsx"), "Causas nuevas 3. Avisos sin rol 0", incompleto=False)
    revisar("Sin tasaciones hoy no va la línea", correos and "Tasaciones de inciti" not in correos[-1][2])
    D.TAS_RESUMEN.write_text("no es json", encoding="utf-8")
    revisar("Un resumen dañado no detiene el correo", D.linea_tasaciones() is None)
    revisar("linea_conteo con 1 tasación", T.linea_conteo({"fecha": "2026-12-14", "pagadas_hoy": 1, "mes_total": 14})
            == "Tasaciones de inciti. Hoy se hizo 1 tasación, en diciembre van 14.")
    revisar("linea_conteo con 2 reutilizadas, en plural", T.linea_conteo({"fecha": "2026-12-14", "reutilizadas": 2,
            "mes_total": 14}).endswith("Además, 2 ya estaban tasadas y no se pagaron de nuevo."))
    # Registro de búsquedas sin tasación en Supabase (2 de Diciembre de 2026)
    D.E.existe = lambda remoto: remoto in nube
    subidas.clear()
    D.bajar_busquedas()
    revisar("Sin registro en Supabase se empieza uno nuevo", not D.BUSQ.exists() and D.BUSQ_ANTES.exists())
    D.subir_busquedas()
    revisar("Si no hubo búsquedas sin tasación no sube nada", subidas == [])
    D.BUSQ.write_text("fecha,causa\n2026-12-02,1\n", encoding="utf-8")
    D.subir_busquedas()
    revisar("Si hubo, sube el registro", subidas == [f"{D.P}estado/busquedas_no_encontradas.csv"], str(subidas))
    subidas.clear()
    D.bajar_busquedas()
    revisar("Al día siguiente lo baja", D.BUSQ.read_bytes() == nube[f"{D.P}estado/busquedas_no_encontradas.csv"])
    D.subir_busquedas()
    revisar("Sin cambios no lo vuelve a subir", subidas == [])
    D.E.existe = lambda remoto: (_ for _ in ()).throw(RuntimeError("caída"))
    D.bajar_busquedas()
    D.BUSQ.write_text("otra cosa\n", encoding="utf-8")
    D.subir_busquedas()
    revisar("Si no se pudo bajar, ese intento no lo sube (para no pisarlo)", subidas == [])
    # Historial del ensayo (1 de Diciembre de 2026). Se usa una carpeta temporal para no tocar causas_ojv.xlsx
    _raiz, _modo, _fecha = D.RAIZ, D.MODO, D.FECHA
    D.RAIZ, D.FECHA = tmp, "2026-12-01"
    D.E.existe = lambda remoto: remoto in nube
    nube["estado/causas_ojv.xlsx"] = b"historial de siempre"
    nube["respaldos/causas_ojv_antes_2026-12-01.xlsx"] = b"historial de antes de la corrida real"
    try:
        D.MODO = "ensayo"
        D.bajar_historial()
        revisar("El ensayo usa el historial de antes de la corrida real", (tmp / "causas_ojv.xlsx").read_bytes()
                == b"historial de antes de la corrida real")
        D.MODO = "real"
        D.bajar_historial()
        revisar("El modo real sigue usando el historial de siempre", (tmp / "causas_ojv.xlsx").read_bytes() == b"historial de siempre")
        D.MODO = "ensayo"
        del nube["respaldos/causas_ojv_antes_2026-12-01.xlsx"]
        D.bajar_historial()
        revisar("Ensayo sin respaldo del día usa el historial de siempre", (tmp / "causas_ojv.xlsx").read_bytes() == b"historial de siempre")
    finally:
        D.RAIZ, D.MODO, D.FECHA = _raiz, _modo, _fecha
finally:
    for f in (D.TASACIONES, D.TAS_ANTES, D.TAS_RESUMEN, D.BUSQ, D.BUSQ_ANTES):
        if f.exists():
            f.unlink()

print()
print("RESULTADO.", "TODO OK" if not fallas else f"{fallas} FALLAS")
sys.exit(1 if fallas else 0)
