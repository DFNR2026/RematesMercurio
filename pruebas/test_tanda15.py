"""Tanda 15 (29 de Diciembre de 2026). Una notificación de la sección 1611 Judiciales salió en el Excel como remate (9000-2026).

B13 decía "MÁS AVISOS EN PÁGINA B14". B14 traía solo la sección 1611 y el programa la leyó entera como si fuera de remates.
No usa internet ni cobra nada. Los textos son los que imprimió El Mercurio ese día, recortados.
"""
import os
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
os.chdir(RAIZ)
from motor import filtros as F  # noqa: E402
from motor.cortador import construir_rollo, cortar, recortar_pagina  # noqa: E402
from motor.edicion import procesar, seccion_cortada  # noqa: E402
from motor.navegacion_logica import Pagina, analizar_pagina, ordenar, otra_seccion  # noqa: E402

fallas = 0


def revisar(nombre, ok, detalle=""):
    global fallas
    if not ok:
        fallas += 1
        print("FALLA", nombre, detalle)


NOTI = ("NOTIFICACIÓN: VIGÉSIMO NOVENO\nJuzgado Civil De Santiago, Huérfanos\nN° 1409, piso 18°, Región Metropolitana.\n"
        "Causa Rol C-9000-2026, ‘Banco de\nCrédito e Inversiones/ Cea’. Juicio Eje-\ncutivo, por resolución de fecha 01/12/2026\n"
        "a folio 28 en el cuaderno principal se or-\ndenó notificar lo siguiente: vengo en presentar demanda en juicio ejecutivo en contra de "
        "la demandada, con domicilio en Comuna de Lo Espejo.\n")
AUGUSTAR = ("NOTIFICACIÓN: 28° JUZGADO CIVIL\nSantiago, causa Rol C-6554-2025, caratulado ‘Augustar Seguros de Vida con Poblete’, ordenó notificar "
            "demanda. Una vez requerido judicialmente, podrá solicitarse remate propiedad hipotecaria por total adeudado.\n")
REMATE = ("REMATE ANTE SEGUNDO JUZGADO\nLetras Antofagasta, San Martin N° 2984, día 13 de enero de 2027, 11:30 horas, remate video conferencia, "
          "inmueble departamento N° D-316, calle Compañía N° 2633, Santiago. Dominio inscrito a fojas 52536 N° 79571 del año 2013, "
          "Conservador de Bienes Raíces de Santiago. Mínimo posturas $64.000.000. Causa ‘Scotiabank / Parra’ Rol N° 548/2025.\n")
B13 = "1611\nJudiciales\nEXTRACTO. 28° JUZGADO CIVIL DE\nSantiago, Rol V-64-2024, posesión efectiva. Mínimo para posturas será el del avalúo.\nMÁS AVISOS ECONÓMICOS\nCLASIFICADOS EN PÁG. B 14\n"
B14 = ("Cerca de la mitad de los trabajadores\nAVISOS ECONÓMICOS CLASIFICADOS VIENEN DE PÁGINA B 13\n1611\nJudiciales\nEXTRACTO. 28° JUZGADO CIVIL DE\nSantiago, Rol V-64-2024, por resolución de 9 de octubre.\n" + AUGUSTAR
       + "1611\nJudiciales\n" + NOTI + "MÁS AVISOS ECONÓMICOS\nCLASIFICADOS EN PÁG. C 7\n")
C7 = ("AVISOS ECONÓMICOS CLASIFICADOS VIENEN DE PÁGINA B 14\n1611\nJudiciales\nEXTRACTO. Causa V-1-2026.\n1612\nRemates\nREMATE CONCURSAL\n"
      "automóvil Mazda.\n1616\nRemates de\npropiedades\n" + REMATE + "1635\nPersonas buscadas\ny cosas perdidas\nSe perdió un perro.\n")


def edicion(b13=B13, b14=B14, c7=C7):
    ps = [analizar_pagina(Pagina(c, n, f"{c}{n}", t)) for c, n, t in
          (("B", 12, "1611\nJudiciales\nNOTIFICACIÓN. Otra causa."), ("B", 13, b13), ("B", 14, b14), ("B", 15, "Noticias"), ("C", 7, c7), ("C", 8, "Noticias"))]
    return ordenar(ps), {p.nombre: p.texto for p in ps}


# 1. La edición del 29 de Diciembre. Solo C7 es de remates, sin alarmas y sin informe incompleto.
r, tx = edicion()
rollos = [[(p.nombre, tx[p.nombre]) for p in x] for x in r.rollos]
revisar("1. Bloque solo con C7", [[n for n, _ in x] for x in rollos] == [["C7"]], r.rollos)
revisar("1. Sin alarmas", r.alarmas == [], r.alarmas)
revisar("1. Queda en las notas", any("B14 trae solo la sección 1611 Judiciales" in n for n in r.notas), r.notas)
revisar("1. No está incompleto", seccion_cortada(rollos, {"B": "2026/12/29 n=15", "C": "2026/12/29 n=12"}) == [])
res = procesar(rollos, "2026-12-29", usar_ia=False)
revisar("1. Solo el 548-2025", [f"{c['rol']}-{c['año']}" for c in res["causas"]] == ["548-2025"], [c["clave"] for c in res["causas"]])

# 2. Aunque la página llegue al bloque, no se lee.
revisar("2. Página de otra sección queda vacía", recortar_pagina(B14, False) == "" and recortar_pagina(B14, True) == "")

revisar("2. Y no marca incompleto", seccion_cortada([[("C7", C7), ("B14", B14)]], {"B": "2026/12/29 n=15", "C": "2026/12/29 n=12"}) == [])

# 3. Lo que protegían las tandas 11 y 13 sigue igual. Remates con el título perdido o página vacía, se lee y se avisa.
sin_titulo = "AVISOS ECONÓMICOS CLASIFICADOS VIENEN DE PÁGINA B 13\n1611\nJudiciales\n" + NOTI + REMATE + "MÁS AVISOS ECONÓMICOS\nCLASIFICADOS EN PÁG. C 7\n"
revisar("3. Remate sin su título no es otra sección", otra_seccion(sin_titulo) is None)
revisar("3. Se lee entera", "548/2025" in recortar_pagina(sin_titulo, False))
r, tx = edicion(b13=B13.replace("1611\nJudiciales\n", "1616\nRemates de\npropiedades\n" + REMATE), b14=sin_titulo)
rollos = [[(p.nombre, tx[p.nombre]) for p in x] for x in r.rollos]
revisar("3. Queda incompleto", "B14" in seccion_cortada(rollos, {"B": "2026/12/29 n=15", "C": "2026/12/29 n=12"}), rollos)
for dano in ("1616", "Remates de propiedades", "Se rematará", "REMATE: 6° JUZGADO CIVIL", "EXTRACTO REMATE JUEZ PARTIDOR"):
    revisar(f"3. Huella {dano}", otra_seccion(B14 + dano) is None)
AUTOS = "\n1612\nRemates\nREMATE JUDICIAL AL MEJOR POSTOR, automóvil Mazda.\n"
revisar("3. Los remates de autos (1612) no son huella", otra_seccion(B14 + AUTOS) == "1611 Judiciales")
revisar("3. Fuera de la 1612 sí", otra_seccion(B14 + AUTOS + "1635\nPersonas buscadas\nal mejor postor") is None)
for primero in ("1° JUZGADO CIVIL DE PUENTE\nAlto, subas-\ntará día 5 noviembre 2026", "AVISO REMATE JUDICIAL. PRIMER\nJuzgado Civil Concepción", "REMATE. ANTE PRIMER JUZGADO\nCivil de Santiago. Rematará, 02 diciembre"):
    revisar("3. Página real con el título borrado", otra_seccion("1611\nJudiciales\n" + primero) is None, primero)
revisar("3. Página sin ninguna sección", otra_seccion("Texto suelto sin título") is None and otra_seccion("") is None)

# 4. Segundo candado. Una notificación impresa dentro de la 1616 (como la 2378-2024 del 6 de Octubre) va a Descartadas.
hoja = "1616\nRemates de\npropiedades\n" + NOTI + REMATE
t = F.aplicar([procesar([[("B7", hoja)]], "2026-10-06", usar_ia=False)], {}, corte_de=lambda x: "C.A. de Santiago")
revisar("4. No sale en la principal", "9000" not in [x["rol"] for x in t["principal"]], t["principal"])
revisar("4. Está en Descartadas con su motivo", [x["motivo"] for x in t["descartados"] if x["rol"] == "9000"] == [F.MOTIVO_NO_REMATE], t["descartados"])
revisar("4. El remate sigue", "548" not in [x["rol"] for x in t["descartados"]], t["descartados"])
un = lambda s: " ".join(s.split())
revisar("4. Notificación que nombra un remate futuro", F.no_es_remate(un(AUGUSTAR)))
revisar("4. Un remate no se descarta", not F.no_es_remate(un(REMATE)))
revisar("4. EXTRACTO NOTIFICACIÓN con Remátese (18936-2024)", not F.no_es_remate("EXTRACTO NOTIFICACIÓN. 19° JUZgado Civil de Santiago. Remátese 11 de noviembre de 2026"))
revisar("4. NOTIFICACIÓN que sí llama a remate", not F.no_es_remate("NOTIFICACIÓN. 19° Juzgado Civil. Se rematará el 11 de noviembre a las 12:00 horas"))
revisar("4. Aviso mal leído no se descarta", not F.no_es_remate("Juzgado Civil de Santiago, Rol C-1-2024, departamento 12"))

print("29 de Diciembre. " + ("BIEN" if not fallas else f"{fallas} FALLAS"))
sys.exit(1 if fallas else 0)
