"""Tanda 10 (kaizen de Diciembre de 2026). Remates de derechos a Descartadas, avisos pegados y tasación. Torre del aviso, "DPB 1803", dos números de calle y búsqueda que sigue
hasta elegir. Con respuestas reales de inciti del registro de Diciembre. Sin internet y sin cobro.
Uso python pruebas/test_tanda10.py desde la raíz del proyecto."""
import os
import sys
import tempfile
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
os.environ.pop("INCITI_API_KEY", None)
from motor import tasacion as T  # noqa: E402

T.ESPERA_BUSQUEDA = 0
fallas = 0


def revisar(nombre, condicion, detalle=""):
    global fallas
    if not condicion:
        fallas += 1
    print(("OK    " if condicion else "FALLA ") + nombre, detalle if not condicion else "")


def h(rol, address, util=50, total=0, uso="HABITACIONAL"):
    return {"rol": rol, "address": address, "useType": uso, "util": util, "total": total, "comunaCode": "13101"}


def caso(calle, numero, unidad=None, torre=None, otros=None):
    return {"calle": calle, "numero": numero, "unidad": unidad, "torre": torre, "otros": otros}


def el(res, c):
    x, como = T.elegir_v2(res, c)
    return (x or {}).get("rol"), como


# --- Torre del aviso --------------------------------------------------------------------------------------------------------
for t, e in [("departamento N° 201 del 2° piso, torre B, del conjunto habitacional", "B"),
             ("departamento 807 del piso ocho, de la torre A, denominada", "A"), ("departamento 403 del Edificio I, de la Segunda Etapa", "I"),
             ("departamento 2602, del denominado ‘Edificio B-2’ y la bodega", None), ("del edificio N° 823, con acceso", None),
             ("del Edificio Nueva Real", None), ("torre A y torre B", None), ("sin nada", None)]:
    revisar(f"Torre de '{t[:45]}'", T.torre_aviso([t]) == e, str(T.torre_aviso([t])))

# --- Casos reales de Diciembre ------------------------------------------------------------------------------------------------
SF = [h("1940-152", "SAN FRANCISCO 242 DPA 1803", 30), h("1940-401", "SAN FRANCISCO 242 DPB 1803", 31)]
revisar("9348-2025, B-1803 es DPB 1803", el(SF, caso("calle San Francisco", "242", "Departamento N° B-1803", "B")) == ("1940-401", "elegida"))
AR = [h("5200-194", "ALMIRANTE RIVEROS 01180 A- 201"), h("5200-208", "ALMIRANTE RIVEROS 01180 B- 201"), h("5200-242", "ALMIRANTE RIVEROS 01180 C- 201")]
revisar("2225-2021, torre B", el(AR, caso("calle Almirante Riveros", "01180", "departamento 201", "B")) == ("5200-208", "elegida"))
revisar("2225-2021 sin torre en el aviso no elige", el(AR, caso("calle Almirante Riveros", "01180", "departamento 201"))[0] is None)
revisar("Una torre que el SII no trae no elige otra", el(AR, caso("calle Almirante Riveros", "01180", "departamento 201", "D"))[0] is None)
HO = [h("539-104", "HOLANDA 87 DP 901", 98), h("1537-50", "HOLANDA 901 B 903", 307, 425)]
revisar("15187-2025, Holanda 901 y 903", el(HO, caso("calle Holanda", "901", otros=["903"])) == ("1537-50", "elegida"))
revisar("Holanda 901 sin el segundo número sigue dudosa", el(HO, caso("calle Holanda", "901"))[1].startswith("dudosa"))
AV = [h(f"36-{n}", "CALETERA A.VESPUCIO 1700 DP. 403", m) for n, m in ((44, 66), (74, 66), (254, 49))]
revisar("12684-2025, varios 403 sin torre en el SII no se elige", el(AV, caso("Caletera Américo Vespucio", "1700", "departamento 403", "I"))[0] is None)

# --- "DPA" -----------------------------------------------------------------------------------------------------------------------
JB = [h("60-66", "JUAN DE BARROS 3885 DPA 807")]
JD = JB + [h("60-999", "JUAN DE BARROS 3885 DPD 807", 60)]
c = caso("calle Juan De Barros", "3885", "departamento 807")
revisar("9068-2025, torre A y DPA", el(JD, {**c, "torre": "A"}) == ("60-66", "elegida"))
revisar("DPA sola y sin torre en el aviso sigue como antes", el(JB, c) == ("60-66", "elegida"))
revisar("DPA con otras torres y sin torre en el aviso ya no toma la A", el(JD, c)[0] is None or el(JD, c)[1].startswith("dudosa"), str(el(JD, c)))
revisar("Torre D nunca toma la A", el(JB, {**c, "torre": "D"})[1] != "elegida", str(el(JB, {**c, "torre": "D"})))
ED = [h("1-1", "INDEPENDENCIA EDIF A 4599 DP 1004", 55), h("1-2", "INDEPENDENCIA EDIFB 4599 DP 1004", 65), h("1-3", "AV INDEPENDENCIA BLC 4599 DP 1004", 64)]
revisar("Edificio escrito antes del número (Independencia 4599)", [el(ED, caso("Avenida Independencia", "4599", "departamento 1004", t))[0] for t in "ABC"] == ["1-1", "1-2", "1-3"],
        str([el(ED, caso("Avenida Independencia", "4599", "departamento 1004", t)) for t in "ABC"]))
DD = [h("4-1", "UNO 5 A- 201"), h("4-2", "UNO 5 B- 201"), h("4-3", "UNO 5 D- 201")]
revisar("Torre D escrita 'D- 201'", el(DD, caso("calle Uno", "5", "departamento 201", "D")) == ("4-3", "elegida"), str(el(DD, caso("calle Uno", "5", "departamento 201", "D"))))
revisar("Sin torre en el aviso, 'D- 201' ya no se toma por departamento", el(DD, caso("calle Uno", "5", "departamento 201"))[0] is None)
revisar("Torre D escrita 'DPD 807'", el(JD, {**c, "torre": "D"}) == ("60-999", "elegida"))
revisar("Con la torre en el aviso y el SII sin torre, una sola propiedad vale", el([h("2-2", "PORTUGAL 451 DP 912")], caso("calle Portugal", "451", "departamento 912", "A")) == ("2-2", "elegida"))

# --- Dos números de calle y búsqueda que sigue ------------------------------------------------------------------------------------
p = T.partes_direccion({"direccion": "Avenida Primo de Rivera 727 y 717", "calle": "Avenida Primo de Rivera"})
revisar("Lee los dos números", p == {"calle": "Avenida Primo de Rivera", "numero": "727", "unidad": None, "otros": ["717"]}, str(p))


# --- Búsquedas reales del 21 de Diciembre ------------------------------------------------------------------------------------------
J2 = [h("60-385", "JUAN DE BARROS 3885 DPB 1510", 49), h("60-883", "JUAN DE BARROS 3885 DPD 1510", 49)]
revisar("21097-2023, torre D", el(J2, caso("calle Juan de Barros", "3885", "departamento 1510", "D")) == ("60-883", "elegida"))
LP = [h("6536-41", "LOS PEUMOS 19761 CS D 1", 121, 1916)]
lo = T.loteo_aviso(["calle Los Peumos N° 19.761, que corresponde al sitio N° 01, de la manzana D, de la Primera Etapa"])
revisar("9860-2024, sitio 01 de la manzana D es CS D 1", lo == ["1", "D"] and el(LP, {**caso("calle Los Peumos", "19761"), "loteo": lo}) == ("6536-41", "elegida"), str(lo))
revisar("Otro sitio de la manzana no calza", el(LP, {**caso("calle Los Peumos", "19761"), "loteo": ["2", "D"]})[1] != "elegida")
revisar("Sin sitio en el aviso sigue dudosa", el(LP, caso("calle Los Peumos", "19761"))[1].startswith("dudosa"))


class Falsa:
    def __init__(self, f):
        self.f, self.busquedas, self.hechas, self.tasadas = f, 0, [], []

    def buscar(self, servicio, cuerpo):
        self.busquedas += 1
        self.hechas.append(cuerpo)
        r = self.f(cuerpo)
        return (200, r) if r else (404, [])

    def tasar(self, cuerpo):
        self.tasadas.append(cuerpo)
        return 200, {"ufValue": 41000.0, "pdfUrl": "x", "valuation": {"sale": {"propertyValueUF": 1000.0, "propertyValueCLP": 41000000}}}


def correr(direccion, calle, f, comuna="Santiago", textos=None):
    tmp = Path(tempfile.mkdtemp())
    c = {"rol": "1", "año": "2025", "tribunal": "1° Juzgado Civil de Santiago", "observaciones": "", "n_propiedades": 1,
         "_textos": textos or [], "_tasar": [{"direccion": direccion, "calle": calle, "comuna": comuna, "dir_ok": True, "tipo": "calle"}]}
    api = Falsa(f)
    T.tasar_causas([c], api=api, hoy=date(2026, 12, 23), archivo=tmp / "t.csv", resumen=tmp / "r.json")
    return c, api


c, api = correr("Avenida Primo de Rivera 727 y 717", "Avenida Primo de Rivera",
                lambda q: [h("9-9", "PRIMO DE RIVERA 717", 80, 200)] if q["streetNumber"] == "717" else [])
revisar("Si el primer número no está, busca el segundo", c["tas_uf"] == 1000.0 and api.tasadas[0]["rol"] == "9-9", str(c["tas_uf"]))
c, api = correr("Avenida Independencia 733, departamento B 2005", "Avenida Independencia",
                lambda q: [h("846-1", "AVDA. INDEPENDENCIA 733 DP B 2005")] if q["street"].startswith("Av") and "unitNumber" in q else
                ([h("846-90001", "AVDA INDEPENDENCIA 733", 2, 2, "BIENES COMUNES")] if q["street"].startswith("Av") else []))
revisar("Busca también la calle completa con la unidad", c["tas_uf"] == 1000.0, str((c["tas_uf"], api.hechas)))
c, api = correr("calle Portugal 451, departamento 912", "calle Portugal", lambda q: [h("2-2", "PORTUGAL 451 DP 912")])
revisar("Si la primera búsqueda elige, no busca más", api.busquedas == 1 and c["tas_uf"] == 1000.0)
c, api = correr("calle Uno 5, departamento 9", "calle Uno", lambda q: [h("3-3", "UNO 5 DP 8")])
revisar("Si nada calza no se tasa", c["tas_uf"] == T.T_NO_ENCONTRADA and not api.tasadas)
revisar("Y no repite una búsqueda igual", len({str(sorted(x.items())) for x in api.hechas}) == len(api.hechas))
c, api = correr("Avenida Primo de Rivera 727 y 717", "Avenida Primo de Rivera",
                lambda q: [h("731-1", "AV PRIMO DE RIVERA 717", 0, 622, "SITIO ERIAZO")] if q["streetNumber"] == "717" else [])
revisar("2087-2024, el 717 es un sitio eriazo, no es casa ni departamento", c["tas_uf"] == T.T_NO_HAB and not api.tasadas, str(c["tas_uf"]))

# --- DR1. Remates de derechos (Diego, 21 de Diciembre de 2026) ----------------------------------------------------------------------
from motor.filtros import aplicar, remate_de_derechos  # noqa: E402

for txt, e in [
        ("se rematarán el 6,25% de los derechos sobre la propiedad que le corresponden a Marcela", "Remate de derechos (6,25%)"),
        ("rematase el día 15 de Enero, los derechos de Luis Claudio Valdivia que ascienden al 5% del inmueble", "Remate de derechos (5%)"),
        ("se rematará en pública subasta (segundo remate), derechos sobre el Sitio Número 8 de la manzana B", "Remate de derechos"),
        ("subastará 16 diciembre, derechos equivalentes al 50% sobre departamento N° 11", "Remate de derechos (50%)"),
        ("se rematará el día 6, derechos del demandado, iguales al 50%, en inmueble ubicado", "Remate de derechos (50%)"),
        ("se rematará de manera presencial, cincuenta por ciento de la propiedad ubicada en pasaje Uno 5", "Remate de derechos"),
        ("se rematará la parte y/o derechos de que es dueño don José Muñiz, en el departamento", "Remate de derechos"),
        ("se rematará el departamento 5 y los derechos de que es dueño en proporción al valor de lo adquirido", None),
        ("se rematará el departamento 5, y derechos en los bienes comunes", None),
        ("se rematará el inmueble de calle Uno 5. Mínimo $ 5. Subasta, caución del 10% de la propiedad", None),
        ("se rematará la totalidad de los derechos de don Juan Pérez en el inmueble", None),
        ("se rematará el 100% de los derechos de don Juan Pérez en el inmueble", None),
        ("se rematará Parcela 16 y 0,7408% en el dominio de los terrenos del Tranque", None)]:
    revisar(f"Derechos en '{txt[:60]}'", remate_de_derechos(txt) == e, str(remate_de_derechos(txt)))


def causa_f(texto, alertas=(), n=1):
    a = {"edicion": "2026-12-12", "texto": texto, "n_remates": n, "dir_color": "verde", "inscripciones": [{"fojas": "1", "anio": "2016"}],
         "direcciones": [{"direccion": "calle Uno 5", "comuna": "Lo Espejo", "tipo": "calle", "cita": "", "calle": "calle Uno"}] * n}
    return {"clave": "1-2018|x", "rol": "1", "año": "2018", "tribunal": "9° Juzgado Civil de Santiago", "caratula": "Banco con Pérez",
            "alertas": list(alertas), "avisos": [a]}


def tablas(c, memoria=None):
    r = aplicar([{"fecha": "2026-12-12", "causas": [c], "sin_rol": []}], memoria or {}, corte_de=lambda t: "C.A. de Santiago")
    return [k for k in ("principal", "descartados", "ya_informadas", "excluidas_cbr") if r[k]], r


D = "REMATE 9° JUZGADO CIVIL. Se rematarán el 6,25% de los derechos sobre la propiedad de calle Uno 5. Mínimo $ 1.000."
k, r = tablas(causa_f(D))
revisar("Va a Descartadas con su motivo", k == ["descartados"] and r["descartados"][0]["motivo"] == "Remate de derechos (6,25%)", str(k))
revisar("También si ya estaba informada", tablas(causa_f(D), {"1-2018|x": ["2026-12-11"]})[0] == ["descartados"])
revisar("Un aviso pegado a otro no se descarta por derechos",
        tablas(causa_f(D, ["Corte del aviso dudoso. Dos roles distintos en un mismo trozo y no se encontró dónde partir."]))[0] == ["principal"])
revisar("Una propiedad entera sigue en la principal", tablas(causa_f("Se rematará el inmueble de calle Uno 5. Mínimo $ 1.000."))[0] == ["principal"])

# --- CR1. Avisos pegados ------------------------------------------------------------------------------------------------------------
from motor.cortador import cortar  # noqa: E402

base = "REMATE. 22° JUZGADO CIVIL DE SANTIAGO rematará el departamento 510 de calle Gorbea 2551. Rol C-3923-2025, Juicio Ejecutivo. "
for nombre, seg, n in [
        ("Secretaría.- ANTE VIGÉSIMO SEGUNDO (3923 y 14497, 14 de Diciembre)", "Secretaría.- ANTE VIGÉSIMO SEGUNDO JUZgado Civil Santiago, se rematarán. Rol. C-14497-2024, Secretario.", 2),
        ("EN QUINTO LLAMADO (23100-2024, 12 de Diciembre)", "Secretaria. EN QUINTO LLAMADO SE REMAtará el 18 de diciembre, ante juez partidor Mauricio Cortés.", 2),
        ("EXTRACTO PARA PUBLICACIÓN (12450-2024, 20 de Diciembre)", "Secretaria. EXTRACTO PARA PUBLICACIÓN. Remate Juez Partidor, María Prieto, juicio partición.", 2),
        ("Un cierre normal no se corta", "Secretaría.- Para participar, ante el tribunal, en segundo llamado.", 1)]:
    av = cortar(base + seg, [(0, "B1")])
    revisar(nombre, len(av) == n and av[0].rol == "3923", str([a.texto[:40] for a in av]))

print()
print("TODO OK" if not fallas else f"{fallas} FALLAS")
sys.exit(1 if fallas else 0)
