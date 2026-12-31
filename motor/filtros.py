"""Filtros de negocio del Mercurio sobre las causas del motor nuevo (etapa C del traspaso, 17 de Octubre de 2026).

Primera parte. Funciones movidas SIN cambios de lógica desde modulo1_mercurio.py (corte del tribunal con RapidFuzz 80 y la
hoja REFERENCIA, comunas de la RM con umbral 88, año de dominio con el corte de filtro_cbr.py, 2019 desde el 10 de Noviembre de 2026 y antes 2020).
Segunda parte. aplicar(), con las reglas de Diego del 17 de Octubre.
- Una hilera por causa (rol-año más tribunal). Mismo tribunal y roles distintos son hileras distintas.
- Más de 5 propiedades en el rol. No se aplica el filtro de dominio. El rol entra si al menos una propiedad está en la RM.
- 5 o menos. Cada propiedad pasa si su comuna está en la RM (y no es Estación Central) y su dominio es anterior a 2019.
  El rol se descarta solo si TODAS fallan. Si algunas pasan, entran solo esas y las otras se anotan en Observaciones.
- Salvaguarda. Un dato que no se pudo leer nunca descarta. La causa queda en la tabla principal con su observación, marcada
  para revisar. Igual se anota en el historial CAUSAS, porque la causa existe y salió en el diario (decisión de Diego del
  20 de Octubre, reemplaza la del 17). Si se republica dentro de 4 días va a "Ya informadas".
- Observaciones en palabras simples, para que el abogado entienda qué pasó sin tecnicismos.
"""
from __future__ import annotations

import logging
import re
import unicodedata
from datetime import date, timedelta
from pathlib import Path

import openpyxl
from rapidfuzz import fuzz

from filtro_cbr import _CBR_ANIO_CORTE
from motor.clave import _limpiar_tribunal

log = logging.getLogger("modulo1_mercurio")
try:
    from config import CAUSAS_XLSX
except Exception:                                     # pruebas sin config.py
    CAUSAS_XLSX = str(Path(__file__).resolve().parent.parent / "causas_ojv.xlsx")


# =====================================================================================================================
# PRIMERA PARTE. Movido sin cambios desde modulo1_mercurio.py
# =====================================================================================================================
_UMBRAL_FUZZY_TRIBUNAL: int = 80          # RapidFuzz token_set_ratio threshold
_CORTES_RM = {"C.A. de Santiago", "C.A. de San Miguel"}
_BANCOS_ESTADO = {"banco estado", "banco del estado", "banco de estado", "bancoestado"}
# Ciclo 2, tanda 3 (decisión de Diego del 9 de Noviembre). Si la carátula no se leyó, se busca el banco en el aviso, pero
# no en las frases de pago, donde casi todos los avisos lo nombran (cupón de pago, cuenta corriente del tribunal).
_BE_AVISO = re.compile(r"banco\s*(?:del?\s*)?estado", re.I)
_BE_PAGO = re.compile(r"pago|cuenta|cup[oó]n|dep[oó]sit|vale|consign|tribunal|transferencia|sucursal|endosable|tomad", re.I)


def _bancoestado_en_aviso(c: dict) -> bool:
    for av in c.get("avisos") or []:
        t = av.get("texto") or ""
        for m in _BE_AVISO.finditer(t):
            if not _BE_PAGO.search(t[max(0, m.start() - 60):m.start()] + t[m.end():m.end() + 25]):
                return True
    return False
_COMUNAS_EXCLUIDAS = {"estación central", "estacion central"}

_CBR_ANIO_MIN = 1900
_CBR_ANIO_MAX = date.today().year + 1     # antes 2027 fijo, y desde 2028 un dominio nuevo pasaba a la principal

def _extraer_ordinal(texto: str) -> int | None:
    """
    Extrae el número ordinal de un nombre de tribunal.
    Ej: "1° Juzgado Civil de Santiago" → 1
    Ej: "Decimocuarto Juzgado Civil" → 14
    """
    numerales = {
        "primer": 1, "primero": 1, "primera": 1,
        "segundo": 2, "segunda": 2,
        "tercero": 3, "tercera": 3, "tercer": 3,
        "cuarto": 4, "cuarta": 4,
        "quinto": 5, "quinta": 5,
        "sexto": 6, "sexta": 6,
        "séptimo": 7, "septimo": 7, "séptima": 7,
        "octavo": 8, "octava": 8,
        "noveno": 9, "novena": 9,
        "décimo": 10, "decimo": 10, "décima": 10,
        "decimoprimero": 11, "decimoprimer": 11, "undécimo": 11,
        "decimosegundo": 12, "duodécimo": 12,
        "decimotercero": 13, "decimotercer": 13,
        "decimocuarto": 14,
        "decimoquinto": 15,
        "decimosexto": 16,
        "decimoséptimo": 17, "decimoseptimo": 17,
        "decimoctavo": 18,
        "decimonoveno": 19,
        "vigésimo": 20, "vigesimo": 20,
    }
    texto_lower = texto.lower()
    # Número arábigo con símbolo ordinal
    m = re.search(r"(\d+)\s*[°ºª]", texto)
    if m:
        return int(m.group(1))
    # Número arábigo solo al inicio
    m = re.search(r"^(\d+)\s+", texto)
    if m:
        return int(m.group(1))
    # Numeral escrito
    for palabra, num in numerales.items():
        if palabra in texto_lower:
            return num
    return None

def _cargar_referencia_tribunales() -> list[dict[str, str]]:
    """
    Lee la hoja REFERENCIA de causas_ojv.xlsx.
    Retorna lista de dicts con claves: nombre_tribunal, corte.
    """
    try:
        wb = openpyxl.load_workbook(CAUSAS_XLSX, read_only=True, data_only=True)
    except FileNotFoundError:
        log.warning("causas_ojv.xlsx no encontrado en %s — buscar_corte deshabilitado", CAUSAS_XLSX)
        return []

    if "REFERENCIA" not in wb.sheetnames:
        log.warning("Hoja REFERENCIA no encontrada en %s", CAUSAS_XLSX)
        wb.close()
        return []

    ws = wb["REFERENCIA"]
    rows = list(ws.iter_rows(values_only=True))
    wb.close()

    if not rows:
        return []

    # Detectar encabezado: buscar columnas que contengan "tribunal" y "corte"
    header = [str(c).lower().strip() if c else "" for c in rows[0]]
    col_tribunal = next((i for i, h in enumerate(header) if "tribunal" in h), None)
    col_corte = next((i for i, h in enumerate(header) if "corte" in h), None)
    if col_tribunal is None or col_corte is None:
        log.warning(
            "Columnas tribunal/corte no encontradas en REFERENCIA (header=%s). "
            "Usando col_tribunal=%s, col_corte=%s",
            header, col_tribunal, col_corte,
        )
        col_tribunal = col_tribunal if col_tribunal is not None else 1
        col_corte = col_corte if col_corte is not None else 0
    log.debug("REFERENCIA columnas: tribunal=%d, corte=%d (header=%s)", col_tribunal, col_corte, header)

    resultado = []
    for fila in rows[1:]:
        nombre = fila[col_tribunal] if len(fila) > col_tribunal else None
        corte = fila[col_corte] if len(fila) > col_corte else None
        if nombre and corte:
            resultado.append({
                "nombre_tribunal": str(nombre).strip(),
                "corte": str(corte).strip(),
            })
    log.debug("REFERENCIA cargada: %d tribunales", len(resultado))
    return resultado

_referencia_cache: list[dict[str, str]] | None = None

def buscar_corte(nombre_tribunal: str) -> str | None:
    """
    Busca la corte de apelaciones correspondiente a un tribunal usando RapidFuzz.
    Umbral: token_set_ratio >= 80, con validación ordinal post-matching.
    Retorna nombre de corte, o None si no se encuentra.
    """
    global _referencia_cache
    if _referencia_cache is None:
        _referencia_cache = _cargar_referencia_tribunales()

    if not _referencia_cache or not nombre_tribunal:
        return None

    nombre_limpio = _limpiar_tribunal(nombre_tribunal) or nombre_tribunal
    ordinal_query = _extraer_ordinal(nombre_limpio)

    mejor_score = 0
    mejor_corte = None
    mejor_tribunal = None

    for entry in _referencia_cache:
        score = fuzz.token_set_ratio(nombre_limpio.lower(), entry["nombre_tribunal"].lower())
        # Ciclo 2, tanda 6, arreglo K1. En un empate gana el tribunal con el mismo número (Antofagasta, 548-2025).
        empate_mejor = (score == mejor_score and ordinal_query is not None and mejor_tribunal is not None
                        and _extraer_ordinal(mejor_tribunal) != ordinal_query
                        and _extraer_ordinal(entry["nombre_tribunal"]) == ordinal_query)
        if score > mejor_score or empate_mejor:
            mejor_score = score
            mejor_corte = entry["corte"]
            mejor_tribunal = entry["nombre_tribunal"]

    fuzzy_ok = True
    if mejor_score < _UMBRAL_FUZZY_TRIBUNAL:
        log.debug("Tribunal no encontrado (score=%d): %s", mejor_score, nombre_limpio)
        fuzzy_ok = False

    # Validación ordinal: si ambos tienen ordinal, deben coincidir
    if fuzzy_ok and ordinal_query is not None and mejor_tribunal is not None:
        ordinal_match = _extraer_ordinal(mejor_tribunal)
        if ordinal_match is not None and ordinal_query != ordinal_match:
            log.debug(
                "Ordinal mismatch (query=%d, match=%d) para: %s",
                ordinal_query, ordinal_match, nombre_limpio,
            )
            fuzzy_ok = False

    # Mercurio (17 de Octubre de 2026). Si el tribunal nombra una localidad de la RM y el elegido por el fuzzy no la nombra,
    # manda la localidad. La hoja REFERENCIA no tiene Colina y "Juzgado de Letras de Colina" calzaba 95,8 con "Juzgado de
    # Letras de Molina" (Corte de Talca). El rol 1962-2023 del 14 de Octubre se descartaba como "Solo RM".
    if fuzzy_ok and mejor_tribunal is not None:
        for kw in ("san miguel", "san bernardo", "puente alto", "buin", "talagante", "colina", "melipilla", "peñaflor"):
            if kw in nombre_limpio.lower() and kw not in mejor_tribunal.lower():
                log.debug("Localidad '%s' no calza con '%s'. Se usa la lista de localidades", kw, mejor_tribunal)
                fuzzy_ok = False
                break

    if fuzzy_ok:
        log.debug("Tribunal '%s' → corte '%s' (score=%d)", nombre_limpio, mejor_corte, mejor_score)
        return mejor_corte

    # Fallback: asignación directa por nombre de localidad
    nombre_lower = nombre_limpio.lower()
    _SAN_MIGUEL_KEYWORDS = (
        "san miguel", "san bernardo", "puente alto", "buin",
        "talagante", "melipilla", "peñaflor",
    )
    for kw in _SAN_MIGUEL_KEYWORDS:
        if kw in nombre_lower:
            log.debug("Fallback corte por nombre: '%s' → 'C.A. de San Miguel'", nombre_limpio)
            return "C.A. de San Miguel"
    # Colina es de la Corte de Santiago (tanda 12). pjud.cl noticia 136961, esa Corte revisó un fallo de este juzgado.
    if "santiago" in nombre_lower or "colina" in nombre_lower:
        log.debug("Fallback corte por nombre: '%s' → 'C.A. de Santiago'", nombre_limpio)
        return "C.A. de Santiago"

    log.debug("Tribunal sin corte (fuzzy ni fallback): %s", nombre_limpio)
    return None

# ---------------------------------------------------------------------------
# Clasificación de comunas de la Región Metropolitana
# ---------------------------------------------------------------------------

# Las 52 comunas de la RM, agrupadas por provincia.
_COMUNAS_RM = [
    # Provincia de Santiago (32)
    "Cerrillos", "Cerro Navia", "Conchalí", "El Bosque", "Estación Central",
    "Huechuraba", "Independencia", "La Cisterna", "La Florida", "La Granja",
    "La Pintana", "La Reina", "Las Condes", "Lo Barnechea", "Lo Espejo",
    "Lo Prado", "Macul", "Maipú", "Ñuñoa", "Pedro Aguirre Cerda",
    "Peñalolén", "Providencia", "Pudahuel", "Quilicura", "Quinta Normal",
    "Recoleta", "Renca", "San Joaquín", "San Miguel", "San Ramón",
    "Santiago", "Vitacura",
    # Provincia de Chacabuco (3)
    "Colina", "Lampa", "Tiltil",
    # Provincia de Cordillera (3)
    "Puente Alto", "Pirque", "San José de Maipo",
    # Provincia de Maipo (4)
    "San Bernardo", "Buin", "Calera de Tango", "Paine",
    # Provincia de Melipilla (5)
    "Melipilla", "Alhué", "Curacaví", "María Pinto", "San Pedro",
    # Provincia de Talagante (5)
    "Talagante", "El Monte", "Isla de Maipo", "Padre Hurtado", "Peñaflor",
]

# Umbral de coincidencia difusa. Alto a propósito: a 80 se confunden pares
# como "San Rafael" (Maule) con "San Ramón" (RM).
_UMBRAL_COMUNA = 88


def _normalizar_comuna(texto: str) -> str:
    """Minúsculas, sin tildes, sin espacios sobrantes."""
    if not texto:
        return ""
    t = unicodedata.normalize("NFD", str(texto))
    t = "".join(c for c in t if unicodedata.category(c) != "Mn")
    return " ".join(t.lower().split())


_COMUNAS_RM_NORM = {_normalizar_comuna(c): c for c in _COMUNAS_RM}


def _evaluar_comuna_rm(comuna: str | None) -> tuple[bool, str]:
    """Decide si la propiedad está en la Región Metropolitana.

    Retorna (es_rm, observacion). La observación se muestra en el Excel y
    explica por qué una causa dudosa se mantuvo en la tabla principal.

    Salvaguarda: si la comuna no viene en el aviso, la causa NO se descarta.
    Perder una causa buena es peor que mostrar una de más.
    """
    if not comuna or not str(comuna).strip():
        return (True, "Sin comuna en el aviso — se mantiene para revisión manual")

    original = str(comuna).strip()
    norm = _normalizar_comuna(original)

    # Coincidencia exacta
    if norm in _COMUNAS_RM_NORM:
        return (True, "")

    # Campo con varias comunas separadas por coma o barra
    if "," in original or "/" in original:
        partes = [p.strip() for p in original.replace("/", ",").split(",") if p.strip()]
        for p in partes:
            if _normalizar_comuna(p) in _COMUNAS_RM_NORM:
                return (True, f"Comuna múltiple '{original}': contiene '{p}', de la RM — se mantiene")

    # Coincidencia difusa contra las 52
    mejor, mejor_score = None, 0
    for cn, cd in _COMUNAS_RM_NORM.items():
        score = fuzz.ratio(norm, cn)
        if score > mejor_score:
            mejor, mejor_score = cd, score
    if mejor_score >= _UMBRAL_COMUNA:
        return (True, f"Comuna '{original}' asimilada a '{mejor}' (coincidencia {mejor_score:.0f}%)")

    return (False, "")


# =====================================================================================================================
# SEGUNDA PARTE. Reglas de Diego del 17 de Octubre de 2026
# =====================================================================================================================
MAX_PROPIEDADES_CON_FILTRO = 5          # más de 5 propiedades en el rol, sin filtro de dominio
_MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"]


def fecha_palabras(f: str) -> str:
    """'2026-10-17' da '17 de octubre del 2026' (formato pedido por Diego el 17 de Octubre)."""
    a, m, d = f[:10].split("-")
    return f"{int(d)} de {_MESES[int(m) - 1]} del {a}"


def _huella(t: str) -> str:
    return re.sub(r"[\W_]+", "", (t or "").lower())


# --- Carátula partida en demandante y demandado ---------------------------------------------------------------------
_SEP_CARATULA = re.compile(r"\s+con\s+|\s*/\s*|\s+contra\s+", re.I)


def partir_caratula(caratula: str | None) -> tuple[str, str]:
    """'Banco de Chile con Aguilera' da ('Banco de Chile', 'Aguilera'). Sin separador va completa en demandante."""
    if not caratula:
        return "", ""
    partes = _SEP_CARATULA.split(caratula.strip(), maxsplit=1)
    if len(partes) == 2 and partes[0].strip() and partes[1].strip():
        return partes[0].strip(), partes[1].strip()
    return caratula.strip(), ""


# --- Observaciones en palabras simples --------------------------------------------------------------------------------
OBS_TRIBUNAL = "No se pudo leer el tribunal en el aviso. Revisar en el diario."
OBS_NUM_JUZGADO = "No se pudo leer el número del juzgado. Revisar en el diario."
OBS_CORTE = "No se pudo saber a qué Corte pertenece el tribunal. Revisar."
OBS_DIRECCION = "No se pudo comprobar la dirección. Revisar el aviso en el diario."
OBS_SIN_DIRECCION = "El aviso no indica la dirección de la propiedad."
OBS_CARATULA = "No se pudo leer la carátula (demandante y demandado). Revisar en el diario."
OBS_DOMINIO = "No se encontró el año de inscripción del dominio. Revisar si es anterior a 2019."
OBS_DOS_ANIOS = "El aviso trae inscripciones de dominio de {}. Revisar cuál corresponde."
OBS_COMUNA = "El aviso no indica la comuna de la propiedad. Revisar."
OBS_COMUNA_ILEGIBLE = "El juzgado es de otra región y no se pudo leer la comuna de la propiedad. Revisar si está en la Región Metropolitana."
OBS_OTRA_REGION = "El remate es en un juzgado de otra región, pero la propiedad está en la Región Metropolitana."
# (patrón de la alerta técnica, texto para el abogado, ¿obliga a revisar?)
_TRADUCCION = [
    (r"^Dirección no leída|^Falla de la IA", OBS_DIRECCION, True),
    (r"^La IA no encontró la dirección", OBS_SIN_DIRECCION, False),
    (r"número del juzgado", OBS_NUM_JUZGADO, True),
    (r"tribunal", OBS_TRIBUNAL, True),
    (r"carátula", OBS_CARATULA, True),
    (r"^Corte del aviso dudoso", "El aviso podría estar cortado o mezclado con otro. Revisar en el diario.", True),
    (r"roles distintos", "El aviso trae dos números de rol distintos. Confirmar cuál es el correcto.", True),
    (r"imprime este rol distinto", "El rol aparece escrito distinto en dos partes del diario. Revisar.", True),
    (r"inscripción del inmueble dice año", "El año de inscripción del aviso parece mal escrito. Revisar.", True),
    (r"solo aparece en el cuerpo", None, False),           # aviso que sale en un solo cuerpo del viernes. Normal
]


def traducir_alerta(t: str) -> tuple[str | None, bool]:
    for patron, texto, revisa in _TRADUCCION:
        if re.search(patron, t, re.I):
            return texto, revisa
    return "Hay una duda en la lectura de este aviso. Revisar en el diario.", True


# --- Propiedades de una causa -----------------------------------------------------------------------------------------
def _anios(lista: list) -> list:
    out = []
    for x in lista:
        try:
            out.append(int(str(x.get("anio")).replace(".", "")))
        except (TypeError, ValueError):
            pass
    return out


def _alguna_comuna_rm(causa: dict) -> bool:
    """Ciclo 2, tanda 6, arreglo RM1. True si alguna propiedad de la causa trae una comuna de la RM, igual a una de las 52
    (sin coincidencia difusa). Sirve para que un remate de un juzgado de otra región con la propiedad en la RM no se
    descarte por Solo RM (decisión de Diego del 12 de Noviembre de 2026)."""
    for p in propiedades(causa):
        c = (p.get("comuna") or "").strip()
        if c and _normalizar_comuna(c) in _COMUNAS_RM_NORM:
            return True
    return False


def propiedades(causa: dict) -> list:
    """Una propiedad por remate de cada aviso, sin repetir las republicaciones (misma huella del texto del aviso).
    Cada una con su dirección y comuna (si Haiku la verificó), los años y las fojas de su inscripción.
    Inscripción. Si el aviso trae un remate, son todas las del aviso (un depto y su bodega pueden tener dos). Si trae
    varios y la cantidad de inscripciones calza, una por remate en orden. Si no calza, todas las del aviso para cada uno."""
    out, vistos = [], set()
    for av in causa["avisos"]:
        h = _huella(av["texto"])
        n = av["n_remates"]
        insc = av.get("inscripciones") or []
        dirs = av.get("direcciones")
        for i in range(n):
            if (h, i) in vistos:
                continue
            vistos.add((h, i))
            mia = [insc[i]] if n > 1 and len(insc) == n else insc
            d = dirs[i] if dirs and i < len(dirs) else None
            out.append({"direccion": (d or {}).get("direccion"), "comuna": (d or {}).get("comuna"),
                        "dir_ok": av.get("dir_color") == "verde", "anios": _anios(mia),
                        "fojas": [x["fojas"] for x in mia if x.get("fojas")], "aviso": av,
                        "tipo": (d or {}).get("tipo"), "cita": (d or {}).get("cita"),
                        "calle": (d or {}).get("calle"), "dir_base": (d or {}).get("dir_base")})   # motor/tasacion.py
    # La misma dirección verificada en dos avisos distintos del mismo rol es la misma propiedad
    unicas, dirs_vistas = [], set()
    for p in out:
        k = (p["direccion"] or "").lower().strip()
        if k and k in dirs_vistas:
            continue
        if k:
            dirs_vistas.add(k)
        unicas.append(p)
    return unicas


# Ciclo 2, tanda 6, arreglos T1 y T2 (decisiones de Diego del 13 de Noviembre de 2026).
_CASA = re.compile(r"(?i)\b(?:casas?|viviendas?|edificad[ao]s?|edificaci[oó]n(?:es)?|construcci[oó]n(?:es)?|construid[ao]s?)\b")
_OFICINA = re.compile(r"(?i)\boficinas?\b")
_TERRENO = re.compile(r"(?i)\bterrenos?\b")
_SITIO = re.compile(r"(?i)\bsitios?\b")
_POBLACION = re.compile(r"(?i)\b(?:poblaci[oó]n|villa|conjunto\s+habitacional|manzana)\b")
_NOMBRE_CLASE = {"oficina": "oficina", "terreno": "terreno", "sitio": "sitio sin casa",
                 "sitio_poblacion": "sitio de una población (puede tener casa)"}


def clase_inmueble(direccion, tipo, cita, texto="", n_remates=1, comuna=None):
    """Ciclo 2, tanda 6. None si la propiedad va como siempre. "terreno_sin_calle" si Haiku la dio sin calle y su frase no
    dice casa (T1, desaparece). "oficina", "terreno" o "sitio" si la dirección comprobada trae esa palabra (T2, tabla
    aparte). El sitio no se aparta si su frase, o el aviso de un solo remate, dice casa o vivienda. Lote no cuenta."""
    if not direccion:
        return None
    cita = cita or ""
    if tipo == "sin_calle":
        if _CASA.search(cita):
            return None
        # Tanda 12 (Diego, 23 de Diciembre de 2026). El sitio de una población de la RM ya no desaparece, va a la tabla aparte
        # (12275-2022, sitio 15 de la manzana 6, Población Batuco II). Con comuna de fuera de la RM se elimina como antes.
        todo = f"{direccion} {cita}"
        if _SITIO.search(todo) and _POBLACION.search(todo) and _comuna({"comuna": comuna})[0]:
            return "sitio_poblacion"
        return "terreno_sin_calle"
    if _OFICINA.search(direccion):
        return "oficina"
    if _TERRENO.search(direccion):
        return "terreno"
    if _SITIO.search(direccion):
        return None if (_CASA.search(cita) or (n_remates == 1 and _CASA.search(texto or ""))) else "sitio"
    return None


def _clase(p: dict):
    if not p.get("dir_ok"):
        return None
    av = p.get("aviso") or {}
    return clase_inmueble(p.get("direccion"), p.get("tipo"), p.get("cita"), av.get("texto"), av.get("n_remates") or 1, p.get("comuna"))


def _cbr(p: dict) -> tuple[str, int | None]:
    """('pasa'|'falla'|'sin_dato', año). Pasa si algún año conocido es anterior al corte (2019). Falla si todos son del corte o más."""
    validos = [a for a in p["anios"] if _CBR_ANIO_MIN <= a <= _CBR_ANIO_MAX]
    if not validos:
        return "sin_dato", None
    if any(a < _CBR_ANIO_CORTE for a in validos):
        return "pasa", min(validos)
    return "falla", max(validos)


def _anios_a_cada_lado(p: dict) -> list:
    """Los años de inscripción si hay alguno anterior al corte y otro del corte o más. Si no, lista vacía."""
    validos = sorted({a for a in p["anios"] if _CBR_ANIO_MIN <= a <= _CBR_ANIO_MAX})
    return validos if validos and validos[0] < _CBR_ANIO_CORTE <= validos[-1] else []


def _comuna(p: dict) -> tuple[bool, str]:
    """(pasa, motivo si no pasa). Salvaguarda. Sin comuna o comuna dudosa, pasa (decisión del 6 de Agosto)."""
    c = (p.get("comuna") or "").strip()
    if c.lower() in _COMUNAS_EXCLUIDAS:
        return False, "Estación Central"
    es_rm, _obs = _evaluar_comuna_rm(c or None)
    return (True, "") if es_rm else (False, f"Propiedad fuera de RM: {c}")


def _roles_impresos(texto: str) -> list:
    from motor.cortador import roles_en
    return [(r[1], r[2]) for r in roles_en(texto)]


def _unir(textos):
    vistos, out = set(), []
    for t in textos:
        if t and t.lower() not in vistos:
            vistos.add(t.lower()); out.append(t)
    return " / ".join(out)


# --- Remates de derechos (decisión de Diego del 21 de Diciembre de 2026) -------------------------------------------------
# Cuando se remata solo una parte de los derechos sobre la propiedad ("el 6,25% de los derechos", "los derechos de don X en el
# inmueble"), la causa no interesa y va a Descartadas. Casi todos los avisos nombran los derechos en los bienes comunes, así que
# solo cuenta si los derechos son lo que se remata, sin otra propiedad nombrada entre el verbo y la palabra, y antes del mínimo.
_BIEN = r"(?:departamentos?|depto|inmuebles?|propiedad(?:es)?|casas?|sitios?|lotes?|parcelas?|unidad|oficinas?|bodegas?|estacionamientos?|terrenos?|viviendas?|hijuelas?)"
_PORCION = (r"(?:(?<![\d,.])\d{1,2}(?:,\d+)?\s*%|(?<!cien )\bpor\s+ciento)\s*(?:\([^)]{0,40}\)\s*)?(?:de\s+|del\s+|sobre\s+)(?:los\s+|la\s+|el\s+|sus\s+)?"
            r"(?:acciones\s+y\s+)?(?:derechos\b|dominio\b|" + _BIEN + r"\b)")
_DE_ALGUIEN = (r"(?<!totalidad de los )(?<!todos los )(?<!100% de los )\bderechos\s+(?:hereditarios\s+|cuotativos\s+|y\s+acciones\s+)?(?:"
               r"(?:equivalentes?|iguales|ascendentes|correspondientes)\s+al?\s"
               r"|(?:del|de\s+la|de\s+los|de|de\s+el)\s+(?:don\b|doña\b|demandad|ejecutad|deudor|(?-i:[A-ZÁÉÍÓÚÑ][a-záéíóúñ]+\s+[A-ZÁÉÍÓÚÑ]))"
               r"|(?:de\s+)?que\s+(?:(?:el|la)\s+(?:ejecutad|demandad|deudor)\w*\s+)?(?:es\s+dueñ|posee|tiene|le\s+corresponde)"
               r"|(?:sobre|en|respecto\s+del?)\s+(?:el\s+|la\s+|un\s+|una\s+)?" + _BIEN + r"\b)")   # "respecto del" (19807-2024), tanda 11
_DERECHOS = re.compile(rf"{_PORCION}|{_DE_ALGUIEN}", re.I)
_VERBO_REMATE = re.compile(r"\b(?:remat|subast)\w*", re.I)


def remate_de_derechos(texto: str) -> str | None:
    """'Remate de derechos (6,25%)' si el aviso remata solo derechos sobre la propiedad. None si remata la propiedad."""
    t = re.sub(r"\s+", " ", texto or "")
    fin = re.search(r"m[ií]nim[oa]", t, re.I)
    t = t[:fin.start()] if fin else t
    for m in _DERECHOS.finditer(t):
        verbos = [v for v in _VERBO_REMATE.finditer(t, 0, m.start())]
        if not verbos or re.search(rf"\b{_BIEN}\b", t[verbos[-1].end():m.start()], re.I) or re.search(r"proporci[oó]n|bienes\s+comunes", t[m.start():m.end() + 45], re.I):
            continue
        p = re.search(r"(?<![\d,.])\d{1,2}(?:,\d+)?\s*%", t[m.start():m.end() + 160])
        return "Remate de derechos" + (f" ({p.group(0).replace(' ', '')})" if p else "")
    return None


# --- Dos departamentos o casas rematados juntos (tanda 11, 23 de Diciembre de 2026) ---------------------------------------
# "el departamento n° 912 del 9° piso conjuntamente con el departamento N° 1.114" (9083-2024). La IA da una dirección por
# remate, así que salía solo el primero y se tasaba solo ese. Se cuentan los números que van con departamento o casa entre
# el verbo rematar y el mínimo.
_VIVIENDA = re.compile(r"\b(departamentos?|deptos?\.?|dptos?\.?|casas?)\s+(?:(?:n[uú]meros?|nros?\.?|n\s?[°º.]{1,2})\s*)?"
                       r"(\d{1,2}\.\d{3}|\d{1,5})(?![\d%]|\s*(?:°|º|metros|m2|mts))(?:\s?[-–]?\s?(?-i:([A-Z]))(?!\w|\.\w))?"
                       r"((?:\s*(?:,|\by\b)\s*(?:n\s?[°º.]{1,2}\s*)?\d{1,5}(?![\d%.]|\s*(?:°|º|metros|m2|mts)))*)", re.I)
_JUNTO = re.compile(r"\b(?:conjuntamente\s+con|junto\s+(?:con|a)|adem[aá]s\s+(?:de|del)|y|e)\s+(?:de\s+|con\s+)?(?:el\s+|la\s+|los\s+|las\s+)?$", re.I)
OBS_VARIAS = "El aviso remata juntos {}. La dirección y la tasación pueden mostrar solo uno. Revisar en el diario."


def unidades_juntas(texto: str) -> list:
    """['departamento 912', 'departamento 1114'] si el aviso remata dos o más viviendas distintas. Si no, lista vacía."""
    from motor.numeros_texto import palabras_a_cifras
    t = re.sub(r"\s+", " ", texto or "")
    verbo = re.search(r"\b(?:remat|subast)(?:ar[aá]|a|e)\w*", t, re.I)
    fin = re.search(r"m[ií]nim[oa]|\bdeslind", t, re.I)
    t = palabras_a_cifras(t[verbo.end() if verbo else 0:fin.start() if fin else len(t)]) or ""
    out, ultimo = [], None
    for m in _VIVIENDA.finditer(t):
        u = ("casa " if m.group(1).lower().startswith("casa") else "departamento ") + m.group(2).replace(".", "") + (m.group(3) or "").upper()
        if ultimo is not None and not _JUNTO.search(t[ultimo:m.start()]):
            continue
        ultimo = m.end()
        # "los departamentos 602 y 603". Solo en plural, porque "departamento 602, 603 metros" no es otra unidad
        mas = re.findall(r"\d+", m.group(4)) if m.group(1).lower().rstrip(".").endswith("s") else []
        out += [x for x in [u] + [u.split()[0] + " " + n for n in mas] if x not in out]
    return out if len(out) > 1 else []


# --- Reparto en las tablas del Excel ------------------------------------------------------------------------------------
# --- Regla de los 4 días (decisión de Diego del 20 de Octubre de 2026) ---------------------------------------------------
# Un remate que no se hace y se vuelve a pedir tarda como mínimo 2 meses en reaparecer. Por eso, si una causa ya se informó
# en alguno de los 4 días anteriores a la edición, es el mismo aviso republicado y va a la tabla "Ya informadas en los
# últimos 4 días". Si se informó hace más de 4 días, es un nuevo intento de remate y entra como nueva.
DIAS_YA_INFORMADA = 4


def _dia(f: str) -> date:
    return date.fromisoformat(str(f)[:10])


def racha(fechas) -> list:
    """Días seguidos de publicación que terminan en el más reciente. Se corta en un hueco de más de 4 días, para no listar
    las apariciones de un remate anterior de hace meses."""
    dias = sorted({_dia(f) for f in fechas if f})
    if not dias:
        return []
    out = [dias[-1]]
    for d in reversed(dias[:-1]):
        if (out[0] - d).days > DIAS_YA_INFORMADA:
            break
        out.insert(0, d)
    return [d.isoformat() for d in out]


def dias_en_palabras(fechas) -> str:
    """['2026-10-17', '2026-10-18'] da 'los días 17 y 18 de octubre del 2026'. Si cambia el mes,
    'los días 30 y 31 de octubre y 1 de noviembre del 2026'. Un solo día da 'el 18 de octubre del 2026'."""
    dias = [_dia(f) for f in sorted(set(fechas))]
    if len(dias) == 1:
        return "el " + fecha_palabras(dias[0].isoformat())
    grupos = []
    for d in dias:
        if grupos and (grupos[-1][0].year, grupos[-1][0].month) == (d.year, d.month):
            grupos[-1].append(d)
        else:
            grupos.append([d])
    un_anio = len({d.year for d in dias}) == 1
    trozos = []
    for g in grupos:
        nums = [str(d.day) for d in g]
        t = (", ".join(nums[:-1]) + " y " + nums[-1]) if len(nums) > 1 else nums[0]
        t += f" de {_MESES[g[0].month - 1]}"
        if not un_anio:
            t += f" del {g[0].year}"
        trozos.append(t)
    texto = (", ".join(trozos[:-1]) + " y " + trozos[-1]) if len(trozos) > 1 else trozos[0]
    return "los días " + texto + (f" del {dias[0].year}" if un_anio else "")


def _ya_informada(fechas_memoria, edicion: str) -> bool:
    """True si la causa se informó desde 4 días antes de la edición en adelante (incluye el mismo día, por si se rehace)."""
    desde = _dia(edicion) - timedelta(days=DIAS_YA_INFORMADA)
    return any(f and _dia(f) >= desde for f in fechas_memoria)


# Tanda 15 (29 de Diciembre de 2026). Una notificación no puede salir como remate. El diario también imprime por error alguna dentro de
# la sección 1616 (2378-2024, 6 de Octubre). En 6.956 avisos, los 9 que cumplen la regla no son remates. Se exige una señal clara
# de que es otra publicación. Un aviso que solo venga mal leído sigue el camino de siempre.
_PALABRA_REMATE = re.compile(r"r\s?e\s?m\s?[aá]\s?t|sub[aá]st|licitaci|martiller|\bpostor|\bpostura", re.I)
_LLAMADO = re.compile(r"\b(?:rem[aá]t(?:ar|ese|a\b)|sub[aá]st(?:ar[aá]|ese))|\b(?:remate|subasta)\b[^.]{0,140}\b(?:\d{1,2}[:.]\d\d|horas|zoom)"
                      r"|\b(?:d[ií]a|horas|fecha)\b[^.]{0,140}\b(?:remate|subasta)\b|m[ií]nimo", re.I)
_OTRA_PUBLICACION = re.compile(r"notificaci[oó]n|notif[ií][cq]|posesi[oó]n\s+efectiva|interdicci[oó]n|inventario\s+solemne|audiencia\s+de\s+parientes", re.I)
MOTIVO_NO_REMATE = "No es un remate. El aviso es una notificación u otra publicación del tribunal"


def no_es_remate(texto: str) -> bool:
    """True si el aviso es otra publicación del tribunal. No nombra ningún remate, o parte con NOTIFICACIÓN y no llama a uno."""
    if not _OTRA_PUBLICACION.search(texto or ""):
        return False
    return not _PALABRA_REMATE.search(texto) or bool(re.match(r"\W*NOTIFICACI", texto, re.I) and not _LLAMADO.search(texto))


def aplicar(resultados: list, historico: dict, corte_de=None) -> dict:
    """resultados = salidas de motor.edicion.procesar() (una por edición). historico = {llave: [fechas en que se informó]}
    de la hoja CAUSAS. Devuelve {principal, excluidas_cbr, descartados, sin_rol, ya_informadas, en_historial}."""
    corte_de = corte_de or buscar_corte
    causas = {}
    for res in resultados:
        for c in res["causas"]:
            u = causas.setdefault(c["clave"], {**c, "avisos": [], "alertas": []})
            u["avisos"] += c["avisos"]
            u["caratula"] = u.get("caratula") or c.get("caratula")
            u["alertas"] += [a for a in c["alertas"] if a not in u["alertas"]]
    principal, excluidas, descartados, ya_informadas = [], [], [], []
    terrenos_eliminados, apartadas = [], []         # tanda 6, T1 y T2
    fecha_lote = min((r["fecha"] for r in resultados), default=date.today().isoformat())
    for c in causas.values():
        eds = sorted({av.get("edicion", "") for av in c["avisos"]} - {""})
        rol, anio, tribunal = c["rol"], c["año"], c["tribunal"]
        base = {"rol": rol, "año": anio, "tribunal": tribunal}
        # 0. Salvaguarda (17 de Octubre). Desde la tanda 14 va antes de los derechos, los terrenos, la tabla aparte y las ya
        #    informadas. Antes, si el primero de los dos avisos era uno de esos, el segundo se perdía sin aviso.
        #    Un trozo con dos roles que el cortador no pudo separar puede traer DOS avisos
        #    pegados. Nunca se descarta, porque el segundo aviso se perdería en silencio (16-10, el 1442-2024 de Buin
        #    llevaba pegado el 1177-2025 de Viña del Mar). Va a la tabla principal con todas sus direcciones, para revisar.
        if any("roles distintos en un mismo trozo" in a for a in c["alertas"]):
            roles = sorted({f"{r[0]}-{r[1]}" for av in c["avisos"] for r in _roles_impresos(av["texto"])})
            props = propiedades(c)
            # Ciclo 2, tanda 8, PG1. Pegado con todas sus comunas comprobadas fuera de la RM, a Descartadas.
            _cs = [(p.get("comuna") or "").strip() for p in props]
            #  No vale si va pegado a un aviso que se elimina, porque la comuna puede ser la del otro (tanda 14).
            _otro = any("pegado a un aviso que se elimina" in a for a in c["alertas"])
            if not _otro and _cs and all(_cs) and not any(_normalizar_comuna(x) in _COMUNAS_RM_NORM for x in _cs):
                descartados.append({**base, "motivo": "Propiedad fuera de RM: " + _unir(_cs)
                                    + f". Aviso pegado a otro (roles {' y '.join(roles)})", "monto": None})
                continue
            dem, ddo = partir_caratula(c.get("caratula") or "")
            principal.append({**base, "corte": (corte_de(tribunal) or "") if tribunal else "", "demandante": dem, "demandado": ddo,
                              "direccion": _unir(p["direccion"] for p in props), "comuna": _unir(p["comuna"] for p in props),
                              "fojas": _unir(f for p in props for f in p["fojas"]),
                              "observaciones": f"Este aviso venía pegado a otro ({'roles' if len(roles) > 1 else 'rol'} {' y '.join(roles)}) y el programa no pudo "
                                               "separarlos. Revisar ambos en el diario. No se le aplicaron los filtros.",
                              "revisar": True, "region_rm": True, "n_propiedades": len(props), "cbr_anio": None,
                              "ediciones": sorted({av.get("edicion", "") for av in c["avisos"]} - {""})})
            continue
        # Tanda 15. Va a Descartadas con su motivo, para que quede a la vista.
        if c["avisos"] and all(no_es_remate(av["texto"]) for av in c["avisos"]):
            descartados.append({**base, "motivo": MOTIVO_NO_REMATE, "monto": None})
            continue
        # Tanda 10, DR1. Remates de derechos a Descartadas (Diego, 21 de Diciembre de 2026). No se anotan en la memoria. Un aviso
        # pegado a otro o con varios remates sigue el camino de siempre, para no perder lo que venga con él.
        _dr = [remate_de_derechos(av["texto"]) if (av.get("n_remates") or 1) == 1 else None for av in c["avisos"]]
        if _dr and all(_dr) and not any("roles distintos en un mismo trozo" in a for a in c["alertas"]):
            descartados.append({"rol": c["rol"], "año": c["año"], "tribunal": c["tribunal"], "motivo": _dr[0], "monto": None})
            continue
        # Ciclo 2, tanda 6, T1. Los terrenos sin calle desaparecen del todo, como los partidores (decisión de Diego del
        # 13 de Noviembre de 2026). No van a ninguna tabla ni a la memoria.
        _todas = propiedades(c)
        _cl = [_clase(p) for p in _todas]
        if _cl and all(x == "terreno_sin_calle" for x in _cl):
            terrenos_eliminados.append(c["clave"]); continue
        # T2. Si todas sus propiedades son oficina, sitio sin casa o terreno (o terreno sin calle), la causa va a la tabla
        # aparte del final del Excel, solo por si acaso. No pasa por los demás filtros ni se anota en la memoria.
        if _cl and all(_cl):
            _ps = [p for p, x in zip(_todas, _cl) if x != "terreno_sin_calle"]
            _tipos = sorted({_NOMBRE_CLASE[x] for x in _cl if x != "terreno_sin_calle"})
            apartadas.append({"rol": c["rol"], "año": c["año"], "tribunal": c["tribunal"],
                              "direccion": _unir(p["direccion"] for p in _ps), "comuna": _unir(p["comuna"] for p in _ps),
                              "motivo": "Es " + " y ".join(_tipos),
                              "ediciones": eds})
            continue
        _fuera = [p for p, x in zip(_todas, _cl) if x]
        memoria = historico.get(c["clave"]) or []
        if memoria and _ya_informada(memoria, eds[0] if eds else fecha_lote):
            props = [p for p in _todas if not any(p is q for q in _fuera)] or _todas
            dias = racha(list(memoria) + eds)
            ya_informadas.append({"rol": c["rol"], "año": c["año"], "tribunal": c["tribunal"],
                                  "corte": (corte_de(c["tribunal"]) or "") if c["tribunal"] else "",
                                  "direccion": _unir(p["direccion"] for p in props),
                                  "publicado": f"Este aviso ha salido en El Mercurio {dias_en_palabras(dias)}",
                                  "ediciones": eds})
            log.debug("  Ya informada en los últimos %d días: ROL %s-%s — %s", DIAS_YA_INFORMADA, c["rol"], c["año"], c["tribunal"])
            continue
        obs, revisar = [], False
        for a in c["alertas"]:
            t, r = traducir_alerta(a)
            if t and t not in obs:
                obs.append(t)
            revisar = revisar or (r and t is not None)
        # 1. Corte (solo RM). Tribunal no leído o corte desconocida, la causa se queda con su observación.
        corte = ""
        if not tribunal:
            if OBS_TRIBUNAL not in obs:
                obs.append(OBS_TRIBUNAL)
            revisar = True
        else:
            corte = corte_de(tribunal) or ""
            if not corte:
                obs.append(OBS_CORTE); revisar = True
            elif corte not in _CORTES_RM:
                # Tanda 11 (Diego, 23 de Diciembre de 2026). Sin comuna decide la Corte, salvo que falte porque la IA no
                # respondió o la lectura quedó en rojo. Un dato que no se pudo leer nunca descarta una causa.
                ilegible = any(not (p.get("comuna") or "").strip() and p["aviso"].get("dir_color") not in ("verde", "sin_dato")
                               for p in _todas)
                if ilegible and not _alguna_comuna_rm(c):
                    obs.append(OBS_COMUNA_ILEGIBLE); revisar = True
                elif not _alguna_comuna_rm(c):
                    descartados.append({**base, "motivo": "Solo RM", "monto": None}); continue
                else:
                    obs.append(OBS_OTRA_REGION)
        # 2. Banco Estado, sobre la carátula entera
        caratula = c.get("caratula") or ""
        if any(b in caratula.lower() for b in _BANCOS_ESTADO) or (not caratula and _bancoestado_en_aviso(c)):
            descartados.append({**base, "motivo": "Banco Estado", "monto": None}); continue
        # 3. Año del rol desde 2018
        try:
            if int(anio) < 2018:
                descartados.append({**base, "motivo": "Pre-2018", "monto": None}); continue
        except (TypeError, ValueError):
            obs.append("No se pudo leer el año del rol. Revisar."); revisar = True
        # 4. Comuna y dominio por propiedad
        props = [p for p in _todas if not any(p is q for q in _fuera)]
        if _fuera:
            obs.append(f"{len(_fuera)} propiedad{'es' if len(_fuera) > 1 else ''} de este rol no se informa{'n' if len(_fuera) > 1 else ''} "
                       "por ser terreno, sitio u oficina.")
        n = len(props)
        evaluadas = []
        for p in props:
            ok_c, mot_c = _comuna(p)
            est, a_cbr = _cbr(p)
            evaluadas.append((p, ok_c, mot_c, est, a_cbr))
        if n > MAX_PROPIEDADES_CON_FILTRO:
            pasan = [e for e in evaluadas if e[1]]
            if pasan:
                pasan = evaluadas            # el rol entra con todas sus direcciones
                obs.insert(0, f"Rol con {n} propiedades. No se aplicó el filtro de dominio.")
        else:
            pasan = [e for e in evaluadas if e[1] and e[3] != "falla"]
        if not pasan:
            if all(e[1] for e in evaluadas) and n <= MAX_PROPIEDADES_CON_FILTRO:
                excluidas.append({**base, "cbr_anio": max(e[4] for e in evaluadas)})
            else:
                motivos = sorted({e[2] for e in evaluadas if e[2]})
                motivo = motivos[0] if len(motivos) == 1 else "Todas sus propiedades quedan fuera de los filtros"
                descartados.append({**base, "motivo": motivo, "monto": None})
            continue
        fuera = [e for e in evaluadas if e not in pasan]
        if fuera:
            det = [f"dominio {e[4]}" if e[1] else e[2].replace("Propiedad fuera de RM: ", "fuera de la RM, ") for e in fuera]
            obs.append(f"{len(fuera)} propiedad{'es' if len(fuera) > 1 else ''} excluida{'s' if len(fuera) > 1 else ''} de este rol ({'; '.join(det)}).".replace(";", ","))
        if n <= MAX_PROPIEDADES_CON_FILTRO and any(e[3] == "sin_dato" for e in pasan):
            obs.append(OBS_DOMINIO); revisar = True
        # Tanda 12 (Diego, 23 de Diciembre de 2026). Una inscripción anterior al corte y otra posterior en la misma propiedad.
        # Sigue pasando por la más antigua, y la Observación muestra los años (10806-2025, 2018 y 2024).
        dos = next((a for e in pasan for a in [_anios_a_cada_lado(e[0])] if a), []) if n <= MAX_PROPIEDADES_CON_FILTRO else []
        if dos:
            obs.append(OBS_DOS_ANIOS.format(", ".join(map(str, dos[:-1])) + f" y {dos[-1]}")); revisar = True
        if any(e[0]["dir_ok"] and not (e[0]["comuna"] or "").strip() for e in pasan):
            obs.append(OBS_COMUNA); revisar = True
        juntas = next((u for av in c["avisos"] if (av.get("n_remates") or 1) == 1 for u in [unidades_juntas(av["texto"])] if u), [])
        if juntas:
            obs.append(OBS_VARIAS.format(" y ".join([", ".join(f"el {u}" if u[0] == "d" else f"la {u}" for u in juntas[:-1])]
                                                    + [f"el {juntas[-1]}" if juntas[-1][0] == "d" else f"la {juntas[-1]}"])))
            revisar = True
        dem, ddo = partir_caratula(caratula)
        anios_ok = [e[4] for e in pasan if e[4]]
        principal.append({**base, "corte": corte, "demandante": dem, "demandado": ddo,
                          "direccion": _unir(e[0]["direccion"] for e in pasan),
                          "comuna": _unir(e[0]["comuna"] for e in pasan),
                          "fojas": _unir(f for e in pasan for f in e[0]["fojas"]),
                          "observaciones": " ".join(obs), "revisar": revisar, "region_rm": True,
                          "n_propiedades": len(pasan), "cbr_anio": min(anios_ok) if anios_ok else None,
                          "ediciones": sorted({av.get("edicion", "") for av in c["avisos"]} - {""}),
                          # Para motor/tasacion.py (24 de Noviembre de 2026). No van al Excel.
                          "_tasar": [{k: e[0].get(k) for k in ("direccion", "dir_base", "calle", "comuna", "dir_ok", "tipo")} for e in pasan],
                          "_textos": [av.get("texto") or "" for av in c["avisos"]], "_varias_unidades": juntas})
    sin_rol, por_huella = [], {}
    for res in resultados:
        for av in res["sin_rol"]:
            h = _huella(av["texto"])
            if h in por_huella:          # el mismo aviso republicado otro día va una sola vez, con sus otras fechas
                por_huella[h]["_otras"].append(res["fecha"])
                continue
            d = av.get("direcciones") or []
            _cs = [clase_inmueble(x.get("direccion"), x.get("tipo"), x.get("cita"), av.get("texto"), av.get("n_remates") or 1, x.get("comuna"))
                   for x in d] if av.get("dir_color") == "verde" else []
            if _cs and all(x == "terreno_sin_calle" for x in _cs):
                terrenos_eliminados.append("sin rol"); continue          # tanda 6, T1
            if _cs and all(_cs):                                          # tanda 6, T2
                _ds = [x for x, k in zip(d, _cs) if k != "terreno_sin_calle"]
                apartadas.append({"rol": "", "año": "", "tribunal": av.get("tribunal") or "",
                                  "direccion": _unir(x.get("direccion") for x in _ds), "comuna": _unir(x.get("comuna") for x in _ds),
                                  "motivo": "Es " + " y ".join(sorted({_NOMBRE_CLASE[k] for k in _cs if k != "terreno_sin_calle"}))
                                            + ". El aviso no trae número de rol", "ediciones": [res["fecha"]]})
                continue
            sin_rol.append({"tribunal": av.get("tribunal") or "", "caratula": av.get("caratula") or "",
                            "direccion": _unir(x.get("direccion") for x in d), "comuna": _unir(x.get("comuna") for x in d),
                            "pagina": f"{', '.join(av.get('paginas') or [])} ({fecha_palabras(res['fecha'])})",
                            "motivo": "El aviso no trae número de rol impreso. Revisar en el diario.", "_otras": []})
            por_huella[h] = sin_rol[-1]
    for s in sin_rol:
        otras = s.pop("_otras")
        if otras:
            s["pagina"] += ". Se repite el " + ", ".join(fecha_palabras(f) for f in otras)
    return {"principal": principal, "excluidas_cbr": excluidas, "descartados": descartados, "sin_rol": sin_rol,
            "ya_informadas": ya_informadas, "en_historial": len(ya_informadas),
            "terrenos_eliminados": terrenos_eliminados, "apartadas": apartadas}
