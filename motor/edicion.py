"""Motor nuevo del Mercurio (etapa B del traspaso, 17 de Octubre de 2026). De las páginas de una edición a las causas
agrupadas por rol. Sin filtros de negocio (eso es la etapa C) y sin Excel (etapa D).

Pasos.
1. Cada rollo de páginas (lo que entrega el lector, en orden de lectura) se une en un solo texto y se corta por aviso,
   con código y sin IA (motor.cortador). Si hay dos rollos (B y G los viernes) se unen sin duplicar por la huella del texto.
2. Cuadre. Cada rol que el código encuentra en el texto debe quedar dentro de algún aviso. Si no, la edición lleva alarma.
3. Cada aviso pasa por la extracción por código (tribunal, inscripción con su año, carátula, cantidad de remates).
4. Los avisos de juez partidor, juez árbitro o partición se eliminan (decisión de Diego). Solo se cuentan.
5. La dirección y la comuna las lee Haiku (motor.direccion), con doble lectura y la frase comprobada por código.
   Primero las respuestas guardadas en ia_respuestas. Si Haiku no responde, el aviso queda sin dirección y con alerta.
   Nunca se cae la corrida por la IA.
6. Los avisos con rol se agrupan en causas con la llave _clave_causa (rol-año más tribunal). Los sin rol van aparte.

Piezas copiadas sin cambios de lógica desde D:\\Agendar_Remates. huella y unir_rollos (motor\\procesar_edicion.py),
roles_del_aviso y alarma_cuadre (motor\\republicaciones.py), _n_remates (motor\\procesar_edicion.py).
"""
from __future__ import annotations

import json
import re
from pathlib import Path

from motor.cortador import construir_rollo, cortar, roles_en
from motor.navegacion_logica import otra_seccion
from motor.orden_columnas import leer_pagina
from motor.extraccion import tribunal as leer_tribunal, inscripcion, caratula, minimo_y_costas
from motor.partidor import es_partidor
from motor.clave import _clave_causa
from motor import direccion as DR
from motor import conjunto as CJ

# Dólares por millón de tokens de Claude Haiku 5.5, verificados por Agendar_Remates el 16 de Octubre de 2026
# (pruebas\\medir_direccion.py). Solo para la hoja Resumen.
PRECIO_HAIKU = {"entrada": 0.10, "salida": 0.50, "cache_lectura": 0.01, "cache_escritura": 0.125}
DIR_NO_LEIDA = "Dirección no leída. La IA no respondió para este aviso. Revisa el aviso."
CUADRE_ALARMA = "Cuadre. "


# --- Copiado de Agendar_Remates (procesar_edicion.py) -------------------------------------------------------------
def huella(texto: str) -> str:
    """Solo letras y números en minúscula. Ignora espacios, guiones y signos, que cambian entre la lectura de B y la de G
    (2026-10-09. 7 de 127 avisos con diferencias de espacios, 127 de 127 iguales con esta huella)."""
    return re.sub(r"[\W_]+", "", texto.lower())


def unir_rollos(cortados: list) -> tuple:
    """cortados = [avisos del cortador por rollo], en el orden de la navegación. El primero es el principal.
    Un aviso de otro rollo con gemelo (misma huella) en el principal no se carga, solo se cuenta. Las repeticiones se
    cuentan, así dos avisos iguales de verdad no se funden en uno. Un aviso sin gemelo se carga después de los del
    principal, con alerta. Si los gemelos imprimen el rol distinto, el aviso del principal lleva una alerta.
    Devuelve (avisos, alertas_extra {orden: [(tipo, texto)]}, resumen)."""
    avisos = list(cortados[0])
    alertas, resumen = {}, []
    for k, otro in enumerate(cortados[1:], start=2):
        libres = {}
        for a in avisos:                # Tanda 6, B2. El gemelo se busca en todo lo ya cargado, no solo en el primer bloque
            libres.setdefault(huella(a.texto), []).append(a)
        unidos = espacios = 0
        solos = []
        for b in otro:
            gem = libres.get(huella(b.texto))
            if gem:
                a = gem.pop(0)
                unidos += 1
                espacios += a.texto != b.texto
                if (a.rol_impreso or "") != (b.rol_impreso or ""):
                    alertas.setdefault(a.orden, []).append(("revisar_lectura",
                        f"El cuerpo {b.paginas[0][0]} imprime este rol distinto ({b.rol_impreso}, aquí {a.rol_impreso}). Revisa el aviso en la página."))
            else:
                solos.append(b)
        for b in solos:
            b.orden = len(avisos) + 1
            avisos.append(b)
            alertas.setdefault(b.orden, []).append(("revisar_lectura",
                f"Aviso que solo aparece en el cuerpo {b.paginas[0][0]}. No tiene gemelo en el cuerpo {cortados[0][0].paginas[0][0]}."))
        c1, c2 = cortados[0][0].paginas[0][0], otro[0].paginas[0][0] if otro else "?"
        resumen.append(f"Cuerpo {c2} repite al {c1}. {unidos} de {len(otro)} avisos unidos por huella del texto. "
                       f"{espacios} con diferencias de espacios. {len(solos)} solo en {c2}.")
    return avisos, alertas, resumen


def unir_continuaciones(rollos: list) -> tuple:
    """Ciclo 2, tanda 6, arreglo B1. Si un bloque termina con una palabra cortada y el siguiente empieza en minúscula, el
    diario siguió la sección en otro cuerpo sin la flecha "MÁS AVISOS" (13 de Noviembre de 2026, B11 sigue en C8 y el
    aviso 1445-2024 quedó partido en dos). Los dos bloques se leen como uno, solo si al unirlos sale exactamente un aviso
    menos. Devuelve (rollos, notas)."""
    out, notas = [], []
    for paginas in rollos:
        if not paginas:
            continue
        if out:
            ant, este = cortar(*construir_rollo(out[-1])), cortar(*construir_rollo(paginas))
            if (ant and este and "termina con una palabra cortada" in ant[-1].revisar
                    and "empieza en minúscula" in este[0].revisar):
                juntos = list(out[-1]) + list(paginas)
                if len(cortar(*construir_rollo(juntos))) == len(ant) + len(este) - 1:
                    notas.append(f"El bloque que empieza en {paginas[0][0]} continúa al que empieza en {out[-1][0][0]} "
                                 "(un aviso quedó cortado entre los dos). Se leen como un solo bloque.")
                    out[-1] = juntos
                    continue
        out.append(list(paginas))
    return out, notas


# Tanda 13 (27 de Diciembre de 2026). En 75 ediciones (86 bloques) la sección 1616 viene siempre después de otra ("1611 Judiciales",
# "1612 Remates") y termina en otra ("1630 Propuestas", "1635 Personas buscadas"), salvo que se acabe en la última hoja del cuerpo.
_CORNISA_1616 = re.compile(r"1616\s*Remates\s*de\s*propiedades", re.I)
_SECCION_ANTES = re.compile(r"(?m)^\s*16(?:0\d|1[0-5])\s*\n?\s*[A-ZÁÉÍÓÚ][a-záéíóúñ]+")
_SECCION_DESPUES = re.compile(r"(?m)^\s*16(?:1[7-9]|[2-9]\d)\s*\n?\s*[A-ZÁÉÍÓÚ][a-záéíóúñ]+")


def seccion_cortada(rollos: list, cuerpos: dict) -> list:
    """Páginas donde la sección parece cortada, porque a un bloque le falta el comienzo o el final y en ese cuerpo hay una hoja
    más hacia ese lado. Es lo que queda si una página de remates llega vacía o sin su cornisa. rollos = salida de
    paginas_desde_captura. cuerpos = {"B": "2026/12/22 n=12"} de navegacion.json. Un bloque sin final y otro sin comienzo son la
    misma sección que sigue en otro cuerpo sin flecha (13 de Noviembre), y no se avisa. Ese salto sale siempre de la penúltima hoja
    (4 de 4). Si sale de antes, se perdió la página de entremedio."""
    sin_comienzo, sin_final, sin_titulo, salta = [], [], [], True
    for r in rollos:         # antes de unir_continuaciones, que puede juntar por casualidad dos páginas con una perdida entremedio
        (n1, t1), (n2, t2) = r[0], r[-1]
        # Una página que está en el bloque solo por una flecha verdadera y llegó vacía o sin el título (B15 a C8, 1 de Septiembre)
        sin_titulo += [n for n, t in r if not _CORNISA_1616.search(t) and not otra_seccion(t)]      # tanda 15
        marcas = list(_CORNISA_1616.finditer(t1))
        if marcas and int(n1[1:]) > 1 and not _SECCION_ANTES.search(t1[:marcas[0].start()]):
            sin_comienzo.append(n1)
        marcas = list(_CORNISA_1616.finditer(t2))
        hojas = re.search(r"n=(\d+)", str((cuerpos or {}).get(n2[0]) or ""))
        if marcas and hojas and int(n2[1:]) < int(hojas.group(1)) and not _SECCION_DESPUES.search(t2[marcas[-1].end():]):
            sin_final.append(n2)
            salta = salta and int(n2[1:]) >= int(hojas.group(1)) - 1
    otro_cuerpo = {x[0] for x in sin_comienzo}.isdisjoint(x[0] for x in sin_final)
    pares = min(len(sin_comienzo), len(sin_final)) if otro_cuerpo and salta else 0
    return sin_titulo + sin_final[pares:] + sin_comienzo[pares:]


def _n_remates(ex: dict) -> int:
    mi = ex.get("minimo") or {}
    return len(mi["lista"]) if mi.get("lista") else 1


# --- Copiado de Agendar_Remates (republicaciones.py) --------------------------------------------------------------
def roles_del_aviso(texto: str) -> list:
    """Roles distintos que imprime el aviso, en orden, como (numero, anio, impreso)."""
    vistos, out = set(), []
    for r in roles_en(texto):
        if (r[1], r[2]) not in vistos:
            vistos.add((r[1], r[2])); out.append((r[1], r[2], r[4].strip()))
    return out


def alarma_cuadre(roles_texto: set, avisos: list) -> str | None:
    """Roles del texto de la sección que no quedaron dentro de ningún aviso (texto que se perdió al cortar)."""
    dentro = set()
    for a in avisos:
        dentro |= {(r[0], r[1]) for r in roles_del_aviso(a.texto)}
    faltan = sorted(roles_texto - dentro)
    if not faltan:
        return None
    return (f"{CUADRE_ALARMA}{len(faltan)} rol{'es' if len(faltan) > 1 else ''} del texto no quedaron dentro de ningún aviso "
            f"({', '.join(f'{n}-{a}' for n, a in faltan[:5])}). Revisa la página.")


# --- Entrada desde capturas ----------------------------------------------------------------------------------------
# Caracteres invisibles que Excel no acepta. Uno solo en una carátula cortaba el informe del día.
_INVISIBLES = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\ufffe\uffff]")


def paginas_desde_captura(carpeta: Path) -> tuple[list, list]:
    """Lee la carpeta que guarda el lector (navegacion.json y el texto de cada página). Devuelve (rollos, alarmas del
    lector). Cada rollo es [(nombre, texto ordenado por la posición impresa)]."""
    carpeta = Path(carpeta)
    nav = json.loads((carpeta / "navegacion.json").read_text(encoding="utf-8"))
    por_nombre = {p["pagina"]: p for p in nav["paginas_con_remates"]}
    alarmas, rollos = list(nav.get("alarmas") or []), []
    for r in nav["rollos"]:
        # Una página que falta no bota el informe del día. Se sigue con las demás y se avisa (27 de Diciembre de 2026).
        alarmas += [f"No se pudo leer {n} (no quedó guardada en la captura)" for n in r if n not in por_nombre]
        rollos.append([(n, _INVISIBLES.sub("", leer_pagina(carpeta / por_nombre[n]["archivo"]))) for n in r if n in por_nombre])
    return [r for r in rollos if r], alarmas


# --- Proceso de una edición ------------------------------------------------------------------------------------------
def _extraer(texto: str, fecha: str) -> dict:
    """Solo lo que usa el Mercurio, sacado por código. NO se usa extraccion.extraer(), porque su regla de "dos fechas,
    avisos pegados" es de la agenda y borra el tribunal cuando el aviso trae una segunda fecha (6 de Agosto, 3 de 3 falsas
    alarmas, 17 de Octubre). El Mercurio no usa fechas. Los avisos pegados de verdad los vigila la revisión de dos roles."""
    tr, ins, ca, mi = leer_tribunal(texto), inscripcion(texto, fecha), caratula(texto), minimo_y_costas(texto)
    return {"tribunal": tr["tribunal"], "inscripcion": {"lista": ins["inscripcion"], "clave": ins["clave"]},
            "caratula": ca["caratula"], "minimo": mi["minimo"], "alertas": tr["alertas"] + ins["alertas"] + ca["alertas"]}


def _direccion(texto: str, n: int, cliente, ia: dict) -> tuple:
    """(direcciones o None, color, alertas). Primero lo guardado. Sin respuesta y sin Haiku, el aviso queda sin
    dirección con su alerta."""
    guardada = DR.leer_guardada(texto, n) is not None
    try:
        g = DR.leer_con_ia(texto, n, cliente)
    except Exception as e:
        g = {"lecturas": [], "errores": [f"{type(e).__name__}. {str(e)[:120]}"]}
    if len(g.get("lecturas") or []) < 2:
        ia["sin_ia"] += 1
        ia["errores"].append(" ".join(g.get("errores") or ["Faltan lecturas de la IA."])[:200])
        if any("AuthenticationError" in e or "invalid x-api-key" in e for e in g.get("errores") or []):
            ia["clave_invalida"] = True
        return None, None, [DIR_NO_LEIDA]
    if not guardada:                                 # llamada nueva a Haiku (lo guardado no se cobra de nuevo)
        ia["llamadas"] += 1
        for u in g.get("uso") or []:
            ia["tokens_entrada"] += (u.get("entrada") or 0) + (u.get("cache_escritura") or 0) + (u.get("cache_lectura") or 0)
            ia["tokens_salida"] += u.get("salida") or 0
            ia["costo_usd"] += sum((u.get(k) or 0) * v / 1e6 for k, v in PRECIO_HAIKU.items())
    res = DR.resolver(g["lecturas"], texto, n)
    ia["leidos"] += 1
    ia["colores"][res["color"]] = ia["colores"].get(res["color"], 0) + 1
    if res["color"] == "verde":
        # Tanda 2 del ciclo 2. Con un remate, si el aviso habla de condominio o edificio, la dirección va en ese formato.
        return [{"direccion": CJ.describir(texto, i["direccion"], i.get("calle")) if n == 1 else i["direccion"],
                 "comuna": i["comuna"], "tipo": i.get("tipo"), "cita": i.get("cita"),
                 # Para motor/tasacion.py (24 de Noviembre de 2026). La calle y la dirección comprobada antes del formato
                 # de condominio ("calle número, unidad"). No van al Excel.
                 "calle": i.get("calle"), "dir_base": i["direccion"]} for i in res["inmuebles"]], "verde", []
    if res["color"] == "sin_dato":
        return [], "sin_dato", [DR.NO_ENCONTRADA]
    # Ciclo 2, tanda 4, arreglo T4a. El rojo no da dirección, pero conserva la comuna si las dos lecturas coinciden y se
    # comprueba en el aviso. Así el filtro de la RM puede descartar un inmueble de otra región.
    comunas = DR.comunas_del_rojo(g["lecturas"], texto, n)
    if any(comunas):
        return [{"direccion": None, "comuna": c} for c in comunas], "rojo", [DR.texto_rojo(res)]
    return None, "rojo", [DR.texto_rojo(res)]


# Tanda 14, R2. Aviso que se elimina (partidor, voluntaria, Policía Local, Cobranza, Familia o Trabajo) y trae pegado otro remate de
# un juzgado civil. Después del primer mínimo aparece un juzgado civil o de letras con su rol, un verbo de remate y otro mínimo.
# Antes la causa civil se eliminaba con él (574-2025 y 10-2025, Noviembre de 2026). Ahora va a la principal con su Observación.
_OTRO_CIVIL = re.compile(r"\b(?:juz(?:gado)?\.?|tribunal)\s+(?:de\s+)?(?:letras\s+)?(?:en\s+lo\s+)?(?:civil|letras)\b(?!\s+(?:de\s+)?(?:cobranza|del\s+trabajo))", re.I)


# "participar en la subasta" no cuenta. Lo dice también un partidor que nombra al juzgado que lo designó.
_REMATARA = re.compile(r"\b(?:rem[aá]t\w*|sub[aá]st(?!a\b)\w*|(?:se|p[uú]blica)\s+subasta\b)", re.I)


def trae_otro_civil(texto: str) -> bool:
    """True si el aviso trae, después de su primer mínimo, otro remate de un juzgado civil o de letras."""
    mi = re.search(r"m[ií]nim[oa]", texto, re.I)
    if not mi:
        return False
    for t in _OTRO_CIVIL.finditer(texto, mi.end()):
        cola = texto[t.start():]
        if (_REMATARA.search(cola[:700]) and re.search(r"m[ií]nim[oa]", cola, re.I)
                and any(not _VOL_ROL.search(r[4]) for r in roles_en(cola))):
            return True
    return False


# Con esta frase motor/filtros.py lo trata como los demás avisos pegados. "Eliminado" le dice que la comuna puede ser del otro.
PEGADO_A_ELIMINADO = "Corte del aviso dudoso. Dos roles distintos en un mismo trozo, pegado a un aviso que se elimina."
_VOL_ROL = re.compile(r"\bV\s*-?\s*\d")
_VOL_TEXTO = re.compile(r"(?<![A-Za-z\d-])V\s*-\s*\d{1,6}\s*-\s*(?:19|20)\d\d(?!\d)")


def es_voluntaria(rol, rol_impreso, texto: str) -> bool:
    """Ciclo 2, tanda 6, arreglo V1. Causa voluntaria (rol con letra V, como V-238-2025). Es voluntaria si el rol leído
    trae la V (\"Rol V-188-2025\"), o si el aviso no tiene rol leído y su texto trae un V-número-año (\"causa V-50-2026\").
    Un aviso con rol C que trae pegado el extracto de otra causa V (C-12153-2025 del 6 de Octubre) no cuenta."""
    if rol:
        return bool(_VOL_ROL.search(rol_impreso or ""))
    return bool(_VOL_TEXTO.search(texto))


def procesar(rollos: list, fecha: str, cliente=None, usar_ia: bool = True) -> dict:
    """rollos = [[(nombre, texto)]] en el orden de la navegación. fecha = AAAA-MM-DD de la edición.
    cliente = cliente de Haiku o None (solo respuestas guardadas). usar_ia=False no lee la dirección."""
    rollos, continuaciones = unir_continuaciones(rollos)
    cortados, roles_texto = [], set()
    for paginas in rollos:
        if not paginas:
            continue
        rollo, marcas = construir_rollo(paginas)
        cortados.append(cortar(rollo, marcas))
        roles_texto |= {(r[1], r[2]) for r in roles_en(rollo)}
    cortados = [c for c in cortados if c]
    avisos, alertas_union, alarmas = unir_rollos(cortados) if cortados else ([], {}, [])
    alarmas = continuaciones + list(alarmas)
    if not avisos:
        alarmas.append("La edición no trae avisos de remates de propiedades.")
    linea = alarma_cuadre(roles_texto, avisos)
    if linea:
        alarmas.append(linea)

    ia = {"leidos": 0, "sin_ia": 0, "llamadas": 0, "tokens_entrada": 0, "tokens_salida": 0, "costo_usd": 0.0,
          "colores": {}, "errores": []}
    partidores, voluntarias, policia_local, no_civiles, sin_rol, con_rol = [], [], [], [], [], []
    for a in avisos:
        ex = _extraer(a.texto, fecha)
        tribunal = (ex.get("tribunal") or {}).get("valor")
        pegado = trae_otro_civil(a.texto)
        if not pegado and es_partidor(tribunal, a.texto):
            partidores.append(a.orden)
            continue
        if not pegado and es_voluntaria(a.rol, a.rol_impreso, a.texto):
            voluntarias.append(a.orden)
            continue
        # Ciclo 2, tanda 7, PL1. Juzgado de Policía Local, se elimina del todo (decisión de Diego del 14 de Noviembre de 2026).
        if not pegado and tribunal and re.search(r"(?i)polic[ií]a\s+local", tribunal):
            policia_local.append(a.orden)
            continue
        # Ciclo 2, tanda 8, NC1. Cobranza Laboral, Familia y Letras del Trabajo, se eliminan del todo (Diego, 16 de Noviembre).
        if not pegado and tribunal and re.search(r"(?i)cobranza\s+laboral|juzgado\s+de\s+familia|letras\s+del\s+trabajo", tribunal):
            no_civiles.append(a.orden)
            continue
        alertas = [t for _, t in ex.get("alertas") or []]
        alertas += [t for _, t in alertas_union.get(a.orden, [])]
        elimina = es_partidor(tribunal, a.texto) or es_voluntaria(a.rol, a.rol_impreso, a.texto) or bool(
            tribunal and re.search(r"(?i)polic[ií]a\s+local|cobranza\s+laboral|juzgado\s+de\s+familia|letras\s+del\s+trabajo", tribunal))
        if pegado and elimina:
            alertas.append(PEGADO_A_ELIMINADO)
        elif a.revisar:
            alertas.append(f"Corte del aviso dudoso. {a.revisar[:1].upper()}{a.revisar[1:]}.")
        rs = roles_del_aviso(a.texto)
        if len(rs) > 1:
            alertas.append(f"El aviso imprime {len(rs)} roles distintos ({' y '.join(r[2] for r in rs)}). Revisa cuál es el correcto.")
        n = _n_remates(ex)
        direcciones, color, alertas_dir = (None, None, [])
        if usar_ia:
            direcciones, color, alertas_dir = _direccion(a.texto, n, cliente, ia)
        av = {"edicion": fecha, "orden": a.orden, "paginas": a.paginas, "rol": a.rol, "anio": a.anio, "rol_impreso": a.rol_impreso,
              "tribunal": tribunal, "caratula": (ex.get("caratula") or {}).get("valor"), "n_remates": n,
              "direcciones": direcciones, "dir_color": color,
              "inscripciones": list((ex.get("inscripcion") or {}).get("lista") or []),
              "alertas": alertas + alertas_dir, "texto": a.texto}
        (con_rol if a.rol else sin_rol).append(av)

    causas = {}
    for av in con_rol:
        clave = _clave_causa(av["rol"], av["anio"], av["tribunal"])
        c = causas.get(clave)
        if c is None:
            c = causas[clave] = {"clave": clave, "rol": av["rol"], "año": av["anio"], "tribunal": av["tribunal"] or "",
                                 "caratula": None, "avisos": [], "n_propiedades": 0, "alertas": []}
        c["avisos"].append(av)
        c["n_propiedades"] += av["n_remates"]
        c["caratula"] = c["caratula"] or av["caratula"]
        c["alertas"] += [x for x in av["alertas"] if x not in c["alertas"]]
    return {"fecha": fecha, "avisos_cortados": len(avisos), "roles_en_texto": len(roles_texto),
            "partidores": partidores, "voluntarias": voluntarias, "policia_local": policia_local, "no_civiles": no_civiles, "sin_rol": sin_rol, "causas": list(causas.values()), "alarmas": alarmas, "ia": ia}
