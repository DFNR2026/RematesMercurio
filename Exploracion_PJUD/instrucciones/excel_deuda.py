"""Agrega la Deuda del PJUD a una copia del Excel del robot Mercurio.

Uso
    python excel_deuda.py --entrada "Reporte ... .xlsx" --resultados resultados.json --salida "Reporte ... (con Deuda).xlsx"

Qué hace
    Abre la hoja "Remates", busca en la fila 1 las columnas ROL, Año y Tribunal por su nombre
    (no por su letra, así funciona con o sin las columnas de inciti), y agrega al final cuatro
    columnas, Deuda UF, Deuda CLP, Observación deuda y Otros créditos. Si ya existen, las reutiliza.
    Llena solo la tabla principal (desde la fila 2 hasta la primera fila sin ROL).
    Ajusta el texto largo de toda la hoja y calcula el alto de cada fila. Respeta la alineación
    vertical que ya trae cada celda (Valor UF y Valor CLP del robot van centrados, pedido de Diego
    del 1 de Diciembre de 2026) y pone arriba solo las que no tienen ninguna.
    Nunca modifica el archivo de entrada.

Formato de resultados.json, una lista con un objeto por causa revisada
    [{"rol": "9050", "anio": "2023", "tribunal": "4° Juzgado Civil de Santiago",
      "deuda_uf": null, "deuda_clp": 21118543,
      "observacion": "Mandamiento del 14 de julio del 2023 (folio 1, cuaderno de apremio). ...",
      "otros_creditos": "168,345102 UF del Rol C-11159-2025, 8° Juzgado Civil de Santiago (folio 20, ...)"}]
    deuda_uf y deuda_clp van como número o null. Nunca se convierte una moneda en la otra.
    otros_creditos es texto, vacío o ausente si no hay (versión 6, 2 de Diciembre de 2026).

Salida por pantalla
    Cuántas causas tiene la tabla principal, cuántas se llenaron, cuáles quedaron sin revisar
    y qué resultados no calzaron con ninguna fila (eso último indica un error y hay que revisarlo).
"""
import argparse
import json
import sys
import unicodedata
from copy import copy

import openpyxl
from openpyxl.cell.rich_text import CellRichText, TextBlock

COLS_NUEVAS = [("Deuda UF", 13, "#,##0.0000"), ("Deuda CLP", 15, '"$"#,##0'), ("Observación deuda", 60, None),
               ("Otros créditos", 45, None)]
SIN_REVISAR = "No revisada."


def norm(x):
    s = unicodedata.normalize("NFD", str(x or ""))
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    for ch in "°ºª":
        s = s.replace(ch, "")
    return " ".join(s.split()).lower()


def llave(rol, anio, tribunal):
    return (str(rol).strip(), str(anio).strip(), norm(tribunal))


def nlineas(texto, ancho):
    cpl = max(1, int(ancho * 1.05))
    n = 0
    for par in str(texto).split("\n"):
        linea = 0
        n += 1
        for w in par.split(" "):
            largo = len(w)
            if linea == 0:
                linea = largo
            elif linea + 1 + largo <= cpl:
                linea += 1 + largo
            else:
                n += 1
                linea = largo
            while linea > cpl:
                n += 1
                linea -= cpl
    return n


def es_angosta(c, fin, angostas):
    """Corte y Tribunal van angostos y cortados a propósito (Diego, 12 de Diciembre de 2026). No se ajustan ni dan alto."""
    if c.row <= fin and c.column in angostas:
        return True
    return isinstance(c.value, CellRichText) and any(isinstance(b, TextBlock) and b.font.sz == 6 for b in c.value)


def ajustar_hoja(ws, fin=1, angostas=()):
    """Texto largo ajustado y alto de fila calculado en toda la hoja (menos filas combinadas)."""
    combinadas = {r for rg in ws.merged_cells.ranges for r in range(rg.min_row, rg.max_row + 1)}
    for r in range(2, ws.max_row + 1):
        if r in combinadas:
            continue
        celdas = [c for c in ws[r] if c.value not in (None, "") and not es_angosta(c, fin, angostas)]
        if not celdas:
            continue
        maximo = 1
        for c in celdas:
            ancho = ws.column_dimensions[c.column_letter].width or 8.43
            n = nlineas(c.value, ancho)
            al = copy(c.alignment)
            if not al.vertical:
                al.vertical = "top"
            if n > 1:
                al.wrap_text = True
            c.alignment = al
            maximo = max(maximo, n)
        ws.row_dimensions[r].height = max(16, round(maximo * 13.5 + 3, 1))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--entrada", required=True)
    ap.add_argument("--resultados", required=True)
    ap.add_argument("--salida", required=True)
    a = ap.parse_args()
    if a.entrada == a.salida:
        sys.exit("ERROR. La salida no puede ser el mismo archivo de entrada.")

    resultados = json.load(open(a.resultados, encoding="utf-8"))
    por_llave = {llave(x["rol"], x["anio"], x["tribunal"]): x for x in resultados}

    # rich_text=True conserva el aviso de tribunal lento en negrita y rojo de Observaciones (11 de Diciembre de 2026).
    wb = openpyxl.load_workbook(a.entrada, rich_text=True)
    if "Remates" not in wb.sheetnames:
        sys.exit("ERROR. El Excel no tiene la hoja Remates.")
    ws = wb["Remates"]

    enc = {}
    ultima = 0
    for c in ws[1]:
        if c.value not in (None, ""):
            enc[norm(c.value)] = c.column
            ultima = max(ultima, c.column)
    for nombre in ("rol", "ano", "tribunal"):
        if nombre not in enc:
            sys.exit(f"ERROR. No encontré la columna {nombre} en la fila 1. Encabezados {list(enc)}")
    c_rol, c_anio, c_trib = enc["rol"], enc["ano"], enc["tribunal"]

    # Fin de la tabla principal. Primera fila sin ROL numérico.
    fin = 1
    for r in range(2, ws.max_row + 1):
        v = ws.cell(r, c_rol).value
        if v is None or not str(v).strip().isdigit():
            break
        fin = r

    hdr_ref = ws.cell(1, ultima)
    cols = {}
    for nombre, ancho, formato in COLS_NUEVAS:
        if norm(nombre) in enc:
            col = enc[norm(nombre)]
        else:
            ultima += 1
            col = ultima
            h = ws.cell(1, col)
            h.value = nombre
            h._style = copy(hdr_ref._style)
            ws.column_dimensions[h.column_letter].width = ancho
        cols[nombre] = (col, formato)

    usados = set()
    llenas, sin = 0, []
    for r in range(2, fin + 1):
        k = llave(ws.cell(r, c_rol).value, ws.cell(r, c_anio).value, ws.cell(r, c_trib).value)
        x = por_llave.get(k)
        ref = ws.cell(r, c_trib)
        valores = {"Deuda UF": None, "Deuda CLP": None, "Observación deuda": SIN_REVISAR, "Otros créditos": None}
        if x:
            usados.add(k)
            llenas += 1
            valores = {"Deuda UF": x.get("deuda_uf"), "Deuda CLP": x.get("deuda_clp"),
                       "Observación deuda": x.get("observacion") or "",
                       "Otros créditos": x.get("otros_creditos") or None}
        else:
            sin.append(f"{k[0]}-{k[1]} {ws.cell(r, c_trib).value}")
        for nombre, (col, formato) in cols.items():
            c = ws.cell(r, col)
            c._style = copy(ref._style)
            c.value = valores[nombre]
            if formato:
                c.number_format = formato

    letra_fin = ws.cell(1, ultima).column_letter
    ws.auto_filter.ref = f"A1:{letra_fin}{fin}"
    ajustar_hoja(ws, fin, {c_trib, enc.get("corte")})
    sobrantes = [f"{k[0]}-{k[1]} {k[2]}" for k in por_llave if k not in usados]
    if not sobrantes:
        wb.save(a.salida)

    print(f"Tabla principal {fin - 1} causas. Llenas {llenas}. Sin revisar {len(sin)}.")
    for s in sin:
        print(f"  sin revisar {s}")
    if sobrantes:
        print("ATENCIÓN. Resultados que no calzaron con ninguna fila del Excel")
        for s in sobrantes:
            print(f"  {s}")
        sys.exit(2)


if __name__ == "__main__":
    main()
