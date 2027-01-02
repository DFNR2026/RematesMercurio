"""La tabla principal del día como datos, para los sets semanales de Ventas en Agendar_Remates (1 de Enero de 2027, Diego).

main.py anota las causas del día en _principal_hoy.csv y servidor/diario.py las suma a estado/principal.csv en Supabase. Lleva solo lo
que la agenda necesita para encontrar la causa y su tasación. Sin demandante ni demandado. No cambia el Excel ni el correo."""
import csv
import datetime as dt
import io
from pathlib import Path

ARCHIVO = Path(__file__).resolve().parent.parent / "_principal_hoy.csv"
COLUMNAS = ["edicion", "causa", "direccion", "comuna", "rol_avaluo", "valor_clp", "texto", "n_propiedades"]


def filas_de(causas: list[dict]) -> list[dict]:
    salida = []
    for c in causas:
        clp = c.get("tas_clp")
        uf = c.get("tas_uf")
        salida.append({"edicion": max(c.get("ediciones") or [dt.date.today().isoformat()]),
                       "causa": f"{c.get('rol', '')}-{c.get('año', '')}|{c.get('tribunal', '')}",
                       "direccion": c.get("direccion") or "", "comuna": c.get("comuna") or "", "rol_avaluo": c.get("tas_rol") or "",
                       "valor_clp": int(clp) if clp else "", "texto": uf if isinstance(uf, str) else "", "n_propiedades": c.get("n_propiedades") or 1})
    return salida


def a_texto(filas: list[dict]) -> str:
    b = io.StringIO()
    w = csv.DictWriter(b, COLUMNAS, lineterminator="\n", extrasaction="ignore")
    w.writeheader()
    w.writerows(filas)
    return b.getvalue()


def anotar(causas: list[dict], archivo: Path | None = None) -> int:
    filas = filas_de(causas)
    Path(archivo or ARCHIVO).write_text(a_texto(filas), encoding="utf-8", newline="")
    return len(filas)


def sumar(texto_antes: str, texto_hoy: str) -> str:
    """Une lo acumulado con lo de hoy, una fila por edición y causa. Si la causa de hoy ya estaba, manda la última lectura, pero una
    tasación ya guardada no se pierde porque un intento posterior venga sin ella."""
    filas = {(f["edicion"], f["causa"]): f for f in csv.DictReader(io.StringIO(texto_antes))}
    for f in csv.DictReader(io.StringIO(texto_hoy)):
        previa = filas.get((f["edicion"], f["causa"]))
        if previa and previa.get("valor_clp") and not f.get("valor_clp"):
            f = {**f, "valor_clp": previa["valor_clp"], "rol_avaluo": previa.get("rol_avaluo") or f.get("rol_avaluo"), "texto": previa.get("texto")}
        filas[(f["edicion"], f["causa"])] = f
    return a_texto([filas[k] for k in sorted(filas)])
