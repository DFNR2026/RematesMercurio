"""
Módulo 5: Reporte Final

Expone dos funciones públicas:
  actualizar_historial(causas, ya_informadas) → APPEND a hoja CAUSAS, una fila por causa y edición (regla de 4 días)
  generar_reporte(causas)      → crea "Reporte 19 de octubre del 2026.xlsx"

Input:  lista de causas con los campos del contrato M1 (incluye datos CBR)
Output 1: causas_ojv.xlsx (hoja CAUSAS actualizada — historial deduplicación)
Output 2: el Excel del día, con las hojas Remates y Resumen
"""

import os
import re
import datetime
import logging

import openpyxl
from openpyxl.styles import PatternFill, Font, Alignment, Border, Side
from openpyxl.formatting.rule import FormulaRule
from openpyxl.utils import get_column_letter
from openpyxl.cell.rich_text import CellRichText, TextBlock
from openpyxl.cell.text import InlineFont

from config import CAUSAS_XLSX, BASE_DIR, REPORTES_DIR, SHEET_CAUSAS
from modulo1_mercurio import _clave_causa
from motor.filtros import fecha_palabras

logging.basicConfig(level=logging.INFO, format="%(asctime)s [M5] %(message)s")
log = logging.getLogger(__name__)


# Orden geográfico norte a sur de las Cortes de Apelaciones de regiones.
# Las cortes de RM (Santiago y San Miguel) van en su propia pestaña y no
# aparecen aquí.
_ORDEN_CORTES_NORTE_SUR = [
    "C.A. de Arica",
    "C.A. de Iquique",
    "C.A. de Antofagasta",
    "C.A. de Copiapó",
    "C.A. de La Serena",
    "C.A. de Valparaíso",
    "C.A. de Rancagua",
    "C.A. de Talca",
    "C.A. de Chillán",
    "C.A. de Concepción",
    "C.A. de Temuco",
    "C.A. de Valdivia",
    "C.A. de Puerto Montt",
    "C.A. de Coyhaique",
    "C.A. de Punta Arenas",
]
_IDX_CORTE = {corte: i for i, corte in enumerate(_ORDEN_CORTES_NORTE_SUR)}


def _extraer_ordinal_tribunal(nombre: str) -> int:
    """Extrae el número ordinal de un nombre de tribunal para ordenar."""
    import re
    m = re.search(r"(\d+)\s*[°ºª]", nombre)
    if m:
        return int(m.group(1))
    m = re.search(r"^(\d+)\s+", nombre)
    if m:
        return int(m.group(1))
    return 9999  # tribunales sin ordinal van al final


# Prioridad de cortes para ordenamiento del reporte
_ORDEN_CORTES_REPORTE = {
    "C.A. de Santiago":   0,
    "C.A. de San Miguel": 1,
}


def _ordenar_regiones(causas: list[dict]) -> list[dict]:
    """
    Ordena causas por:
      1. Corte: C.A. de Santiago primero, luego C.A. de San Miguel, luego el resto
      2. Tribunal: orden ascendente por ordinal numérico (1°, 2°, …)
    """
    n_cortes_norte = len(_ORDEN_CORTES_NORTE_SUR)

    def key(c):
        corte = c.get("corte", "")
        # Prioridad de corte: Santiago=0, San Miguel=1, regiones por geografía (offset +2)
        idx_corte = _ORDEN_CORTES_REPORTE.get(corte)
        if idx_corte is None:
            idx_corte = _IDX_CORTE.get(corte, n_cortes_norte) + 2
        tribunal = c.get("tribunal", "")
        ordinal = _extraer_ordinal_tribunal(tribunal)
        return (idx_corte, ordinal, tribunal)

    return sorted(causas, key=key)


# ─────────────────────────────────────────────────────────────────
# Estilos reutilizables
# ─────────────────────────────────────────────────────────────────

_FILL_HEADER  = PatternFill("solid", fgColor="1F4E79")   # azul oscuro
_FILL_ODD     = PatternFill("solid", fgColor="F2F7FF")   # azul muy claro
_FILL_EVEN    = PatternFill("solid", fgColor="FFFFFF")   # blanco

_FONT_HEADER  = Font(bold=True, color="FFFFFF", size=11)
_FONT_BODY    = Font(size=10)
_FONT_BOLD    = Font(bold=True, size=10)

_ALIGN_CENTER = Alignment(horizontal="center", vertical="center", wrap_text=False)
_ALIGN_LEFT   = Alignment(horizontal="left",   vertical="center", wrap_text=False)
_ALIGN_RIGHT  = Alignment(horizontal="right",  vertical="center", wrap_text=False)

_BORDER_THIN  = Border(
    bottom=Side(style="thin", color="CCCCCC"),
    right= Side(style="thin", color="CCCCCC"),
)


# ─────────────────────────────────────────────────────────────────
# Estructura de columnas
# ─────────────────────────────────────────────────────────────────

# (header_label, campo_dict, ancho_col, formato_num)
_COLUMNAS = [
    ("ROL",             "rol",                 9,  None),
    ("Año",             "año",                 6,  None),
    ("Corte",           "corte",               6,  None),   # angosta, 12 de Diciembre de 2026 (ver _FONT_CORTE)
    ("Tribunal",        "tribunal",            7,  None),   # angosta, se ve el número grande y el resto se corta (Diego)
    ("Demandante",      "demandante",         26,  None),
    ("Demandado",       "demandado",          26,  None),
    ("Dirección",       "dir_limpia",         30,  None),
    ("Tipo Inmu",       "tipo_inmu",          30,  None),
    ("Comuna",          "comuna",             16,  None),
    ("Observaciones",   "observaciones",      45,  None),
]
# 1 de Diciembre de 2026 (Diego). La columna Fs. sale del Excel (se sigue leyendo por dentro para el año de dominio) y la
# Dirección se separa en una dirección limpia y "Tipo Inmu" (dividir_direccion, abajo). Solo cambia lo que se muestra.
# Corte y Tribunal no se tocan, porque la tarea de la Deuda del PJUD los lee por su nombre y los usa tal cual.

# Columnas de la tasación de inciti (motor/tasacion.py, 24 de Noviembre de 2026). Van entre "Comuna" y "Observaciones" solo
# si la tasación corrió (las causas traen tas_uf). Sin la key de inciti no aparecen. Desde el 1 de Diciembre de 2026 se
# llaman Valor UF y Valor CLP y van centradas en horizontal y vertical (Diego).
_COLUMNAS_TASACION = [
    ("Rol avalúo",      "tas_rol",            11,  None),   # pedida por Diego el 28 de Noviembre de 2026
    ("Valor UF",        "tas_uf",             13,  '#,##0.00'),
    ("Valor CLP",       "tas_clp",            15,  '#,##0'),
    ("Informe",         "tas_link",           12,  None),
]
# Carta ANTES del remate (motor/carta.py, 1 de Enero de 2027). Va justo antes de Observaciones, solo si se crearon cartas.
_COLUMNAS_CARTA = [("Carta", "carta_texto", 16, None)]
_FILL_AMARILLO = PatternFill("solid", fgColor="FFFF00")
_FONT_LINK     = Font(size=10, color="0563C1", underline="single")


# ─────────────────────────────────────────────────────────────────
# Dirección limpia y Tipo Inmu (Diego, 1 de Diciembre de 2026). Solo para mostrar en el Excel. Lee el texto que arman
# motor/direccion.py y motor/conjunto.py, y no cambia ningún dato del robot (la memoria y la tasación usan sus campos).
# "Edificio Dublé Canning. calle Dublé Almeyda 1424, departamento 807" -> ("Dublé Almeyda 1424", "Edificio Dublé Canning DPTO 807")
# "Avenida Domingo Tocornal 049, departamento 31" -> ("Domingo Tocornal 049", "DPTO 31")
# "Pasaje Los Hibiscos Oriente 2723" -> ("Los Hibiscos Oriente 2723", "Pasaje")
# El nombre de la calle va siempre completo. Pasaje sale siempre de la Dirección y va a Tipo Inmu, también con DPTO o casa
# ("DPTO 22. Pasaje"). Si el pasaje tiene un número, el número va con él en cifras ("Pasaje 9 Rodolfo Oroz 2157" ->
# ("Rodolfo Oroz 2157", "Pasaje 9"), "Pasaje Seis Araucana 760" -> ("Araucana 760", "Pasaje 6")).
# Calle, Avenida o Camino pasan a Tipo Inmu solo si no hay otro dato (Diego, 1 de Diciembre de 2026).
# Lo que no parece una dirección con número (parcelas, lotes en palabras, frases largas) queda tal cual y sin Tipo Inmu.
# ─────────────────────────────────────────────────────────────────
_VIAS = {"calle": "Calle", "avenida": "Avenida", "av.": "Avenida", "avda.": "Avenida", "pasaje": "Pasaje",
         "psje.": "Pasaje", "pje.": "Pasaje", "camino": "Camino"}
_RE_VIA = re.compile(r"^(calle|avenida|av\.|avda\.|pasaje|psje\.|pje\.|camino)\s+(?:(interior)\s+)?(.+)$", re.I)
_NUM_NOMBRE = re.compile(r"^(?:\d+|uno|dos|tres|cuatro|cinco|seis|siete|ocho|nueve|diez|once|doce|trece|catorce|quince|"
                         r"dieciséis|dieciseis|diecisiete|dieciocho|diecinueve|veinte)\b", re.I)
_NUMEROS = {"uno": 1, "dos": 2, "tres": 3, "cuatro": 4, "cinco": 5, "seis": 6, "siete": 7, "ocho": 8, "nueve": 9,
            "diez": 10, "once": 11, "doce": 12, "trece": 13, "catorce": 14, "quince": 15, "dieciséis": 16, "dieciseis": 16,
            "diecisiete": 17, "dieciocho": 18, "diecinueve": 19, "veinte": 20}
_RE_CABEZA = re.compile(r"^(condominio|edificio)\b", re.I)
_RE_EXTRA = re.compile(r"^(estacionamientos?|bodegas?|acceso)\b", re.I)


def _unidad_corta(u: str) -> str:
    u = u.strip().rstrip(".")
    if re.match(r"(?i)departamento\b", u):
        return "DPTO" + u[len("departamento"):]
    return u[:1].upper() + u[1:]


def _dividir_una(texto: str) -> tuple[str, str]:
    partes = [p.strip() for p in re.split(r"\.\s+", texto.strip()) if p.strip()]
    cabeza, direc, extras = [], None, []
    for p in partes:
        if direc is None and not cabeza and _RE_CABEZA.match(p):
            cabeza.append(p)
        elif direc is None and not _RE_EXTRA.match(p):
            direc = p
        else:
            extras.append(p)
    if not direc:
        return texto, ""
    base, _, unidad = direc.partition(",")
    base, unidad = base.strip(), unidad.strip()
    via, pasaje = None, "Pasaje"
    m = _RE_VIA.match(base)
    if m:
        resto = m.group(3).strip()
        if m.group(2):                                   # calle o pasaje interior de un condominio
            via, base = f"{_VIAS[m.group(1).lower()]} interior", resto
        elif _NUM_NOMBRE.match(resto) and _VIAS[m.group(1).lower()] != "Pasaje":
            via = _VIAS[m.group(1).lower()]              # "Calle Uno 123", el número es el nombre y la vía se queda
        else:
            via, base = _VIAS[m.group(1).lower()], resto
            n = _NUM_NOMBRE.match(base) if via == "Pasaje" else None
            if n:                                        # "Pasaje 9 Rodolfo Oroz", "Pasaje Seis Araucana", el número va con Pasaje
                sin_numero = base[n.end():].strip(" -–,")
                if re.search(r"[A-Za-zÁÉÍÓÚÑáéíóúñ]", sin_numero):
                    num = n.group(0)
                    pasaje = f"Pasaje {num if num.isdigit() else _NUMEROS[num.lower()]}"
                    base = sin_numero
    if not re.search(r"\d", base) or len(base) > 70 or (base[:1].islower() and not via):
        return texto, ""                                 # no es una dirección con número, va tal cual
    tipo = " ".join(cabeza + ([_unidad_corta(unidad)] if unidad else []))
    if via and via.endswith("interior"):
        tipo = " ".join(x for x in (tipo, via) if x)
    if via == "Pasaje":
        extras = extras + [pasaje]                       # Pasaje siempre va a Tipo Inmu (Diego, 1 de Diciembre de 2026)
    if extras:
        tipo = ". ".join(x for x in [tipo] + extras if x)
    if not tipo and via:
        tipo = pasaje if via == "Pasaje" else via
    return base, tipo


def dividir_direccion(texto) -> tuple[str, str]:
    """Separa el texto de la columna Dirección en (dirección limpia, Tipo Inmu). Varias propiedades van con " / "."""
    if not texto or not isinstance(texto, str):
        return texto or "", ""
    dirs, tipos = [], []
    for parte in texto.split(" / "):
        d, t = _dividir_una(parte)
        dirs.append(d)
        tipos.append(t)
    if len(set(dirs)) == 1:
        dirs = dirs[:1]                                  # la misma dirección con varias unidades se muestra una vez
    if not any(tipos):
        tipos = []
    return " / ".join(dirs), " / ".join(tipos)


def _con_direccion_dividida(filas: list[dict]) -> list[dict]:
    """Copia de las filas con dir_limpia y tipo_inmu para el Excel. No toca los diccionarios del robot."""
    out = []
    for f in filas:
        d, t = dividir_direccion(f.get("direccion"))
        out.append({**f, "dir_limpia": d, "tipo_inmu": t})
    return out


# Avisos por tribunal en Observaciones, solo en la tabla principal (pedido de Diego del 11 de Diciembre de 2026).
# 21°, 23° y 27° Juzgado Civil de Santiago son extremadamente lentos (el 27 es el peor) y llevan el aviso en negrita y rojo.
# En el 8° Juzgado Civil de Santiago el abogado conoce a la coordinadora, y va en letra normal. Solo los de Santiago.
AVISO_LENTO = "TRIBUNAL EXTREMADAMENTE LENTO PRECAUCIÓN!"
AVISO_COORDINADORA = "Abogado: conoce la coordinadora"
_TRIB_LENTOS = {21, 23, 27}
_TRIB_COORDINADORA = {8}
_FONT_AVISO_LENTO = InlineFont(b=True, color="FFFF0000", sz=10)
_RE_CIVIL_STGO = re.compile(r"^\s*(\d{1,2})\s*[°º]?\s*juzgado\s+civil\s+de\s+santiago\s*$", re.IGNORECASE)


def aviso_tribunal(tribunal) -> str | None:
    """'lento', 'coordinadora' o None según el número del Juzgado Civil de Santiago."""
    m = _RE_CIVIL_STGO.match(str(tribunal or ""))
    if not m:
        return None
    n = int(m.group(1))
    if n in _TRIB_LENTOS:
        return "lento"
    if n in _TRIB_COORDINADORA:
        return "coordinadora"
    return None


def observacion_con_aviso(tribunal, texto):
    """Observación de la tabla principal con el aviso del tribunal adelante. El aviso de tribunal lento va como texto
    enriquecido (solo esa frase en negrita y rojo). Sin aviso devuelve el texto tal cual."""
    texto = "" if texto is None else str(texto)
    tipo = aviso_tribunal(tribunal)
    if tipo == "lento":
        return CellRichText([TextBlock(_FONT_AVISO_LENTO, AVISO_LENTO)] + ([" " + texto] if texto else []))
    if tipo == "coordinadora":
        return AVISO_COORDINADORA + (". " + texto if texto else "")
    return texto


# Corte y Tribunal angostos (pedido de Diego del 12 de Diciembre de 2026, en el PC del abogado, con menos resolución,
# Observaciones quedaba muy a la derecha). El texto de las celdas no cambia, porque la tarea de la Deuda del PJUD los lee por
# su nombre. Solo cambia cómo se ven. Corte en letra muy chica. Tribunal con el número grande y en negrita y el resto chico,
# en una columna de 7 donde se ve el número y el resto se corta (Diego, con una foto, el mismo 12 de Diciembre).
_FONT_CORTE = Font(size=6)
_FONT_TRIB_NUM = InlineFont(b=True, sz=11)
_FONT_TRIB_RESTO = InlineFont(sz=6)
_RE_TRIB_NUM = re.compile(r"^(\s*\d{1,2}\s*[°º])(\s*)(\S.*)$")


def tribunal_compacto(texto):
    """'27° Juzgado Civil de Santiago' como texto enriquecido, '27°' grande y en negrita y el resto en letra chica. El texto
    queda idéntico (str() del resultado es igual a la entrada). Sin número al comienzo devuelve el texto tal cual."""
    t = "" if texto is None else str(texto)
    m = _RE_TRIB_NUM.match(t)
    if not m or "juzgado" not in m.group(3).lower():
        return t
    return CellRichText([TextBlock(_FONT_TRIB_NUM, m.group(1)), TextBlock(_FONT_TRIB_RESTO, m.group(2) + m.group(3))])


def _reubicar_tablas_de_abajo(ws, inicio_sr: int, fin_sr: int) -> None:
    """Tablas debajo de la principal, que comparten columnas con ella. Como Corte (C) y Tribunal (D) quedaron angostas, la
    tabla de avisos sin rol se corre 3 columnas desde la B (B, C y D quedan vacías) y las demás 1 columna desde la D (D queda
    vacía), así lo largo cae en columnas anchas. Solo se mueven celdas, ningún texto cambia. El Tribunal de la columna A va
    con el número grande, como en la principal."""
    ultima = get_column_letter(ws.max_column + 3)
    rangos = [(rg.min_row, rg.min_col, rg.max_row, rg.max_col) for rg in ws.merged_cells.ranges if rg.min_row >= inicio_sr]
    for r1, c1, r2, c2 in rangos:
        ws.unmerge_cells(start_row=r1, start_column=c1, end_row=r2, end_column=c2)
    ws.move_range(f"B{inicio_sr}:{ultima}{fin_sr - 1}", cols=3)
    if ws.max_row >= fin_sr:
        ws.move_range(f"D{fin_sr}:{ultima}{ws.max_row}", cols=1)
    for r1, c1, r2, c2 in rangos:
        ws.merge_cells(start_row=r1, start_column=c1, end_row=r2, end_column=c2 + (3 if r1 < fin_sr else 1))
    combinadas = {r for r1, _, r2, _ in rangos for r in range(r1, r2 + 1)}
    for r in range(inicio_sr, ws.max_row + 1):
        a = ws.cell(row=r, column=1)
        if r not in combinadas and isinstance(a.value, str) and a.font is not None and not a.font.b:
            a.value = tribunal_compacto(a.value)


def _columnas_para(causas: list[dict]) -> list:
    tasacion = _COLUMNAS_TASACION if any("tas_uf" in c for c in causas) else []
    carta = _COLUMNAS_CARTA if any(c.get("carta_texto") for c in causas) else []
    return _COLUMNAS[:-1] + tasacion + carta + _COLUMNAS[-1:]


# ─────────────────────────────────────────────────────────────────
# Escritura de hoja de datos
# ─────────────────────────────────────────────────────────────────

def _escribir_hoja_datos(wb: openpyxl.Workbook, causas: list[dict], nombre: str, excluidos: list | None = None, descartados: list | None = None, sin_rol: list | None = None, ya_informadas: list | None = None, apartadas: list | None = None) -> None:
    """
    Crea una hoja con la lista de causas ordenadas, headers y formato condicional.
    """
    ws = wb.create_sheet(nombre)
    excluidos = excluidos or []
    descartados = descartados or []
    causas = _con_direccion_dividida(causas)           # Dirección limpia y Tipo Inmu (1 de Diciembre de 2026)
    columnas = _columnas_para(causas)

    # ── Fila de encabezados ──
    for col_idx, (header, _, ancho, _fmt) in enumerate(columnas, 1):
        cell = ws.cell(row=1, column=col_idx, value=header)
        cell.fill      = _FILL_HEADER
        cell.font      = _FONT_HEADER
        cell.alignment = _ALIGN_CENTER
        cell.border    = _BORDER_THIN
        ws.column_dimensions[get_column_letter(col_idx)].width = ancho
        if header in ("Corte", "Tribunal"):            # encabezado achicable en la columna angosta (12 de Diciembre de 2026)
            cell.alignment = Alignment(horizontal="center", vertical="center", shrink_to_fit=True)

    ws.row_dimensions[1].height = 22
    ws.freeze_panes = "A2"  # congelar fila de encabezados

    # ── Filas de datos ──
    for row_idx, causa in enumerate(causas, 2):
        fill = _FILL_ODD if row_idx % 2 == 1 else _FILL_EVEN

        for col_idx, (_, campo, _, fmt_num) in enumerate(columnas, 1):
            valor = causa.get(campo, "")

            if valor is None:
                valor = ""
            # Corte: eliminar prefijo "C.A. de " para ahorrar espacio
            if campo == "corte" and isinstance(valor, str) and valor.startswith("C.A. de "):
                valor = valor[8:]
            if campo == "observaciones":
                valor = observacion_con_aviso(causa.get("tribunal"), valor)   # 11 de Diciembre de 2026 (Diego)
            if campo == "tribunal":
                valor = tribunal_compacto(valor)                                # 12 de Diciembre de 2026 (Diego)

            cell = ws.cell(row=row_idx, column=col_idx, value=valor)
            cell.fill      = fill
            cell.alignment = _ALIGN_RIGHT if fmt_num else _ALIGN_LEFT
            cell.font      = _FONT_BODY
            cell.border    = _BORDER_THIN

            if fmt_num and valor != "":
                cell.number_format = fmt_num
            if campo == "corte":
                cell.font = _FONT_CORTE
                cell.alignment = Alignment(horizontal="left", vertical="center", shrink_to_fit=True)
            # Tasación. Un texto en la celda del valor va a la izquierda. El informe es un enlace. Una tasación de más
            # de 6 meses va en amarillo (decisiones de Diego del 24 de Noviembre de 2026).
            if campo in ("tas_uf", "tas_clp"):
                cell.alignment = _ALIGN_CENTER             # Valor UF y Valor CLP centrados, números y textos (Diego)
            if campo in ("tas_uf", "tas_clp") and causa.get("tas_amarilla"):
                cell.fill = _FILL_AMARILLO
            if campo == "tas_link" and valor:
                cell.value = "Ver informe"
                cell.hyperlink = valor
                cell.font = _FONT_LINK
            if campo == "carta_texto" and causa.get("carta_link"):
                cell.hyperlink = causa["carta_link"]
                cell.font = _FONT_LINK

        ws.row_dimensions[row_idx].height = 16

    max_row = len(causas) + 1

    # ── Auto-filtro ──
    if causas:
        ws.auto_filter.ref = f"A1:{get_column_letter(len(columnas))}{max_row}"

    # ── Avisos sin número de rol (traspaso del 17 de Octubre de 2026). Van después de la tabla principal y antes de las
    #    excluidas por dominio (decisión de Diego). Antes estos avisos se botaban en silencio.
    sin_rol = sin_rol or []
    inicio_sr = max_row + 3
    cell_sr = ws.cell(row=inicio_sr, column=1, value="AVISOS SIN NÚMERO DE ROL (revisar en el diario)")
    cell_sr.font = Font(bold=True, color="FFFFFF", size=11)
    cell_sr.fill = PatternFill("solid", fgColor="B8860B")
    ws.merge_cells(start_row=inicio_sr, start_column=1, end_row=inicio_sr, end_column=7)
    ws.row_dimensions[inicio_sr].height = 20
    for ci, h in enumerate(["Tribunal", "Carátula", "Dirección", "Tipo Inmu", "Comuna", "Página", "Motivo"], 1):
        cell = ws.cell(row=inicio_sr + 1, column=ci, value=h)
        cell.font = Font(bold=True, color="FFFFFF", size=10)
        cell.fill = PatternFill("solid", fgColor="1F4E79")
        cell.alignment = _ALIGN_CENTER
        cell.border = _BORDER_THIN
    if sin_rol:
        for fi, s in enumerate(_con_direccion_dividida(sin_rol)):
            r_s = inicio_sr + 2 + fi
            for ci, campo in enumerate(["tribunal", "caratula", "dir_limpia", "tipo_inmu", "comuna", "pagina", "motivo"], 1):
                c = ws.cell(row=r_s, column=ci, value=s.get(campo, "") or "")
                c.font = _FONT_BODY
                c.border = _BORDER_THIN
        fin_sr = inicio_sr + 2 + len(sin_rol)
    else:
        c = ws.cell(row=inicio_sr + 2, column=1, value="Sin avisos sin rol en esta edición")
        c.font = _FONT_BODY
        ws.merge_cells(start_row=inicio_sr + 2, start_column=1, end_row=inicio_sr + 2, end_column=7)
        fin_sr = inicio_sr + 3

    # ── Ya informadas en los últimos 4 días (regla del 20 de Octubre de 2026). Van después de los avisos sin rol y antes
    #    de las excluidas por dominio (decisión de Diego). Es el mismo aviso republicado, no un remate nuevo.
    ya_informadas = ya_informadas or []
    inicio_ya = fin_sr + 2
    cell_ya = ws.cell(row=inicio_ya, column=1, value="YA INFORMADAS EN LOS ÚLTIMOS 4 DÍAS")
    cell_ya.font = Font(bold=True, color="FFFFFF", size=11)
    cell_ya.fill = PatternFill("solid", fgColor="595959")
    ws.merge_cells(start_row=inicio_ya, start_column=1, end_row=inicio_ya, end_column=6)
    ws.row_dimensions[inicio_ya].height = 20
    for ci, h in enumerate(["Tribunal", "ROL", "Año", "Dirección", "Tipo Inmu", "Publicado en El Mercurio"], 1):
        cell = ws.cell(row=inicio_ya + 1, column=ci, value=h)
        cell.font = Font(bold=True, color="FFFFFF", size=10)
        cell.fill = PatternFill("solid", fgColor="1F4E79")
        cell.alignment = _ALIGN_CENTER
        cell.border = _BORDER_THIN
    if ya_informadas:
        for fi, y in enumerate(_con_direccion_dividida(_ordenar_regiones(ya_informadas))):
            r_y = inicio_ya + 2 + fi
            for ci, campo in enumerate(["tribunal", "rol", "año", "dir_limpia", "tipo_inmu", "publicado"], 1):
                c = ws.cell(row=r_y, column=ci, value=y.get(campo, "") or "")
                c.font = _FONT_BODY
                c.border = _BORDER_THIN
        fin_ya = inicio_ya + 2 + len(ya_informadas)
    else:
        c = ws.cell(row=inicio_ya + 2, column=1, value="Ninguna causa repetida de los últimos 4 días")
        c.font = _FONT_BODY
        ws.merge_cells(start_row=inicio_ya + 2, start_column=1, end_row=inicio_ya + 2, end_column=6)
        fin_ya = inicio_ya + 3

    # ── Tabla de transparencia CBR ──
    inicio_excl = fin_ya + 2

    # Título
    cell_tit = ws.cell(row=inicio_excl, column=1, value="PROPIEDADES NUEVAS EXCLUIDAS (dominio >= 2019)")
    cell_tit.font = Font(bold=True, color="FFFFFF", size=11)
    cell_tit.fill = PatternFill("solid", fgColor="8B0000")  # rojo oscuro
    ws.merge_cells(start_row=inicio_excl, start_column=1, end_row=inicio_excl, end_column=4)
    ws.row_dimensions[inicio_excl].height = 20

    # Headers
    headers_cbr = ["Tribunal", "ROL", "Año", "Año Dominio"]
    for ci, h in enumerate(headers_cbr, 1):
        cell = ws.cell(row=inicio_excl + 1, column=ci, value=h)
        cell.font = Font(bold=True, color="FFFFFF", size=10)
        cell.fill = PatternFill("solid", fgColor="1F4E79")
        cell.alignment = _ALIGN_CENTER
        cell.border = _BORDER_THIN

    ws.row_dimensions[inicio_excl + 1].height = 18

    # Filas de datos
    if excluidos:
        for fi, exc in enumerate(excluidos):
            r_ex = inicio_excl + 2 + fi
            ws.cell(row=r_ex, column=1, value=exc.get("tribunal", "") or "")
            ws.cell(row=r_ex, column=2, value=exc.get("rol", "") or "")
            ws.cell(row=r_ex, column=3, value=exc.get("año", "") or "")
            ws.cell(row=r_ex, column=4, value=exc.get("cbr_anio", "") or "")
            for ci in range(1, 5):
                ws.cell(row=r_ex, column=ci).font = _FONT_BODY
                ws.cell(row=r_ex, column=ci).border = _BORDER_THIN
            ws.row_dimensions[r_ex].height = 16
    else:
        r_ex = inicio_excl + 2
        cell = ws.cell(row=r_ex, column=1, value="Sin exclusiones por CBR en esta edición")
        cell.font = _FONT_BODY
        ws.merge_cells(start_row=r_ex, start_column=1, end_row=r_ex, end_column=4)
        ws.row_dimensions[r_ex].height = 16

    # ── Tabla de causas descartadas por parámetros ──
    if excluidos:
        ultima_fila_cbr = inicio_excl + 2 + len(excluidos)
    else:
        ultima_fila_cbr = inicio_excl + 2
    inicio_desc = ultima_fila_cbr + 3  # 2 filas en blanco después de la tabla CBR

    cell_tit2 = ws.cell(row=inicio_desc, column=1, value="CAUSAS DESCARTADAS POR PARÁMETROS")
    cell_tit2.font = Font(bold=True, color="FFFFFF", size=11)
    cell_tit2.fill = PatternFill("solid", fgColor="8B0000")
    ws.merge_cells(start_row=inicio_desc, start_column=1, end_row=inicio_desc, end_column=5)
    ws.row_dimensions[inicio_desc].height = 20

    headers_desc = ["Tribunal", "ROL", "Año", "Motivo", "Monto (CLP)"]
    for ci, h in enumerate(headers_desc, 1):
        cell = ws.cell(row=inicio_desc + 1, column=ci, value=h)
        cell.font = Font(bold=True, color="FFFFFF", size=10)
        cell.fill = PatternFill("solid", fgColor="1F4E79")
        cell.alignment = _ALIGN_CENTER
        cell.border = _BORDER_THIN
    ws.row_dimensions[inicio_desc + 1].height = 18

    if descartados:
        for fi, d in enumerate(descartados):
            r_d = inicio_desc + 2 + fi
            ws.cell(row=r_d, column=1, value=d.get("tribunal", "") or "")
            ws.cell(row=r_d, column=2, value=d.get("rol", "") or "")
            ws.cell(row=r_d, column=3, value=d.get("año", "") or "")
            ws.cell(row=r_d, column=4, value=d.get("motivo", "") or "")
            monto_val = d.get("monto")
            if monto_val:
                cell_m = ws.cell(row=r_d, column=5, value=monto_val)
                cell_m.number_format = '#,##0'
            else:
                cell_m = ws.cell(row=r_d, column=5, value="")
            for ci in range(1, 6):
                ws.cell(row=r_d, column=ci).font = _FONT_BODY
                ws.cell(row=r_d, column=ci).border = _BORDER_THIN
            ws.row_dimensions[r_d].height = 16
    else:
        r_d = inicio_desc + 2
        cell = ws.cell(row=r_d, column=1, value="Sin causas descartadas por parámetros en esta edición")
        cell.font = _FONT_BODY
        ws.merge_cells(start_row=r_d, start_column=1, end_row=r_d, end_column=5)
        ws.row_dimensions[r_d].height = 16

    # ── Tanda 6, T2. Oficinas, sitios sin casa y terrenos, al final y aparte, solo por si acaso (Diego, 13 de Noviembre) ──
    apartadas = apartadas or []
    if apartadas:
        inicio_ap = inicio_desc + 2 + max(len(descartados), 1) + 2
        cell_ap = ws.cell(row=inicio_ap, column=1, value="OFICINAS, SITIOS Y TERRENOS (APARTE, SOLO POR SI ACASO)")
        cell_ap.font = Font(bold=True, color="FFFFFF", size=11)
        cell_ap.fill = PatternFill("solid", fgColor="595959")
        ws.merge_cells(start_row=inicio_ap, start_column=1, end_row=inicio_ap, end_column=7)
        ws.row_dimensions[inicio_ap].height = 20
        for ci, h in enumerate(["Tribunal", "ROL", "Año", "Dirección", "Tipo Inmu", "Comuna", "Motivo"], 1):
            cell = ws.cell(row=inicio_ap + 1, column=ci, value=h)
            cell.font = Font(bold=True, color="FFFFFF", size=10)
            cell.fill = PatternFill("solid", fgColor="1F4E79")
            cell.alignment = _ALIGN_CENTER
            cell.border = _BORDER_THIN
        for fi, d in enumerate(_con_direccion_dividida(apartadas)):
            r_a = inicio_ap + 2 + fi
            for ci, k in enumerate(["tribunal", "rol", "año", "dir_limpia", "tipo_inmu", "comuna", "motivo"], 1):
                cell = ws.cell(row=r_a, column=ci, value=d.get(k, "") or "")
                cell.font = _FONT_BODY
                cell.border = _BORDER_THIN
                cell.alignment = Alignment(horizontal="left", vertical="center", wrap_text=(k == "dir_limpia"))
            ws.row_dimensions[r_a].height = 30

    _reubicar_tablas_de_abajo(ws, inicio_sr, fin_sr)                    # 12 de Diciembre de 2026 (Diego)


# ─────────────────────────────────────────────────────────────────
# Hoja Resumen
# ─────────────────────────────────────────────────────────────────

# Lo que lee el abogado en la hoja Resumen cuando el informe puede estar incompleto.
# El programa corre solo en un servidor de internet, no en su computador.
PASOS_SI_FALLA = [
    "1. Este informe lo hace un programa que funciona solo en internet. Usted no tiene que ejecutar nada en su computador.",
    "2. Arriba dice qué parte no se pudo leer y por qué.",
    "3. Esa parte la puede revisar directamente en El Mercurio, Clasificados, sección 1616.",
    "4. Diego recibe este mismo correo y revisa qué pasó. Si tiene dudas, escríbale.",
]

def _escribir_hoja_resumen(wb: openpyxl.Workbook, causas: list[dict], metricas: dict | None = None) -> None:
    """Crea la pestaña Resumen con estadísticas de la ejecución."""
    ws = wb.create_sheet("Resumen")
    ws.sheet_properties.tabColor = "1F4E79"
    metricas = metricas or {}

    # Anchos de columna
    ws.column_dimensions["A"].width = 32
    ws.column_dimensions["B"].width = 14
    ws.column_dimensions["C"].width = 30

    fecha_hoy = fecha_palabras(datetime.date.today().isoformat())

    # Contadores
    total = len(causas)

    # ── Helpers de escritura ──
    def titulo(row, texto):
        cell = ws.cell(row=row, column=1, value=texto)
        cell.font = Font(bold=True, color="FFFFFF", size=12)
        cell.fill = _FILL_HEADER
        cell.alignment = _ALIGN_LEFT
        ws.merge_cells(f"A{row}:C{row}")
        ws.row_dimensions[row].height = 20

    def fila(row, label, valor, nota="", fill=None):
        c1 = ws.cell(row=row, column=1, value=label)
        c2 = ws.cell(row=row, column=2, value=valor)
        c3 = ws.cell(row=row, column=3, value=nota)
        c1.font = c3.font = _FONT_BODY
        c2.font = _FONT_BOLD
        c2.alignment = _ALIGN_RIGHT
        if fill:
            c1.fill = c2.fill = c3.fill = fill
        ws.row_dimensions[row].height = 16

    def espacio(row):
        ws.row_dimensions[row].height = 8

    # ── Título ──
    r = 1
    ws.merge_cells(f"A{r}:C{r}")
    cell = ws.cell(row=r, column=1, value="RESUMEN — ANÁLISIS DE REMATES JUDICIALES")
    cell.font = Font(bold=True, color="FFFFFF", size=14)
    cell.fill = PatternFill("solid", fgColor="0D2D4F")
    cell.alignment = _ALIGN_CENTER
    ws.row_dimensions[r].height = 28

    r += 1
    fila(r, "Fecha de procesamiento:", fecha_hoy)

    ediciones = metricas.get("ediciones") or []
    r += 1; fila(r, "Ediciones revisadas:", ", ".join(fecha_palabras(e) for e in ediciones) or "ninguna")

    r += 1; espacio(r)
    r += 1; titulo(r, "TOTALES")
    r += 1; fila(r, "Causas nuevas (tabla principal)", total)
    r += 1; fila(r, "  de ellas, para revisar", sum(1 for c in causas if c.get("revisar")))
    r += 1; fila(r, "Avisos sin número de rol", len(metricas.get("sin_rol") or []))
    r += 1; fila(r, "Excluidas por dominio 2019 o posterior", len(metricas.get("excluidos_cbr") or []))
    r += 1; fila(r, "Descartadas por parámetros", len(metricas.get("descartados") or []))
    r += 1; fila(r, "Ya informadas en los últimos 4 días", len(metricas.get("ya_informadas") or []))
    r += 1; fila(r, "Oficinas, sitios y terrenos (tabla aparte al final)", len(metricas.get("apartadas") or []))

    r += 1; espacio(r)
    r += 1; titulo(r, "INTELIGENCIA ARTIFICIAL (Claude Haiku, solo direcciones)")
    ia = metricas.get("ia") or {}
    r += 1; fila(r, "  Avisos leídos", ia.get("leidos", 0))
    r += 1; fila(r, "  Consultas nuevas (las repetidas no se cobran)", ia.get("llamadas", 0))
    r += 1; fila(r, "  Tokens entrada", f"{metricas.get('tokens_input', 0):,}")
    r += 1; fila(r, "  Tokens salida", f"{metricas.get('tokens_output', 0):,}")
    r += 1; fila(r, "  Costo estimado", f"USD {metricas.get('costo_usd', 0):.4f}")

    # ── Lectura incompleta. Qué pasó y qué hacer, en palabras simples (decisión de Diego del 17 de Octubre) ──
    fallos = metricas.get("fallos", []) or []
    if fallos:
        r = ws.max_row + 2
        c = ws.cell(row=r, column=1, value="ATENCIÓN. ESTE INFORME PUEDE ESTAR INCOMPLETO")
        c.font = Font(bold=True, color="FFFFFF", size=12)
        c.fill = PatternFill("solid", fgColor="C00000")
        ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=3)
        for x in fallos:
            r += 1; ws.cell(row=r, column=1, value="• " + x)
        r += 2; ws.cell(row=r, column=1, value="QUÉ HACER").font = _FONT_BOLD
        for x in PASOS_SI_FALLA:
            r += 1; ws.cell(row=r, column=1, value=x)
    otros = metricas.get("avisos_programa", []) or []
    if otros:
        r = ws.max_row + 2
        ws.cell(row=r, column=1, value="Notas de la lectura (no requieren acción)").font = _FONT_BOLD
        for x in otros:
            r += 1; ws.cell(row=r, column=1, value=x)



# ─────────────────────────────────────────────────────────────────
# FUNCIÓN PÚBLICA 1: actualizar_historial
# ─────────────────────────────────────────────────────────────────

def actualizar_historial(causas: list[dict], ya_informadas: list[dict] | None = None) -> None:
    """
    Anota en la hoja CAUSAS de causas_ojv.xlsx cada día en que una causa salió en El Mercurio.

    Solo hace APPEND, nunca borra ni cambia filas. Regla de los 4 días (20 de Octubre de 2026). Se agrega una fila por
    causa y por edición, con la fecha de la edición en FECHA_PROCESADO, tanto para las causas nuevas como para las ya
    informadas. No se repite la misma causa con la misma fecha (llave rol-año|tribunal más fecha).

    Args:
        causas: tabla principal completa. Las que tienen algo por revisar también se anotan, porque la causa existe y salió
                en el diario (decisión de Diego del 20 de Octubre, reemplaza la del 17 de Octubre)
        ya_informadas: causas republicadas dentro de los 4 días
    """
    ya_informadas = ya_informadas or []
    log.info(f"Actualizando historial — {len(causas)} causa(s) nuevas y {len(ya_informadas)} ya informadas")

    wb = openpyxl.load_workbook(CAUSAS_XLSX)

    if SHEET_CAUSAS not in wb.sheetnames:
        ws = wb.create_sheet(SHEET_CAUSAS)
        ws.append(["ROL", "AÑO", "CORTE", "TRIBUNAL", "FECHA_PROCESADO"])
        log.warning(f"Hoja '{SHEET_CAUSAS}' no existía — se creó")
    else:
        ws = wb[SHEET_CAUSAS]
        # Agregar cabecera FECHA_PROCESADO si el sheet existente no la tiene
        if ws.cell(1, 5).value != "FECHA_PROCESADO":
            ws.cell(1, 5).value = "FECHA_PROCESADO"

    # Pares (llave, fecha) ya anotados, para no repetir el mismo día
    ya_anotados: set[tuple[str, str]] = set()
    for row in ws.iter_rows(min_row=2, values_only=True):
        if row[0] and row[1]:
            f = row[4] if len(row) > 4 else None
            f = f.date().isoformat() if isinstance(f, datetime.datetime) else (f.isoformat() if isinstance(f, datetime.date) else str(f or "")[:10])
            ya_anotados.add((_clave_causa(row[0], row[1], row[3] if len(row) > 3 else None), f))

    fecha_hoy = datetime.date.today().isoformat()
    agregados = 0

    for c in list(causas) + list(ya_informadas):
        if not str(c.get("rol", "")).strip():
            continue
        clave = _clave_causa(c.get("rol", ""), c.get("año", ""), c.get("tribunal"))
        for fecha in (c.get("ediciones") or [fecha_hoy]):
            if (clave, fecha) in ya_anotados:
                continue
            ws.append([
                c.get("rol", ""),
                c.get("año", ""),
                c.get("corte", ""),
                c.get("tribunal", ""),
                fecha,
            ])
            ya_anotados.add((clave, fecha))
            agregados += 1

    wb.save(CAUSAS_XLSX)
    log.info(f"Historial actualizado: {agregados} fila(s) agregadas")


# ─────────────────────────────────────────────────────────────────
# FUNCIÓN PÚBLICA 2: generar_reporte
# ─────────────────────────────────────────────────────────────────

def nombre_ediciones(ediciones: list) -> str:
    """['2026-10-17'] da '17 de octubre del 2026'. Un lote del mismo mes da '14 al 17 de octubre del 2026'.
    Si cambia el mes, '30 de septiembre al 2 de octubre del 2026' (formato pedido por Diego el 17 de Octubre)."""
    eds = sorted(ediciones)
    if len(eds) == 1:
        return fecha_palabras(eds[0])
    a, b = fecha_palabras(eds[0]), fecha_palabras(eds[-1])
    if eds[0][:7] == eds[-1][:7]:
        return f"{int(eds[0][8:10])} al {b}"
    if eds[0][:4] == eds[-1][:4]:
        return f"{a.rsplit(' del ', 1)[0]} al {b}"
    return f"{a} al {b}"


def generar_reporte(causas: list[dict], metricas: dict | None = None) -> str:
    """
    Genera el Excel del día con:
      - Pestaña "Remates" (todas las causas, ordenadas por corte y tribunal)
      - Pestaña "Resumen"  (estadísticas y notas)

    Args:
        causas: lista de dicts (output del pipeline completo)

    Returns:
        Ruta del archivo generado.
    """
    metricas = metricas or {}
    fallos = metricas.get("fallos", []) or []
    log.info(f"Generando reporte — {len(causas)} causa(s)")
    if fallos:
        log.error("Reporte INCOMPLETO. %s", " | ".join(fallos))

    # Ordenar por corte (Santiago, San Miguel, regiones) y ordinal de tribunal
    regiones = _ordenar_regiones(causas)

    log.info(f"  Remates: {len(regiones)}")

    # Crear workbook
    wb = openpyxl.Workbook()
    wb.remove(wb.active)  # quitar hoja vacía por defecto

    _escribir_hoja_datos(wb, regiones, "Remates", excluidos=metricas.get("excluidos_cbr", []), descartados=metricas.get("descartados", []), sin_rol=metricas.get("sin_rol", []), ya_informadas=metricas.get("ya_informadas", []), apartadas=metricas.get("apartadas", []))
    _escribir_hoja_resumen(wb, causas, metricas=metricas)

    # Resumen queda al final (la hoja de detalle es la primera pestaña visible)
    # Resumen ya se creó después de Remates, así que ya está al final.
    # Si hubiera más hojas, mover explícitamente:
    idx_resumen = wb.sheetnames.index("Resumen")
    if idx_resumen != len(wb.sheetnames) - 1:
        wb.move_sheet("Resumen", offset=len(wb.sheetnames) - 1 - idx_resumen)

    # Guardar — si el archivo del día ya existe y está bloqueado, agregar hora
    os.makedirs(REPORTES_DIR, exist_ok=True)
    fecha = nombre_ediciones(metricas.get("ediciones") or [datetime.date.today().isoformat()])
    # Un informe al que le falta algo se nombra distinto, para que se note con solo mirar la carpeta.
    sufijo = " INCOMPLETO" if fallos else ""
    ruta  = os.path.join(REPORTES_DIR, f"Reporte {fecha}{sufijo}.xlsx")
    if os.path.exists(ruta):
        try:
            import tempfile, shutil
            tmp = ruta + ".tmp"
            wb.save(tmp)
            shutil.move(tmp, ruta)
        except (PermissionError, OSError):
            hora = datetime.datetime.now().strftime("%H%M")
            ruta = os.path.join(REPORTES_DIR, f"Reporte {fecha}{sufijo} {hora}.xlsx")
            wb.save(ruta)
    else:
        wb.save(ruta)

    log.info(f"Reporte guardado: {ruta}")

    return ruta


# ─────────────────────────────────────────────────────────────────
# Standalone: genera reporte con datos sintéticos para probar formato
# ─────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    import sys

    if "--demo" in sys.argv:
        # Genera un reporte de demostración sin correr el pipeline
        import random
        random.seed(42)

        comunas_r = ["Valparaíso", "Concepción", "Temuco", "La Serena", "Iquique"]

        causas_demo = []
        for i in range(1, 26):
            causas_demo.append({
                "rol":         str(30000 + i),
                "año":         str(random.randint(2015, 2023)),
                "corte":       f"C.A. de {random.choice(comunas_r)}",
                "tribunal":    f"{i}° Juzgado Civil de Concepción",
                "demandante":  random.choice(["Banco BCI", "Banco Itaú Chile", "Banco Santander"]),
                "demandado":   f"Deudor Demo {i}",
                "direccion":   f"Calle Demo {i * 100}",
                "comuna":      random.choice(comunas_r),
                "region_rm":   False,
            })

        print(f"Generando reporte demo con {len(causas_demo)} causas...")
        ruta = generar_reporte(causas_demo)
        print(f"Reporte creado: {ruta}")
