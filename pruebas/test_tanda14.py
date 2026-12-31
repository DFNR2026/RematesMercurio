"""Tanda 14 (Diciembre de 2026). Ronda de romper a propósito. Avisos pegados que se perdían sin que nadie se enterara.
Sin internet y sin cobro. Uso python pruebas/test_tanda14.py desde la raíz del proyecto."""
import os
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
os.chdir(RAIZ)
from motor import edicion as E, filtros as F  # noqa: E402
from motor.clave import _clave_causa  # noqa: E402
from motor.cortador import cortar, roles_en  # noqa: E402
from motor.partidor import es_partidor  # noqa: E402

fallas = 0


def revisar(nombre, condicion, detalle=""):
    global fallas
    fallas += not condicion
    print(("OK    " if condicion else "FALLA ") + nombre, "" if condicion else detalle)


# Textos del diario (27 de Noviembre, 14 de Noviembre y 11 de Noviembre de 2026), acortados
PARTIDOR = ("REMATE PARTICIONAL. 2 DE DIciembre de 2026. 16:45 hrs. Zoom, Inmueble ubicado en calle Pirineos 0350, Quilicura, Stgo. "
            "Inscrito fs. 37.216, N° 37720, A: 2000. CBR Stgo. Mínimo 1.251 UF, Garantía 10% a todo postor, Partidor José L. Reitze "
            "Lopez. Rol Arbitral P-224-24. Solicitar antecedentes por correo electrónico a Remates@Arbitral.cl")
ARBITRO = ("JUEZ ÁRBITRO JUAN MANUEL VAlenzuela Garrido, liquidación Bobadilla Lagos, martes 24 noviembre 2026, 15:00 horas, Pasaje "
           "Amancai N° 3067, Comuna Maipú, inscrito fojas 59224 N° 52598, año 1991. Mínimo subasta $63.229.278.- Bases Remate "
           "solicitarlas jmvglegal@gmail.com")
COLINA = ("JUZGADO DE LETRAS DE COLINA, Av. Interprovincial N° 130, Colina, en rol Civil C-574-2025,rematará el 17 de diciembre de 2026, "
          "a las 13:00 horas, la propiedad ubicada en calle Uno N° 32, comuna de Colina, inscrito a fojas 247, Número 209 del Registro "
          "de Propiedad del año 2010. Mínimo de posturas: $15.960.356 Demás antecedentes en expediente rol Civil C-574-2025.")


def corta(t):
    return cortar(t, [(0, "B1")])


def procesa(t):
    return E.procesar([[("B1", t)]], "2026-12-01", usar_ia=False)


# 1. El aviso que empieza después de un correo electrónico, sin punto (R1)
av = corta(" ".join((PARTIDOR, ARBITRO, COLINA)))
revisar("Partidor, árbitro y civil pegados por correos son 3 avisos", [a.texto[:12] for a in av] == ["REMATE PARTI", "JUEZ ÁRBITRO", "JUZGADO DE L"], [a.texto[:40] for a in av])
r = procesa(" ".join((PARTIDOR, ARBITRO, COLINA)))
revisar("La causa 574-2025 ya no se elimina con el partidor", [c["rol"] for c in r["causas"]] == ["574"] and len(r["partidores"]) == 2, r["causas"])
revisar("Y sale sin datos del partidor", len(r["causas"][0]["avisos"][0]["inscripciones"]) == 1 if r["causas"] else False)
t = COLINA + " Consultas secretaria@pjud.cl PARTIDOR EDUARDO ESPINOSA G. rematará 26 de noviembre 2026 predio. Mínimo 39.834 UF"
revisar("El partidor que viene detrás se corta", len(corta(t)) == 2 and len(procesa(t)["partidores"]) == 1, [a.texto[:40] for a in corta(t)])
revisar("El (S) de la secretaria queda en su aviso", corta(COLINA + " Secretaria (S) JUEZ ÁRBITRO ARTURO GÓMEZ Tomás rematará")[0].texto.endswith("Secretaria (S)"))
UN_AVISO = [
    "REMATE 28° JUZGADO CIVIL DE Santiago, rematará, Etapas VII, XIII (a), XIV, XV, XVI, XVII, XXXII, XXXIII y XXXIV. Comuna de Colina. Rol C-4401-2025.",
    "REMATE: 19° JUZGADO CIVIL DE Santiago ubicado, zoom.us/j/4022060537?pwd=Y3R AQKCVEW5TWKZBVFBVV3BJNWW0U T09 o en su defecto. Rol C-21754-2024.",
    "REMATE ANTE EL TERCER JUZGADO CIVIL DE SAN Miguel, rematará el inmueble. Rol C-100-2024.",
]
for t in UN_AVISO:
    revisar("Sigue siendo un solo aviso, " + t[-13:], len(corta(t)) == 1, [a.texto[:50] for a in corta(t)])

# Casos del revisor independiente. El número con que termina el aviso anterior no pasa al siguiente
UNO = ("REMATE. 1° JUZGADO CIVIL DE Santiago, " + "Huérfanos 1409, por videoconferencia de la plataforma Zoom, con los requisitos de las bases. " * 3
       + "rematará el inmueble de calle Uno 1, inscrito a fojas 100 número 200 del año 2010. Mínimo $10.000.000. ")
DOS = ", rematará el inmueble de calle Dos 2, inscrito a fojas 5 número 6 del año 2011. Mínimo $20.000.000. Rol C-574-2025. Secretaria."
A_, B_ = ("1234", "1° Juzgado Civil de Santiago", ["100"]), "574"
for nombre, t, segundo in (
        ("teléfono", "Rol C-1234-2024. Consultas al fono 226955712 JUZGADO LETRAS PEÑAflor" + DOS, "Juzgado de Letras de Peñaflor"),
        ("número de martillero", "Rol C-1234-2024. Martillero RNM 780 JUZGADO DE LETRAS DE COLINA" + DOS, "Juzgado de Letras de Colina"),
        ("rol sin punto", "Rol C-1234-2024 5° JUZGADO CIVIL DE SAntiago" + DOS, "5° Juzgado Civil de Santiago"),
        ("árbitro después del rol", "Rol C-1234-2024. SEÑOR JUEZ ÁRBITRO CArlos Munizaga rematará. Mínimo $5.000.000", None),
        ("árbitro de nombre largo", "Rol C-1234-2024 JUEZ ÁRBITRO JUAN MANUEL VAlenzuela rematará, fojas 59224 N° 52598 año 1991. Mínimo $5.000.000", None)):
    c = {x["rol"]: (x["rol"], x["tribunal"], [i["fojas"] for a in x["avisos"] for i in a["inscripciones"]]) for x in procesa(UNO + t)["causas"]}
    esperado = {"1234": A_, **({B_: (B_, segundo, ["5"])} if segundo else {})}
    revisar(f"Termina en {nombre}, cada dato queda en su aviso", c == esperado, c)
t = "REMATE. 1° JUZGADO CIVIL DE Santiago, causa Rol C-1234-2024, caratulado BANCO DE CHILE CON JUEZ PÉREZ, rematará calle Uno 1."
revisar("Mayúsculas en medio de una carátula no cortan", len(corta(t)) == 1, [a.texto for a in corta(t)])
PART = "REMATE ANTE JUEZ PARTIDOR Pedro Soto, rematará calle Tres 3. Mínimo $9.000.000. Bases a@b.cl "
r = procesa(PART + "ANTE EL DÉCIMO TERCER JUZgado Civil de Santiago" + DOS)
revisar("Encabezado cortado dentro de JUZgado", [c["tribunal"] for c in r["causas"]] == ["13° Juzgado Civil de Santiago"] and len(r["partidores"]) == 1, r["causas"])
for t, n in ((UNO + "Consultas a@b.cl, JUEZ ÁRBITRO PEDRO SOto rematará", 2), (UNO + "Bases aprobadas en autos TERCER LLAMADO A REMAte judicial", 2),
             (UNO + "Bases en la página. NOTIFICACIÓN POR AVISOS. EN AUtos arbitrales", 2), (UNO + "Bases a@b.cl DÉCIMO JUZGADO CIvil de Santiago", 2),
             (UNO + "Bases a@b.cl VIGÉSIMO SEGUNDO JUZGADO CIVIL De Santiago", 2), (UNO + "seguido ante TERCER JUZGADO CIvil de Santiago", 1),
             (UNO + "Bases a@b.cl CORPORACIÓN DE LA VIVIENDA Y EL AHORRO DE LOS TRABAJADORES DEL JUEZ Pérez", 1)):
    revisar(f"Termina en {t[len(UNO):][:34]!r}, {n} aviso{'s' * (n > 1)}", len(corta(t)) == n, [a.texto[-60:] for a in corta(t)])
revisar("Un encabezado a menos de 45 letras del comienzo es el mismo aviso", len(corta("EXTRACTO. Por orden del JUEZ ÁRBITRO DON PEDro Soto, rematará")) == 1)
revisar("Un título largo en mayúsculas no corta", len(corta("REMATE 1° JUZGADO CIVIL DE Santiago, Rol C-1-2024. INMUEBLE DEL CONDOMINIO LOS JARDINES DE LA PRIMAVERA DEL SECTOR ORIENTE DEL JUEZ Pérez")) == 1)

# 2. Si no se pudo cortar, la causa civil no se elimina con el otro (R2)
civil = COLINA.replace("JUZGADO DE LETRAS DE COLINA", "Juzgado de Letras de Colina").replace("rol Civil C", "rol C")
r = procesa(ARBITRO + " " + civil)
revisar("Pegado sin encabezado en mayúsculas, no se elimina", len(r["causas"]) == 1 and not r["partidores"], (r["causas"], r["partidores"]))
f = F.aplicar([r], {}, corte_de=lambda x: "C.A. de Santiago")
revisar("Va a la principal y la Observación lo dice", len(f["principal"]) == 1 and "venía pegado a otro (rol 574-2025)" in f["principal"][0]["observaciones"], f)
for nombre, primero in (
        ("voluntaria", "REMATE. 1° Juzgado Civil de Santiago, causa Rol V-50-2024, rematará calle Tres 3. Mínimo $9.000.000. Bases a@b.cl "),
        ("Policía Local", "REMATE. 1° Juzgado de Policía Local de Santiago, Rol 50-2024, rematará calle Tres 3. Mínimo $9.000.000. Bases a@b.cl "),
        ("Cobranza", "REMATE. Juzgado de Cobranza Laboral de Santiago, Rit C-50-2024, rematará calle Tres 3. Mínimo $9.000.000. Bases a@b.cl ")):
    r = procesa(primero + "ante primer juzgado civil de Santiago, remátese el inmueble. Mínimo $20.000.000. Rol C-574-2025.")
    f = F.aplicar([r], {}, corte_de=lambda x: "C.A. de Santiago")
    revisar(f"Pegado a {nombre}, no se elimina y lo dice", len(f["principal"]) == 1 and "574-2025" in f["principal"][0]["observaciones"], f)
    revisar(f"{nombre} sola se elimina como antes", not procesa(primero)["causas"])
r = procesa(PART + "Designado por el 21° Juzgado Civil de Santiago, Rol C-17546-2020. Para participar en la subasta se exige 10% del mínimo.")
revisar("Un partidor que nombra a su juzgado después del mínimo se elimina", len(r["partidores"]) == 1, r["causas"])
r = procesa(PART + "Designado en causa del 21° Juzgado Civil de Santiago, Rol C-17546-2020, que ordenó el remate.")
revisar("Sin un segundo mínimo no hay otro remate", len(r["partidores"]) == 1, r["causas"])
r = procesa(PART + "ante primer juzgado civil de Santiago, remátese. Mínimo $2.000.000. Rol V-57-2025.")
revisar("Si el otro es una voluntaria, se elimina", not r["causas"], r["causas"])
r = procesa(PART + "ante juzgado de letras de cobranza laboral de Santiago, remátese. Mínimo $2.000.000. Rit C-57-2025.")
revisar("Si el otro es de Cobranza, se elimina", not r["causas"], r["causas"])
sano = UNO + "Bases en el 1° Juzgado Civil de Santiago, Rol C-1234-2024, que rematará con el mínimo indicado."
revisar("Un aviso civil sano no lleva la Observación de pegado", E.trae_otro_civil(sano) and not any("pegado" in a for a in procesa(sano)["causas"][0]["alertas"]))
solo = "REMATE: ANTE EL JUEZ PARTIDOR Héctor Estay, designado por el 21° Juzgado Civil de Santiago, Rol C-17546-2020, rematará el inmueble. Mínimo 100 UF."
revisar("Un partidor que nombra al juzgado que lo designó se elimina como antes", len(procesa(solo)["partidores"]) == 1)
revisar("PARTIDOR sin la palabra juez también es partidor", es_partidor(None, "PARTIDOR EDUARDO ESPINOSA G. rematará") and not es_partidor(None, "REMATE 1° Juzgado Civil. PARTIDOR PEDRO SOTO"))


# 3. La salvaguarda de dos roles va antes de derechos, terrenos, tabla aparte y ya informadas (R3)
def pegado(texto, direccion, tipo="calle", comuna="Colina", alerta="Corte del aviso dudoso. Dos roles distintos en un mismo trozo y no se encontró dónde partir.", memoria=()):
    av = {"texto": texto + " Rol C-1-2024. rematará otro inmueble Rol C-2-2024. Mínimo", "n_remates": 1, "dir_color": "verde", "edicion": "2026-12-23",
          "inscripciones": [{"anio": "2010", "fojas": "1"}],
          "direcciones": [{"direccion": direccion, "comuna": comuna, "tipo": tipo, "dir_base": direccion, "cita": direccion}]}
    trib = "1° Juzgado Civil de Santiago"
    c = {"clave": _clave_causa("1", "2024", trib), "rol": "1", "año": "2024", "tribunal": trib, "caratula": "Banco X con Y", "avisos": [av],
         "alertas": [alerta] if alerta else []}
    return F.aplicar([{"fecha": "2026-12-23", "causas": [c], "sin_rol": []}], {c["clave"]: list(memoria)}, corte_de=lambda t: "C.A. de Santiago")


CASOS = {"terreno sin calle": ("rematará", "la parcela número 9", "sin_calle", "Colina", ()),
         "oficina": ("rematará", "calle Uno 1, oficina 3", "calle", "Santiago", ()),
         "derechos": ("rematará el 50% de los derechos sobre el inmueble.", "calle Uno 1", "calle", "Santiago", ()),
         "ya informada": ("rematará", "calle Uno 1", "calle", "Santiago", ("2026-12-22",))}
DONDE = {"terreno sin calle": "terrenos_eliminados", "oficina": "apartadas", "derechos": "descartados", "ya informada": "ya_informadas"}
for nombre, (texto, d, tipo, com, mem) in CASOS.items():
    r = pegado(texto, d, tipo, com, memoria=mem)
    revisar(f"Pegado a {nombre}, a la principal con los dos roles", len(r["principal"]) == 1 and "roles 1-2024 y 2-2024" in r["principal"][0]["observaciones"]
            and (r["principal"][0]["direccion"], r["principal"][0]["comuna"]) == (d, com), r)
    r = pegado(texto, d, tipo, com, alerta=None, memoria=mem)
    revisar(f"Sin nada pegado, {nombre} sigue como antes", len(r[DONDE[nombre]]) == 1 and not r["principal"], r)
r = pegado("rematará", "calle Uno 1", comuna="Valdivia")
revisar("Pegado con comuna de fuera de la RM, a Descartadas como antes", len(r["descartados"]) == 1, r)
r = pegado("rematará", "calle Uno 1", comuna="Valdivia", alerta=E.PEGADO_A_ELIMINADO)
revisar("Si el otro es un partidor, la comuna puede ser suya y no descarta", len(r["principal"]) == 1, r)
# Decisión de Diego del 28 de Diciembre de 2026. El lote de una población se sigue eliminando
r = pegado("rematará", "lote N° 2, de la manzana 1, del conjunto habitacional Alto Lo Planella", "sin_calle", "Puente Alto", alerta=None)
revisar("El lote de una población se elimina como antes", len(r["terrenos_eliminados"]) == 1, r)

# 4. El rol mal impreso no se lee como otro (R5)
for t, esperado in (("Rol C-11901-24", []), ("Rol C-12019-25.", []), ("Rol C-39902025", [("3990", "2025")]), ("Rol C-39902025. 2° Juzgado", [("3990", "2025")]),
                    ("Rol C39902025 - 28° Juzgado", [("3990", "2025")]), ("Rol C-1190-2024", [("1190", "2024")]), ("Rol C-11901-2O24", []), ("Rol C-12019.25", []), ("Rol C-11901.2024", []),
                    ("Rol C-39902025-28° Juzgado", [("3990", "2025")]), ("Rol C-39902025 - 28 de diciembre", [("3990", "2025")]),
                    ("Rol C-39902025/12:00", [("3990", "2025")])):
    revisar(f"{t} da {esperado}", [(x[1], x[2]) for x in roles_en(t)] == esperado, roles_en(t))

for rol in ("rol C-11901-24, ", "rol C-11901-24. ", "Rol N° c-11901-24, ", "Rol C11901-24, ", "Rol C-11901-2O24, ", "Rol C-11901.2024, "):
    t = UNO.replace("Santiago, ", "Santiago, " + rol, 1) + "Bases a@b.cl segundo juzgado civil de San Miguel" + DOS
    f = F.aplicar([procesa(t)], {}, corte_de=lambda x: "C.A. de Santiago")
    revisar(f"{rol.strip()} cuenta como segundo rol", len(f["principal"]) == 1 and "venía pegado a otro" in f["principal"][0]["observaciones"], f)
t = UNO + "casa C-101-10, bodega C-115/16. Rol C-1234-2024."
revisar("La casa C-101-10 no es un rol", "pegado" not in F.aplicar([procesa(t)], {}, corte_de=lambda x: "C.A. de Santiago")["principal"][0]["observaciones"])
t = UNO + "Rol C-1234-2024. Secretaria. Rol C-1234-24"
revisar("El mismo rol escrito con año corto no es otro", "pegado" not in F.aplicar([procesa(t)], {}, corte_de=lambda x: "C.A. de Santiago")["principal"][0]["observaciones"])

print(f"\n{fallas} FALLAS" if fallas else "\nTodo bien")
sys.exit(1 if fallas else 0)
