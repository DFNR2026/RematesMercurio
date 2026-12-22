"""Tanda 9 (kaizen de Diciembre de 2026), dirección. Aplica los arreglos sobre una copia del proyecto o sobre D:\\Mercurio.
Uso.  python -I aplicar_tanda9.py RAIZ [ARREGLO ...]     (sin arreglos los aplica todos)
Exige el texto original exacto. Si algo no calza no escribe nada."""
import shutil, sys
from pathlib import Path
raiz = Path(sys.argv[1]); pedidos = sys.argv[2:] or ["D13", "D14", "D15", "D16", "D17", "M2"]
DIR, NUM, EXT, TAS = "motor/direccion.py", "motor/numeros_texto.py", "motor/extraccion.py", "motor/tasacion.py"
C = []
def c(a, f, viejo, nuevo): C.append((a, f, viejo, nuevo))

# D13. Taller como tipo de unidad (17442-2023)
c("D13", DIR, r'_UNIDAD = re.compile(r"\b(departamento|depto|dpto|casa|oficina|local|vivienda|unidad|bodega|estacionamiento|lote|sitio|parcela)(?:s|es)?\b", re.I)',
  r'''# Tanda 9, tipo D13 (21 de Diciembre de 2026). También "taller" ("el taller N° 5 del edificio", rol 17442-2023).
_UNIDAD = re.compile(r"\b(departamento|depto|dpto|casa|oficina|local|taller|vivienda|unidad|bodega|estacionamiento|lote|sitio|parcela)(?:s|es)?\b", re.I)''')

c("D13", TAS, '''        caso = {**partes, "comunaCode": codigo}
''', '''        # Tanda 9, D13 (21 de Diciembre de 2026). Un taller o un local no se busca, porque "taller 5" calzaría con el
        # departamento 5 del mismo edificio y se pagaría una tasación equivocada (17442-2023).
        if re.match(r"(?i)(?:taller|local)\\b", partes["unidad"] or ""):
            _poner(c, T_NO_HAB)
            anotar_busqueda(archivo, hoy, c, p, codigo, partes, T_NO_HAB, "el aviso dice taller o local", estados, [], rol_imp)
            return
        caso = {**partes, "comunaCode": codigo}
''')

# D14. La unidad tal cual está impresa en otra parte del aviso (22524-2024, 15214-2024)
c("D14", DIR, '''            if not _UNIDAD.search(norm(unidad)) or (unidad_clave(unidad) or ("",))[0] not in tipos_frase:
''', '''            if not _UNIDAD.search(norm(unidad)) or ((unidad_clave(unidad) or ("",))[0] not in tipos_frase
                                                    and not _unidad_impresa(unidad, texto)):
''')
c("D14", DIR, '''def verificar_inmueble(x: dict, texto: str) -> dict:
''', '''def _unidad_impresa(unidad: str, texto: str) -> bool:
    """Tanda 9, tipo D14 (21 de Diciembre de 2026). La IA copió la frase "Unidad A13 del sector A" y dio "casa A13", que el
    aviso imprime unas palabras después (rol 22524-2024, y "casa F doce" en 15214-2024). Vale solo si la unidad completa,
    tipo y número, está escrita igual en el aviso."""
    u = norm(unidad)
    return bool(re.search(r"\\d", u)) and re.search(rf"(?<!\\w){re.escape(u)}(?!\\w)", norm(unidad_en_cifras(texto))) is not None


def verificar_inmueble(x: dict, texto: str) -> dict:
''')

# D15. Punto o coma de miles en el número de la calle (9860-2024)
c("D15", DIR, '''def numeros_clave(t: str | None) -> tuple:
    return tuple(sorted((n.lstrip("0") or "0") for n in re.findall(r"\\d+", t or "")))
''', '''# Ciclo 2 de mejora, tipo D9 (8 de Noviembre de 2026). "departamento 2.708" es el 2708 y no el 2 (rol 14652-2025).
# Tanda 9, tipo D15 (21 de Diciembre de 2026). Lo mismo en el número de la calle. Una lectura dio "19.761" y la otra "19761"
# para "Los Peumos N° 19.761" y quedaba en rojo (rol 9860-2024).
_MILES = re.compile(r"(?<=\\d)\\.(?=\\d{3}(?!\\d))")


def numeros_clave(t: str | None) -> tuple:
    return tuple(sorted((n.lstrip("0") or "0") for n in re.findall(r"\\d+", _MILES.sub("", t or ""))))
''')
c("D15", DIR, '''# Ciclo 2 de mejora, tipo D9 (8 de Noviembre de 2026). "departamento 2.708" es el 2708 y no el 2 (rol 14652-2025).
_MILES = re.compile(r"(?<=\\d)\\.(?=\\d{3}(?!\\d))")

def unidad_en_cifras''', '''def unidad_en_cifras''')
c("D15", DIR, '''        en_frase = numeros_en(frase)
        pedidos = re.findall(r"\\d+", x.get("numero") or "")
''', '''        # D15. El diario a veces imprime la coma como separador de miles ("Nataniel Cox número 1,302").
        en_frase = numeros_en(frase) | {a + b for a, b in re.findall(r"(?<![\\d.,])(\\d{1,3}),(\\d{3})(?![\\d.,]*\\d)", frase)}
        num_ia = _MILES.sub("", x.get("numero") or "")
        pedidos = re.findall(r"\\d+", num_ia)
''')
c("D15", DIR, '''            partes = re.split(r"(\\d+)", x["numero"])
''', '''            partes = re.split(r"(\\d+)", num_ia)
''')
c("D15", DIR, '''    return [(n.lstrip("0") or "0") for n in re.findall(r"\\d+", x.get("numero") or "")]
''', '''    return [(n.lstrip("0") or "0") for n in re.findall(r"\\d+", _MILES.sub("", x.get("numero") or ""))]
''')

# D16. Letra pegada con guion a un número en palabras (1379-2025)
c("D16", NUM, '''    partes = re.split(r"(\\s+|-(?=[A-Za-z]\\b)|''', '''    # Tanda 9, tipo D16 (21 de Diciembre de 2026). También la letra antes del número, "B-cuatrocientos cinco" es "B-405"
    # (rol 1379-2025).
    partes = re.split(r"(\\s+|-(?=[A-Za-z]\\b)|(?<=(?<!\\w)[A-Za-z])-(?=[A-Za-z]{2})|''')

# D17. Pasaje cuyo nombre es un número en palabras y sin numeración (26166-2018)
c("D17", DIR, '''def verificar_inmueble(x: dict, texto: str) -> dict:
''', '''# Tanda 9, tipo D17 (21 de Diciembre de 2026). "Pasaje cincuenta y seis, de la manzana cuarenta y dos, que corresponde al
# lote número ocho" (rol 26166-2018). El nombre del pasaje es un número y no tiene numeración. La IA a veces da solo
# "Pasaje", y el "número" del lote se tomaba como el número de la calle que faltaba.
_SOLO_VIA = re.compile(r"(?:calle|pasaje|avenida|camino)", re.I)
_NUM_EN_PALABRAS = "|".join(sorted(PALABRAS - {"y", "mil", "un"}, key=len, reverse=True))
_NUMERO_DE_LOTE = re.compile(r"\\b(?:lote|manzana|plano)\\s+(?:n[°º.]|n[uú]mero\\b|nros?\\b)", re.I)
_LOTE_MANZANA = re.compile(r"\\b(lote|manzana)\\s+(?:n[°º.]?\\s*|n[uú]mero\\s+)?(\\d+(?:\\s?-?\\s?[A-Z])?|[A-Z])(?!\\w)")


def _completar_via(x: dict, texto: str) -> dict:
    """Si la IA dio solo "Pasaje", sin nombre ni número, y en su frase le sigue un número en palabras, ese es el nombre."""
    if x.get("tipo") != "calle" or x.get("numero") or not _SOLO_VIA.fullmatch((x.get("calle") or "").strip()):
        return x
    frase = buscar_frase(x.get("frase_direccion"), texto)
    m = re.search(rf"\\b{re.escape(x['calle'].strip())}\\s+(?:{_NUM_EN_PALABRAS})(?:\\s+(?:y\\s+)?(?:{_NUM_EN_PALABRAS}))*(?=\\s*(?:[,.;]|$))", frase or "", re.I)
    return dict(x, calle=m.group(0)) if m else x


def _lote_de_la_frase(frase: str) -> str:
    """'lote 8, manzana 42', para una calle sin numeración. Vacío si la frase no los trae."""
    v = {m.group(1).lower(): m.group(2) for m in reversed(list(_LOTE_MANZANA.finditer(palabras_a_cifras(frase) or "")))}
    return ", ".join(f"{k} {v[k]}" for k in ("lote", "manzana") if k in v)


def verificar_inmueble(x: dict, texto: str) -> dict:
''')
c("D17", DIR, '''        if not pedidos and _MARCA_NUMERO.search(frase):
''', '''        if not pedidos and _SOLO_VIA.fullmatch((x.get("calle") or "").strip()):
            motivos.append("La IA dio solo el tipo de la calle, sin su nombre ni su número.")
        if not pedidos and _MARCA_NUMERO.search(_NUMERO_DE_LOTE.sub(" ", frase)):
''')
c("D17", DIR, '''        direccion = (f"{x['calle'].strip()} {numero}" if numero else f"{x['calle'].strip()}{sn}") + (f", {unidad.strip()}" if unidad else "")
''', '''        # Sin numeración y con el lote en la misma frase, el lote y la manzana van en la dirección (D17)
        lote = _lote_de_la_frase(frase) if not numero and not unidad and not sn and _MARCA_NUMERO.search(frase) else ""
        direccion = (f"{x['calle'].strip()} {numero}" if numero else f"{x['calle'].strip()}{sn}") + (f", {unidad.strip()}" if unidad else f", {lote}" if lote else "")
''')
c("D17", DIR, '''    a, b = (l.get("inmuebles") or [] for l in lecturas[:2])
    base["lecturas_legibles"]''', '''    a, b = ([_completar_via(x, texto) for x in l.get("inmuebles") or []] for l in lecturas[:2])
    base["lecturas_legibles"]''')
c("D17", DIR, '''from motor.numeros_texto import numeros_en, palabras_a_cifras, _sin_tildes
''', '''from motor.numeros_texto import numeros_en, palabras_a_cifras, _sin_tildes, PALABRAS
''')

# M2. Dos remates numerados con el mismo mínimo (1297-2023)
c("M2", EXT, '''    # Un solo monto repetido es un solo remate. Varios montos, o el mismo monto para inmuebles distintos, son varios.
    if len({(h["monto"], h["moneda"]) for h in hallados}) == 1:
''', '''    # Tanda 9, M2 (21 de Diciembre de 2026). El mismo mínimo repetido para inmuebles numerados "1.-", "2.-" son varios remates
    # (1297-2023, dos departamentos de Quinta Avenida 1437, los dos con mínimo de 2.172 UF).
    numerados = _numerados(texto, hallados)
    if numerados:
        lista = []
        for k, h in enumerate(hallados, start=1):
            costas, _ = _costas(texto, h["fin"])
            lista.append({"monto": h["monto"], "moneda": h["moneda"], "costas_clp": costas, "cita": h["cita"], "inmueble": f"{k}.-"})
        return {"minimo": {"lista": lista}, "alertas": alertas}
    # Un solo monto repetido es un solo remate. Varios montos, o el mismo monto para inmuebles distintos, son varios.
    if len({(h["monto"], h["moneda"]) for h in hallados}) == 1:
''')
c("M2", EXT, '''def minimo_y_costas(texto: str) -> dict:
''', '''_NUMERAL = re.compile(r"(?<![\\w.,°º])(\\d{1,2})\\s*\\.\\s*-\\s*(?=(?:el|la|los|las|un|una|departamento|depto|casa|propiedad|inmueble|oficina|local|sitio|lote|parcela|unidad)\\b)", re.I)


def _numerados(texto: str, hallados: list) -> bool:
    """True si hay dos o más mínimos con el mismo monto y antes de cada uno va su número de lista, 1.-, 2.-, en orden."""
    if len(hallados) < 2 or len({(h["monto"], h["moneda"]) for h in hallados}) != 1:
        return False
    desde = 0
    for k, h in enumerate(hallados, start=1):
        ini = h["fin"] - len(h["cita"])
        if [int(m.group(1)) for m in _NUMERAL.finditer(texto, desde, ini)] != [k]:
            return False
        desde = h["fin"]
    return True


def minimo_y_costas(texto: str) -> dict:
''')

textos = {}
for a, f, v, n in C:
    if a not in pedidos: continue
    t = textos.get(f) or (raiz / f).read_bytes().decode("utf-8")
    crlf = "\r\n" in t
    if crlf: v, n = v.replace("\n", "\r\n"), n.replace("\n", "\r\n")
    if t.count(v) != 1: sys.exit(f"{a} en {f}. El texto original aparece {t.count(v)} veces, no se escribió nada.\n{v[:200]}")
    textos[f] = t.replace(v, n)
for f, t in textos.items():
    compile(t, f, "exec"); (raiz / f).write_bytes(t.encode("utf-8"))
# Las pruebas nuevas van a pruebas/
shutil.copytree(Path(__file__).resolve().parent / "pruebas", raiz / "pruebas", dirs_exist_ok=True)
print("Aplicados", ", ".join(pedidos), "en", ", ".join(textos))
