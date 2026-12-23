"""Tasación comercial con la API de inciti (paso 3 del diseño de la columna Valor comercial, 24 de Noviembre de 2026).

Diseño y decisiones de Diego en Exploracion_tasacion/DISENO_VALOR_COMERCIAL.md (secciones 7 y 7b). Resumen.
- Solo la tabla principal. Por cada causa con UNA casa o departamento de dirección comprobada en la RM, busca la propiedad
  en inciti (gratis) con la regla fijada el 24 de Noviembre (versión 2) y la tasa (/get_appraisal, 0,0348 UF por respuesta
  200). Las Condes, Vitacura y Lo Barnechea no se tasan (decisión del abogado).
- Cuando no hay valor, un texto corto va en la celda del valor ("Tasación no encontrada", etc.).
- Memoria tasaciones.csv (en Supabase estado/tasaciones.csv), solo agrega filas. Una tasación de la misma causa o de la misma
  propiedad no se vuelve a pagar. Con más de 6 meses se muestra en amarillo con su antigüedad y NO se vuelve a tasar.
- Tope de 40 tasaciones por corrida (TASACION_TOPE) y 25 minutos. Nunca detiene la corrida, el Excel sale igual.
  Antes del 1 de Diciembre de 2026 eran 20 y 15 minutos. Diego pidió que el tope no se alcance nunca en las corridas
  diarias (el máximo visto en la tabla principal es 15 causas en un día). Con unos 35 segundos por tasación, 40 son unos
  23 minutos. El flujo tiene un límite de 40 minutos, así que 25 deja margen para la lectura y la subida.
- Sin la key (INCITI_API_KEY) no hace nada y el Excel queda exactamente como antes.
- Nunca guarda datos de propietarios. De inciti solo se guarda rol, dirección del SII, coordenadas, metros, valores y el
  enlace al PDF.
"""
from __future__ import annotations

import csv
import json
import os
import re
import time
import unicodedata
import urllib.error
import urllib.request
from datetime import date, datetime
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
ARCHIVO = RAIZ / "tasaciones.csv"              # memoria local. servidor/diario.py la baja y la sube a Supabase
RESUMEN_HOY = RAIZ / "_tasaciones_hoy.json"    # lo lee servidor/diario.py para el correo de Diego
# Registro de búsquedas sin tasación (Diego, 2 de Diciembre de 2026). Cada causa que termina en "Tasación no encontrada" o
# "No es casa ni departamento" deja una fila con lo que se buscó y lo que devolvió inciti, para mejorar la regla con datos
# reales. Va al lado de la memoria (busquedas_no_encontradas.csv) y servidor/diario.py la sube a Supabase. Solo agrega
# filas. Las búsquedas de inciti no traen datos de propietarios y aquí se guardan solo rol, dirección del SII, destino y m².
NOMBRE_BUSQUEDAS = "busquedas_no_encontradas.csv"
CAMPOS_BUSQUEDAS = ["fecha", "hora", "causa", "comuna", "comuna_code", "direccion_aviso", "calle", "numero", "unidad",
                    "rol_impreso", "resultado", "motivo", "busquedas", "n_resultados", "resultados"]
BASE = "https://api.inciti.com/api/"
# Plan de Diciembre de 2026 (tabla de la ejecutiva de inciti, entregada por Diego el 1 de Diciembre de 2026). Wallet de
# UF 3,5 al mes compartido entre búsquedas e informes, Informe de Valorización UF 0,0348, el excedente al mismo valor.
# En Noviembre era UF 0,0371 con un wallet de UF 1 (27 valorizaciones).
COSTO_UF = 0.0348                              # por tasación
BASE_PLAN = 100                                # tasaciones del mes que Diego cuenta como incluidas (3,5 / 0,0348 = 100,6)
VIGENCIA_MESES = 6
TIEMPO_MAX = 25 * 60
ESPERA_BUSQUEDA = 0.7                          # límite de inciti, 100 consultas por minuto
MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto",
         "septiembre", "octubre", "noviembre", "diciembre"]

# Códigos del SII de las comunas de la RM, del manual de inciti (verificado el 24 de Noviembre de 2026).
# Santiago tiene tres (13101, 13134 Santiago Oeste y 13135 Santiago Sur). La búsqueda por rol da lo mismo con cualquiera.
COMUNAS = {
    "santiago": "13101", "cerrillos": "14166", "cerro navia": "14156", "colina": "14201", "conchali": "14127",
    "estacion central": "14157", "huechuraba": "14158", "independencia": "13167", "la florida": "15128",
    "la reina": "15132", "lampa": "14202", "las condes": "15108", "lo barnechea": "15161", "lo prado": "14155",
    "macul": "15151", "maipu": "14109", "nunoa": "15105", "penalolen": "15152", "providencia": "15103",
    "pudahuel": "14111", "quilicura": "14114", "quinta normal": "14107", "recoleta": "13159", "renca": "14113",
    "tiltil": "14203", "til til": "14203", "til-til": "14203", "vitacura": "15160", "pirque": "16302",
    "san jose de maipo": "16303", "san miguel": "16106", "la cisterna": "16110", "la granja": "16131",
    "san ramon": "16153", "la pintana": "16154", "pedro aguirre cerda": "16162", "san joaquin": "16163",
    "lo espejo": "16164", "el bosque": "16165", "puente alto": "16301", "san bernardo": "16401",
    "calera de tango": "16402", "buin": "16403", "paine": "16404", "talagante": "14501", "isla de maipo": "14502",
    "el monte": "14503", "penaflor": "14504", "padre hurtado": "14505", "melipilla": "14601", "maria pinto": "14602",
    "curacavi": "14603", "san pedro": "14604", "alhue": "14605",
}
SANTIAGO = {"13101", "13134", "13135"}
NO_TASAR = {"15108", "15160", "15161"}          # Las Condes, Vitacura y Lo Barnechea (decisión del abogado)

# Textos cortos de la celda del valor (decisión de Diego del 24 de Noviembre de 2026, 17:34)
T_NO_ENCONTRADA = "Tasación no encontrada"
T_COMUNA = "No se tasa en esta comuna"
T_NO_HAB = "No es casa ni departamento"
T_VARIAS = "Más de 1 propiedad en la causa, valorizar manualmente"
T_SIN_COMPARABLES = "Sin ventas parecidas para tasar"
T_FALLA = "Sin tasación hoy, falla del servicio"
T_DIRECCION = "Dirección no comprobada"
T_TOPE = "Sin tasación hoy, se alcanzó el tope del día"

CAMPOS = ["fecha", "hora", "causa", "rol_avaluo", "comuna_code", "comuna", "direccion_sii", "coordenadas", "tipo",
          "m2_util", "m2_total", "valor_uf", "valor_clp", "uf_usada", "pdf_url", "como", "resultado", "cobrada"]


# ─────────────────────────────────────────────────────────────────
# Regla para elegir la propiedad. Copia de Exploracion_tasacion/prueba_inciti_regla_estricta.py (versión 2), fijada por
# Diego el 24 de Noviembre de 2026. Las tandas 9 y 10 (21 de Diciembre) la cambiaron, ver DISENO_VALOR_COMERCIAL.md sección 10,
# así que ya no es igual a la de ese script. También se agregó solo_hab=False, que sirve para decir
# "No es casa ni departamento" cuando lo que calza es una bodega, un estacionamiento o una oficina.
# ─────────────────────────────────────────────────────────────────

def sin_tildes(s):
    return unicodedata.normalize("NFD", s).encode("ascii", "ignore").decode()


PALABRAS_UNIDAD = r"(?i)\b(departamento|depto|dpto|dp|casa|cs|unidad|vivienda|oficina|of|local|n[°º]|no|numero|número)(?!\w)\.?"
TIPOS_SII = {"DP", "D", "DPA", "DEP", "DTO", "DPTO", "DEPTO", "CS", "CASA", "LT", "LOTE", "ST", "SIT", "SITIO",
             "EDIF", "OF", "LC", "LOC", "PC", "PARC"}
LOTES = {"LT", "LOTE", "ST", "SIT", "SITIO", "PC", "PARC"}
PREFIJOS = {"CALLE", "PASAJE", "PJ", "PJE", "PSJE", "AV", "AVENIDA", "CAM", "CAMINO", "SN", "DIAGONAL", "DIAG", "C"}
VACIAS = {"DE", "DEL", "LA", "LAS", "LOS", "EL", "Y"}


def unidad_aviso(c):
    u = c.get("unidad")
    if not u:
        return []
    u = sin_tildes(re.sub(PALABRAS_UNIDAD, " ", u)).upper()
    u = re.sub(rf"^\s*{re.escape(str(int(c['numero'])))}\s*[-\s]\s*(?=\d)", "", u)
    fichas = re.findall(r"\d+|(?<![A-Z])[A-Z](?![A-Z])", u)
    return fichas if any(t.isdigit() for t in fichas) else ["?"]


def palabras(s, quitar_prefijo):
    t = re.findall(r"[A-Z]+", sin_tildes(s or "").upper())
    if quitar_prefijo:
        while t and t[0] in PREFIJOS and len(t) > 1:
            t = t[1:]
    return [x for x in t if x not in VACIAS]


def puntaje_calle(calle_sii, calle_aviso):
    """Cuánto se parece el nombre de la calle del SII al del aviso. El SII abrevia (C CARTAGENA P, GRL, PTE)."""
    av = palabras(calle_aviso, True)
    p = 0.0
    for t in palabras(calle_sii, True):
        if any(a == t or (len(t) >= 3 and a.startswith(t)) or (len(a) >= 3 and t.startswith(a)) for a in av):
            p += 1
        elif len(t) == 1 and any(a.startswith(t) for a in av):
            p += 0.5
        else:
            p -= 0.5
    return p


# Tanda 10 (21 de Diciembre de 2026). La torre o el edificio del aviso y del SII, y los avisos con dos números de calle.
_TORRE_AVISO = re.compile(r"\b(?:[Tt]orre|TORRE|[Ee]dificio|EDIFICIO|[Bb]lock|BLOCK|[Bb]lok|[Bb]loque)\s+(?:N[°º.]?\s*|n[°º.]\s*|[Nn][uú]mero\s+|[Ll]etra\s+)?"
                          r"['‘’“”\"]?([A-Z]|[IVX]{1,4}|\d{1,2})['‘’“”\"]?(?![\w\-°º])")
_TORRE_SII = re.compile(r"\b(?:EDIF|ED|TORRE|BLOCK|BL|BK)\.?\s?([A-Z]|[IVX]{1,4}|\d{1,2})\b")


_SITIO_MANZANA = re.compile(r"\b(?:sitio|lote)\s+(?:n[°º.]\s*|n[uú]mero\s+)?0*(\d{1,4})\s*,?\s*(?:de\s+la\s+)?manzana\s+(?:n[°º.]\s*|n[uú]mero\s+)?(\d{1,3}|[A-Z])\b", re.I)
_PIEZA_SII = {"CS", "CASA", "LT", "LOTE", "ST", "SIT", "SITIO", "MZ", "MZA", "MZN"}


def loteo_aviso(textos):
    """{'1', 'D'} para "sitio N° 01, de la manzana D". Solo si el aviso nombra uno. Para "LOS PEUMOS 19761 CS D 1" (9860-2024)."""
    v = {(m.group(1), m.group(2).upper()) for t in textos or [] for m in _SITIO_MANZANA.finditer(t or "")}
    return sorted(v.pop()) if len(v) == 1 else None


def torre_aviso(textos):
    """La torre que nombra el aviso ("departamento 201 del 2° piso, torre B"), si es una sola. Si no hay o hay varias, None."""
    v = {m.group(1) for t in textos or [] for m in _TORRE_AVISO.finditer(t or "")}
    return v.pop() if len(v) == 1 else None


def _separar_dp(resto, con_a):
    """"DPB 1803" es el departamento 1803 de la torre B. "DPA" se separa igual solo si con_a, porque el SII también la usa como
    abreviatura de departamento."""
    out = []
    for t in resto:
        if len(t) == 3 and t.startswith("DP") and (t != "DPA" or con_a):
            out += ["DP", "~" + t[2]]              # la marca evita que la torre D se lea como la D de departamento
        else:
            out.append(t)
    return out


def _fichas(resto):
    return sorted(t.lstrip("~") for t in resto if t not in TIPOS_SII)


def partir(direccion, numero):
    """Separa la dirección del SII en calle, número y lo que viene después. Número exacto o, si no, sin el cero inicial."""
    d = (direccion or "").upper()
    for exacto in (True, False):
        for m in re.finditer(r"(?<![\dA-Z])(\d+)(?!\d)", d):
            n = m.group(1)
            if (n == numero) if exacto else (int(n) == int(numero)):
                resto = re.findall(r"\d+|[A-Z]+", d[m.end():])
                if len(resto) > 1 and resto[0].isdigit() and resto[1] in TIPOS_SII:
                    resto = resto[1:]          # rango de números, como CARVAJAL 0344 0358 DP 1501
                return d[:m.start()], resto, exacto
    return None


def elegir_v2(res, c, solo_hab=True):
    unidad = unidad_aviso(c)
    cands = []
    for x in res:
        if solo_hab and (x.get("useType") or "").upper() != "HABITACIONAL":
            continue
        p = partir(x.get("address"), c["numero"])
        if not p:
            continue
        calle, resto, exacto = p
        if c.get("torre"):
            calle = _TORRE_SII.sub(" ", calle)        # tanda 10, "INDEPENDENCIA EDIF A 4599 DP 1004"
        cands.append({"x": x, "resto": resto, "exacto": exacto, "punt": puntaje_calle(calle, c["calle"])})
    if not cands:
        return None, "sin calce de número"
    # Tanda 10. "DPA" es la torre A si el mismo edificio trae DPB, DPC o DPD, o si el aviso nombra su torre.
    con_a = bool(c.get("torre")) or any(re.fullmatch(r"DP[B-Z]", t) for k in cands for t in k["resto"])
    con_d = any(k["resto"] and re.fullmatch("[A-CE-Z]", k["resto"][0]) for k in cands)      # "A- 201", "B- 201" y "D- 201"
    for k in cands:
        k["resto"] = _separar_dp(k["resto"], con_a)
        if con_d and k["resto"] and k["resto"][0] == "D":
            k["resto"][0] = "~D"
        t = _TORRE_SII.search((k["x"].get("address") or "").upper())
        k["torre"] = t.group(1) if t else None
    if any(k["exacto"] for k in cands):
        cands = [k for k in cands if k["exacto"]]
    top = max(k["punt"] for k in cands)
    if top <= 0:
        return None, "sin calce de calle"
    cands = [k for k in cands if k["punt"] == top]
    if unidad:
        ok = [k for k in cands if _fichas(k["resto"]) == sorted(unidad)]
        # Tanda 10. El aviso dice "departamento 201 ... torre B" y el SII "B- 201", "DPB 201" o "EDIF B DP 201".
        torre = c.get("torre")
        if torre and all(t.isdigit() for t in unidad):
            con_torre = [k for k in cands if _fichas(k["resto"]) == sorted(unidad + [torre])]
            if not con_torre:
                con_torre = [k for k in cands if k["torre"] == torre and [t for t in _fichas(k["resto"]) if t.isdigit()][-len(unidad):] == unidad]
            otras = [k for k in ok if k["torre"] and k["torre"] != torre]
            ok = con_torre or [k for k in ok if k not in otras]
        if not ok:
            num = [k for k in cands if [t for t in _fichas(k["resto"]) if t.isdigit()] == [t for t in unidad if t.isdigit()]]
            if len(num) == 1:
                return num[0]["x"], "dudosa (calza el número de la unidad, no la letra)"
            return None, "sin calce de unidad"
    else:
        ok = [k for k in cands if not k["resto"] or k["resto"][0] in LOTES]
        # Tanda 10. "calle Holanda 901 y 903" es "HOLANDA 901 B 903" en el SII (15187-2025).
        otros = set(c.get("otros") or [])
        if not ok and otros:
            ok = [k for k in cands if otros & set(k["resto"]) and all(t in otros or re.fullmatch("[A-Z]", t) for t in k["resto"])]
        # Tanda 10. "sitio N° 01, de la manzana D" es "CS D 1" en el SII (9860-2024).
        if not ok and c.get("loteo"):
            ok = [k for k in cands if sorted(t.lstrip("0") for t in k["resto"] if t not in _PIEZA_SII) == c["loteo"]]
        if not ok:
            return (cands[0]["x"], "dudosa (el SII trae algo después del número)") if len(cands) == 1 else (None, "ambigua")
    if len(ok) == 1:
        return ok[0]["x"], "elegida"
    x0 = ok[0]["x"]
    manz = {str(k["x"].get("rol", "")).split("-")[0] for k in ok}
    if len(manz) == 1 and all(k["x"].get("util") == x0.get("util") and k["x"].get("total") == x0.get("total") for k in ok):
        return x0, "elegida (varias iguales en el mismo edificio)"
    return None, "ambigua"


def tipo_sii(x):
    d = (x.get("address") or "").upper()
    if re.search(r"\b(DP|DPTO|DEPTO)\b", d) or not x.get("total"):
        return "departamento"
    return "casa"


def norm_rol(r):
    m = re.match(r"\s*0*(\d+)\s*-\s*0*(\d+)", str(r or ""))
    return f"{m.group(1)}-{m.group(2)}" if m else None


# ─────────────────────────────────────────────────────────────────
# Datos del aviso
# ─────────────────────────────────────────────────────────────────

_ROL_AVALUO = re.compile(r"(?i)rol\s+(?:de\s+)?aval[uú]o(?:\s+fiscal)?(?:\s+(?:n[°ºo]\.?|n[uú]mero|nro\.?))?\s*:?\s*(\d{1,5})\s*-\s*(\d{1,5})\b")


def rol_avaluo(textos):
    """El rol de avalúo impreso en el aviso, si hay uno solo. Si no hay o hay varios distintos, None."""
    roles = {f"{int(a)}-{int(b)}" for t in textos or [] for a, b in _ROL_AVALUO.findall(t or "")}
    return roles.pop() if len(roles) == 1 else None


def partes_direccion(p):
    """Calle, número y unidad de una dirección comprobada del robot. Usa dir_base, la que motor/direccion.py arma como
    "calle número, unidad" antes del formato de condominio de motor/conjunto.py. Devuelve None si no trae número."""
    direccion = (p.get("dir_base") or p.get("direccion") or "").strip()
    calle = (p.get("calle") or "").strip()
    if not direccion or not calle or not direccion.lower().startswith(calle.lower()):
        return None
    resto = direccion[len(calle):]
    num_txt, _, unidad = resto.partition(",")
    m = re.match(r"\s*(\d+)", num_txt)
    if not m:
        return None
    unidad = unidad.split(",")[0].strip()         # "departamento 302 D, block D" queda en "departamento 302 D"
    partes = {"calle": calle, "numero": m.group(1), "unidad": unidad or None}
    otros = [n for n in re.findall(r"\d+", num_txt[m.end():]) if n != m.group(1)]
    if otros:
        partes["otros"] = otros                   # tanda 10, "727 y 717" busca primero el 727 y después el 717
    return partes


def codigo_comuna(nombre):
    n = " ".join(sin_tildes(str(nombre or "")).lower().split())
    return COMUNAS.get(n)


# ─────────────────────────────────────────────────────────────────
# inciti
# ─────────────────────────────────────────────────────────────────

def leer_key():
    k = os.environ.get("INCITI_API_KEY", "").strip()
    if not k:
        try:
            import config
            k = str(getattr(config, "INCITI_API_KEY", "") or "").strip()
        except Exception:
            k = ""
    return k


class Inciti:
    """Las llamadas a inciti. La key nunca se imprime ni se guarda."""

    def __init__(self, key):
        self._key = key
        self.busquedas = 0
        self.sin_respuesta = 0        # pedidos seguidos sin respuesta (23 de Diciembre de 2026)
        self.rechazo = None           # 401, 402 o 403, la key o la cuenta no sirven

    def _post(self, servicio, cuerpo, timeout):
        req = urllib.request.Request(BASE + servicio, data=json.dumps(cuerpo).encode("utf-8"), method="POST",
                                     headers={"Content-Type": "application/json", "X-API-Key": self._key})
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                estado, texto = r.status, r.read().decode("utf-8", "replace")
        except urllib.error.HTTPError as e:
            estado, texto = e.code, e.read().decode("utf-8", "replace")
        except Exception:
            self.sin_respuesta += 1
            return None, {}
        self.sin_respuesta = 0
        if estado in (401, 402, 403):
            self.rechazo = estado
        try:
            return estado, json.loads(texto)
        except Exception:
            return estado, {}

    def cortado(self):
        """True si no vale la pena seguir hoy. inciti rechazó la cuenta, o no respondió 6 veces seguidas (hasta 3 minutos)."""
        return bool(self.rechazo) or self.sin_respuesta >= 6

    def buscar(self, servicio, cuerpo):
        if self.cortado():
            return None, []
        time.sleep(ESPERA_BUSQUEDA)
        self.busquedas += 1
        estado, datos = self._post("searchengine/" + servicio, cuerpo, 30)
        res = datos.get("results") if isinstance(datos, dict) else None
        res = [x for x in res if isinstance(x, dict)] if isinstance(res, list) else []
        return estado, [{"rol": x.get("rol"), "address": x.get("address"), "useType": x.get("useType"),
                         "util": x.get("usefulSquareMeters"), "total": x.get("totalSquareMeters"),
                         "comunaCode": x.get("comunaCode"), "coordenadas": x.get("coordinates")} for x in res]

    def tasar(self, cuerpo):
        """Una sola llamada, sin reintentos, porque cada respuesta 200 se cobra."""
        return self._post("get_appraisal", cuerpo, 150)


def _buscar_con_reintento(api, cuerpo, nombre, estados):
    estado, res = api.buscar("get_results_by_address", cuerpo)
    if (estado != 200 and estado != 404) or (estado == 200 and not res and "unitNumber" in cuerpo):
        estados.append(f"{nombre} {estado} {len(res)}, reintento")
        if not getattr(api, "cortado", lambda: False)():
            time.sleep(3)
        estado, res = api.buscar("get_results_by_address", cuerpo)
    estados.append(f"{nombre} {estado} {len(res)}")
    return estado, res


def _intentos(c):
    calle = re.sub(r"(?i)^(calle|pasaje|avenida|av\.?|pje\.?|psje\.?|camino)\s+", "", c["calle"]).strip()
    u = "".join(t for t in unidad_aviso(c) if t.isdigit())
    intentos = [("A", {"street": calle, "streetNumber": str(int(c["numero"])), "comunaCode": c["comunaCode"]}),
                ("B", {"street": c["calle"], "streetNumber": c["numero"], "comunaCode": c["comunaCode"]}),
                ("C", {"street": sin_tildes(calle), "streetNumber": str(int(c["numero"])), "comunaCode": c["comunaCode"]})]
    if u:
        intentos[0][1]["unitNumber"] = u
        if c["calle"] != calle:                   # tanda 10. "Avenida Independencia" con la unidad (14187-2024)
            intentos.insert(1, ("Bu", {**intentos[1][1], "unitNumber": u}))
    return intentos


def buscar_direccion(api, c, estados):
    """Busca hasta que la regla elige una propiedad (tanda 10, antes paraba apenas había resultados). Con dos números de calle
    prueba cada uno. Devuelve (situación, resultados, caso). Si nada se elige, van los primeros resultados que hubo."""
    fallas, primero, hechas = 0, None, set()
    for i, numero in enumerate([c["numero"]] + list(c.get("otros") or [])):
        k = {**c, "numero": numero}
        if c.get("otros"):
            k["otros"] = [n for n in [c["numero"]] + list(c["otros"]) if n != numero]
        for nombre, cuerpo in _intentos(k):
            huella = json.dumps(cuerpo, sort_keys=True)
            if huella in hechas:
                continue
            hechas.add(huella)
            estado, res = _buscar_con_reintento(api, cuerpo, nombre + (f"{numero}" if i else ""), estados)
            if estado == 200 and res:
                primero = primero or (res, k)
                if elegir_v2(res, k)[1].startswith("elegida"):
                    return "ok", res, k
            elif estado not in (200, 404):
                fallas += 1
    if primero:
        return "ok", primero[0], primero[1]
    # Si alguna forma de buscar no tuvo respuesta, no se puede decir que no existe. Queda como falla del servicio.
    return ("falla" if fallas else "nada"), [], c


# ─────────────────────────────────────────────────────────────────
# Memoria de tasaciones (solo agrega filas)
# ─────────────────────────────────────────────────────────────────

def leer_memoria(archivo=None):
    archivo = Path(archivo or ARCHIVO)
    if not archivo.exists():
        return []
    with open(archivo, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def agregar_memoria(fila, archivo=None):
    archivo = Path(archivo or ARCHIVO)
    nuevo = not archivo.exists()
    with open(archivo, "a", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=CAMPOS, extrasaction="ignore")
        if nuevo:
            w.writeheader()
        w.writerow({k: ("" if fila.get(k) is None else fila.get(k)) for k in CAMPOS})


def anotar_busqueda(archivo, hoy, c, p, codigo, caso, resultado, motivo, estados, res, rol_imp=None):
    """Una fila en busquedas_no_encontradas.csv. Nunca levanta un error (no debe frenar la tasación)."""
    try:
        destino = Path(archivo).with_name(NOMBRE_BUSQUEDAS)
        nuevo = not destino.exists()
        resumen = [{"rol": x.get("rol"), "address": x.get("address"), "useType": x.get("useType"),
                    "util": x.get("util"), "total": x.get("total")} for x in (res or [])[:10]]
        fila = {"fecha": hoy.isoformat(), "hora": datetime.now().strftime("%H:%M:%S"), "causa": _clave(c),
                "comuna": (p or {}).get("comuna"), "comuna_code": codigo,
                "direccion_aviso": (p or {}).get("dir_base") or (p or {}).get("direccion"),
                "calle": (caso or {}).get("calle"), "numero": (caso or {}).get("numero"), "unidad": (caso or {}).get("unidad"),
                "rol_impreso": rol_imp, "resultado": resultado, "motivo": motivo, "busquedas": " | ".join(estados or []),
                "n_resultados": len(res or []), "resultados": json.dumps(resumen, ensure_ascii=False)}
        with open(destino, "a", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=CAMPOS_BUSQUEDAS, extrasaction="ignore")
            if nuevo:
                w.writeheader()
            w.writerow({k: ("" if fila.get(k) is None else fila.get(k)) for k in CAMPOS_BUSQUEDAS})
    except Exception:
        pass


def _mismo_codigo(a, b):
    return a == b or (a in SANTIAGO and b in SANTIAGO)


def buscar_en_memoria(memoria, causa=None, rol=None, codigo=None):
    """La tasación más nueva de esa causa o de esa propiedad (rol de avalúo y comuna)."""
    filas = [f for f in memoria if f.get("resultado") == "tasada"
             and ((causa and f.get("causa") == causa) or (rol and norm_rol(f.get("rol_avaluo")) == rol
                                                          and _mismo_codigo(f.get("comuna_code"), codigo)))]
    return max(filas, key=lambda f: (f.get("fecha", ""), f.get("hora", "")), default=None)


def meses_entre(desde, hasta):
    m = (hasta.year - desde.year) * 12 + hasta.month - desde.month
    return m - 1 if hasta.day < desde.day else m


def fecha_palabras(d):
    return f"{d.day} de {MESES[d.month - 1]} del {d.year}"


# ─────────────────────────────────────────────────────────────────
# Tasación de la tabla principal
# ─────────────────────────────────────────────────────────────────

def _clave(c):
    return f"{c.get('rol', '')}-{c.get('año', '')}|{c.get('tribunal', '')}"


def _poner(c, texto=None, uf=None, clp=None, link=None, amarilla=False, obs=None, rol=None):
    # rol es el rol de avalúo del SII de la propiedad encontrada en inciti (columna "Rol avalúo", pedida por Diego el 28
    # de Noviembre de 2026). Vacío cuando no se encontró la propiedad o no se buscó.
    c["tas_rol"] = rol
    c["tas_uf"] = uf if uf is not None else texto
    c["tas_clp"] = clp
    c["tas_link"] = link
    c["tas_amarilla"] = amarilla
    if obs:
        prev = (c.get("observaciones") or "").strip()
        c["observaciones"] = f"{prev} {obs}".strip()


def _desde_memoria(c, fila, hoy):
    d = date.fromisoformat(fila["fecha"])
    uf = float(fila["valor_uf"]) if fila.get("valor_uf") else None
    clp = int(float(fila["valor_clp"])) if fila.get("valor_clp") else None
    link = fila.get("pdf_url") or None
    rol = norm_rol(fila.get("rol_avaluo"))
    meses = meses_entre(d, hoy)
    if meses >= VIGENCIA_MESES and hoy > d:
        _poner(c, uf=uf, clp=clp, link=link, amarilla=True, rol=rol,
               obs=f"Esta propiedad se tasó el {fecha_palabras(d)}, hace {meses} meses. Se recomienda volver a valorizarla.")
    else:
        _poner(c, uf=uf, clp=clp, link=link, rol=rol, obs=f"Tasada el {fecha_palabras(d)} (ver informe).")


def _datos_inciti(datos):
    """Valor de venta, UF usada y enlace al PDF de la respuesta de /get_appraisal. Nada de personas."""
    if not isinstance(datos, dict):
        return None
    venta = ((datos.get("valuation") or {}).get("sale") or {})
    uf, clp = venta.get("propertyValueUF"), venta.get("propertyValueCLP")
    if not isinstance(uf, (int, float)) or uf <= 0:
        return None
    return {"uf": float(uf), "clp": int(clp) if isinstance(clp, (int, float)) else None,
            "uf_usada": datos.get("ufValue"), "pdf": datos.get("pdfUrl") or None}


def tasar_causas(causas, metricas=None, api=None, hoy=None, archivo=None, resumen=None):
    """Agrega a cada causa de la tabla principal tas_uf, tas_clp, tas_link y tas_amarilla. Sin key no hace nada.
    Nunca levanta un error. Devuelve el resumen del día (o None si no hay key)."""
    key = leer_key() if api is None else "prueba"
    if not key:
        return None
    hoy = hoy or date.today()
    archivo = Path(archivo or ARCHIVO)
    resumen_path = Path(resumen or RESUMEN_HOY)
    api = api or Inciti(key)
    tope = int(os.environ.get("TASACION_TOPE") or 40)
    apagada = os.environ.get("TASACION_APAGADA", "").strip() == "1"
    inicio = time.time()
    r = {"fecha": hoy.isoformat(), "pagadas_hoy": 0, "sin_comparables": 0, "fallas": 0, "reutilizadas": 0,
         "no_encontradas": 0, "tope_alcanzado": False, "uf_usada": None}
    try:
        memoria = leer_memoria(archivo)
    except Exception:
        memoria, apagada = [], True        # sin memoria no se tasa, para no pagar dos veces
    for c in causas:
        try:
            if apagada:
                _poner(c, T_FALLA)
                r["fallas"] += 1
                continue
            if time.time() - inicio > TIEMPO_MAX:       # se mira también antes de buscar, no solo antes de pagar
                _poner(c, T_TOPE)
                r["tope_alcanzado"] = True
                continue
            _tasar_una(c, api, memoria, hoy, archivo, r, tope, inicio)
        except Exception as e:
            print(f"  Tasación de {c.get('rol')}-{c.get('año')} con error ({type(e).__name__}). Sigue la corrida.")
            if "tas_uf" not in c:
                _poner(c, T_FALLA)
                r["fallas"] += 1
    r["busquedas"] = api.busquedas
    r["rechazo"] = getattr(api, "rechazo", None)
    try:
        mes = hoy.isoformat()[:7]
        filas = leer_memoria(archivo)
        r["mes_total"] = sum(1 for f in filas if f.get("cobrada") == "si" and f.get("fecha", "").startswith(mes))
        resumen_path.write_text(json.dumps(r, ensure_ascii=False, indent=1), encoding="utf-8")
    except Exception:
        pass
    print(f"  Tasaciones. Pagadas hoy {r['pagadas_hoy']}. Reutilizadas {r['reutilizadas']}. "
          f"Sin ventas parecidas {r['sin_comparables']}. No encontradas {r['no_encontradas']}. Fallas {r['fallas']}. "
          f"Búsquedas {api.busquedas} (no se cobran).")
    return r


def _tasar_una(c, api, memoria, hoy, archivo, r, tope, inicio):
    clave = _clave(c)
    props = c.get("_tasar") or []
    if len(props) > 1 or (c.get("n_propiedades") or 0) > 1 or c.get("_varias_unidades"):
        _poner(c, T_VARIAS)
        return
    if len(props) != 1 or not props[0].get("dir_ok") or not props[0].get("direccion"):
        _poner(c, T_DIRECCION)
        return
    p = props[0]
    codigo = codigo_comuna(p.get("comuna"))
    if not codigo:
        _poner(c, T_DIRECCION)
        return
    if codigo in NO_TASAR:
        _poner(c, T_COMUNA)
        return
    previa = buscar_en_memoria(memoria, causa=clave)
    if previa:
        _desde_memoria(c, previa, hoy)
        r["reutilizadas"] += 1
        return
    # Búsqueda (gratis). Primero por el rol de avalúo impreso, si hay uno solo. Después por dirección.
    elegido, como, caso = None, None, None
    estados = []
    rol_imp = rol_avaluo(c.get("_textos"))
    if rol_imp:
        estado, res = api.buscar("get_results_by_rol", {"comunaCode": codigo, "rol": rol_imp})
        estados.append(f"rol impreso {rol_imp} {estado} {len(res)}")
        hab = [x for x in res if (x.get("useType") or "").upper() == "HABITACIONAL"] if estado == 200 else []
        if hab:
            elegido, como = hab[0], "por rol impreso"
    if not elegido:
        partes = partes_direccion(p)
        if not partes:
            _poner(c, T_NO_ENCONTRADA)
            r["no_encontradas"] += 1
            anotar_busqueda(archivo, hoy, c, p, codigo, None, T_NO_ENCONTRADA,
                            "la dirección del aviso no se pudo separar en calle y número", estados, [], rol_imp)
            return
        # Tanda 9, D13 (21 de Diciembre de 2026). Un taller o un local no se busca, porque "taller 5" calzaría con el
        # departamento 5 del mismo edificio y se pagaría una tasación equivocada (17442-2023).
        if re.match(r"(?i)(?:taller|local)\b", partes["unidad"] or ""):
            _poner(c, T_NO_HAB)
            anotar_busqueda(archivo, hoy, c, p, codigo, partes, T_NO_HAB, "el aviso dice taller o local", estados, [], rol_imp)
            return
        caso = {**partes, "comunaCode": codigo, "torre": torre_aviso(c.get("_textos")),
                "loteo": loteo_aviso(c.get("_textos"))}
        situacion, res, caso = buscar_direccion(api, caso, estados)
        if situacion == "falla":
            _poner(c, T_FALLA)
            r["fallas"] += 1
            return
        x, motivo = elegir_v2(res, caso) if res else (None, "no encontrada")
        if x is None or motivo.startswith("dudosa"):
            otro, m2 = elegir_v2(res, caso, solo_hab=False) if res else (None, "")
            if otro is not None and m2.startswith("elegida") and (otro.get("useType") or "").upper() != "HABITACIONAL":
                _poner(c, T_NO_HAB)
                anotar_busqueda(archivo, hoy, c, p, codigo, caso, T_NO_HAB,
                                f"lo que calza es {(otro.get('useType') or '').lower()}", estados, res, rol_imp)
            else:
                _poner(c, T_NO_ENCONTRADA)
                r["no_encontradas"] += 1
                anotar_busqueda(archivo, hoy, c, p, codigo, caso, T_NO_ENCONTRADA, motivo, estados, res, rol_imp)
            return
        elegido, como = x, "por dirección"
    rol = norm_rol(elegido.get("rol"))
    codigo_sii = str(elegido.get("comunaCode") or codigo)
    util, total = elegido.get("util"), elegido.get("total")
    if not rol or not util:
        _poner(c, T_NO_ENCONTRADA, rol=rol)
        r["no_encontradas"] += 1
        anotar_busqueda(archivo, hoy, c, p, codigo, caso, T_NO_ENCONTRADA,
                        "inciti no trae el rol o los metros útiles", estados, [elegido], rol_imp)
        return
    previa = buscar_en_memoria(memoria, rol=rol, codigo=codigo_sii)
    if previa:
        _desde_memoria(c, previa, hoy)
        r["reutilizadas"] += 1
        return
    # Tasación (se cobra cada respuesta 200)
    if r["pagadas_hoy"] >= tope or time.time() - inicio > TIEMPO_MAX:
        _poner(c, T_TOPE, rol=rol)
        r["tope_alcanzado"] = True
        return
    tipo = tipo_sii(elegido)
    cuerpo = {"rol": rol, "comunaCode": codigo_sii, "propertyType": tipo, "usefulSquareMeters": util}
    if tipo == "casa":
        cuerpo["totalSquareMeters"] = total
    estado, datos = api.tasar(cuerpo)
    ahora = datetime.now()
    fila = {"fecha": hoy.isoformat(), "hora": ahora.strftime("%H:%M:%S"), "causa": clave, "rol_avaluo": rol,
            "comuna_code": codigo_sii, "comuna": p.get("comuna"), "direccion_sii": elegido.get("address"),
            "coordenadas": json.dumps(elegido.get("coordenadas"), ensure_ascii=False) if elegido.get("coordenadas") else "",
            "tipo": tipo, "m2_util": util, "m2_total": total, "como": como, "cobrada": "si" if estado == 200 else "no"}
    v = _datos_inciti(datos) if estado == 200 else None
    if estado == 200:
        r["pagadas_hoy"] += 1
    if v:
        fila.update({"valor_uf": round(v["uf"], 2), "valor_clp": v["clp"], "uf_usada": v["uf_usada"],
                     "pdf_url": v["pdf"], "resultado": "tasada"})
        r["uf_usada"] = v["uf_usada"] or r["uf_usada"]
        _poner(c, uf=round(v["uf"], 2), clp=v["clp"], link=v["pdf"], rol=rol)
    elif estado == 404:
        fila["resultado"] = "sin_comparables"
        r["sin_comparables"] += 1
        _poner(c, T_SIN_COMPARABLES, rol=rol)
    else:
        fila["resultado"] = "falla"
        r["fallas"] += 1
        _poner(c, T_FALLA, rol=rol)
    agregar_memoria(fila, archivo)
    memoria.append({k: ("" if fila.get(k) is None else str(fila.get(k))) for k in CAMPOS})


# ─────────────────────────────────────────────────────────────────
# Texto del correo de Diego (contador propio del robot, decisión de Diego del 24 de Noviembre de 2026, 17:26)
# ─────────────────────────────────────────────────────────────────

def _uf(x):
    return f"{x:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def _precio(x):
    """Precio por tasación en UF con hasta 4 decimales y coma, por ejemplo 0,0371."""
    return f"{x:.4f}".rstrip("0").rstrip(".").replace(".", ",")


def _pesos(x):
    return "$" + f"{int(round(x, -2)):,}".replace(",", ".")


def _n(n, singular, plural):
    return f"{n} {singular if n == 1 else plural}"


def linea_conteo(r):
    """Una línea para el correo con Excel, que también recibe el abogado. Solo el conteo de tasaciones, sin costos. Reemplaza al
    correo aparte de las tasaciones (pedido de Diego del 14 de Diciembre de 2026, el costo se ve en el panel de inciti).
    Devuelve None si hoy no pasó nada con inciti."""
    hoy = r.get("pagadas_hoy", 0)
    otros = []
    if r.get("reutilizadas"):
        n = r["reutilizadas"]
        otros.append(f"{n} ya estaba tasada y no se pagó de nuevo" if n == 1
                     else f"{n} ya estaban tasadas y no se pagaron de nuevo")
    if r.get("sin_comparables"):
        otros.append(f"{r['sin_comparables']} sin ventas parecidas")
    if r.get("fallas"):
        otros.append(f"{r['fallas']} con falla del servicio")
    if r.get("tope_alcanzado"):
        otros.append("se alcanzó el tope de tasaciones del día")
    if not hoy and not otros:
        return None
    mes = MESES[int(r["fecha"][5:7]) - 1]
    texto = (f"Tasaciones de inciti. Hoy se {'hizo' if hoy == 1 else 'hicieron'} {_n(hoy, 'tasación', 'tasaciones')}, "
             f"en {mes} van {r.get('mes_total', hoy)}.")
    if otros:
        texto += " Además, " + ", ".join(otros) + "."
    return texto


def texto_correo(r, uf_valor=None):
    """Las líneas del correo de Diego. Supone que nadie más usa las valorizaciones de la base del plan (BASE_PLAN)."""
    hoy = r.get("pagadas_hoy", 0)
    mes_total = r.get("mes_total", hoy)
    antes = max(mes_total - hoy, 0)
    incluidas_hoy = max(0, min(BASE_PLAN, mes_total) - min(BASE_PLAN, antes))
    aparte_hoy = hoy - incluidas_hoy
    aparte_mes = max(0, mes_total - BASE_PLAN)
    mes = MESES[int(r["fecha"][5:7]) - 1]
    uf_valor = uf_valor or r.get("uf_usada")
    lineas = []
    principal = f"Hoy se {'hizo' if hoy == 1 else 'hicieron'} {_n(hoy, 'tasación', 'tasaciones')}. En {mes} van {mes_total}. "
    if aparte_hoy == 0:
        principal += (f"Todas las de hoy entran en la base de {BASE_PLAN} del plan, así que hoy no hay cobro aparte."
                      if hoy else "Hoy no hay cobro aparte.")
    else:
        costo = aparte_hoy * COSTO_UF
        principal += (f"Las primeras {BASE_PLAN} del mes entran en la base del plan y hoy {aparte_hoy} se cobra"
                      f"{'n' if aparte_hoy != 1 else ''} aparte. Costo de hoy {aparte_hoy} × {_precio(COSTO_UF)} = {_uf(costo)} UF más IVA")
        principal += f", unos {_pesos(costo * 1.19 * uf_valor)}." if uf_valor else "."
    lineas.append(principal)
    if aparte_mes:
        costo_mes = aparte_mes * COSTO_UF
        linea = f"En {mes} se {'cobra' if aparte_mes == 1 else 'cobran'} aparte {_n(aparte_mes, 'tasación', 'tasaciones')}, {_uf(costo_mes)} UF más IVA"
        lineas.append(linea + (f", unos {_pesos(costo_mes * 1.19 * uf_valor)}." if uf_valor else "."))
    otros = []
    if r.get("reutilizadas"):
        otros.append(f"{r['reutilizadas']} ya estaban tasadas y no se pagaron de nuevo")
    if r.get("sin_comparables"):
        otros.append(f"{r['sin_comparables']} sin ventas parecidas (no se cobran)")
    if r.get("fallas"):
        otros.append(f"{r['fallas']} con falla del servicio")
    if r.get("tope_alcanzado"):
        otros.append("se alcanzó el tope de tasaciones del día")
    if otros:
        lineas.append("Además, " + ", ".join(otros) + ".")
    return lineas
