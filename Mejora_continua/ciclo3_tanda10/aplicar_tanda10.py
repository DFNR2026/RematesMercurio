"""Tanda 10 (kaizen de Diciembre de 2026). Se aplica DESPUÉS de la tanda 9.
TAS  motor/tasacion.py, torre del aviso, dos números de calle, sitio y manzana, y búsqueda que sigue.
DR1  motor/filtros.py, los remates de derechos van a Descartadas (Diego, 21 de Diciembre de 2026).
CR1  motor/cortador.py, avisos pegados después de "Secretaría.-", "EN QUINTO LLAMADO" y "EXTRACTO PARA PUBLICACIÓN".
Uso.  python -I aplicar_tanda10.py RAIZ [TAS DR1 CR1]     (sin arreglos los aplica todos)"""
import shutil, sys
from pathlib import Path
raiz = Path(sys.argv[1]); pedidos = sys.argv[2:] or ["TAS", "DR1", "CR1"]
C = []
_grupo = ["TAS", "motor/tasacion.py"]
def c(v, n): C.append((_grupo[0], _grupo[1], v, n))

c('''def partir(direccion, numero):
''', '''# Tanda 10 (21 de Diciembre de 2026). La torre o el edificio del aviso y del SII, y los avisos con dos números de calle.
_TORRE_AVISO = re.compile(r"\\b(?:[Tt]orre|TORRE|[Ee]dificio|EDIFICIO|[Bb]lock|BLOCK|[Bb]lok|[Bb]loque)\\s+(?:N[°º.]?\\s*|n[°º.]\\s*|[Nn][uú]mero\\s+|[Ll]etra\\s+)?"
                          r"['‘’“”\\"]?([A-Z]|[IVX]{1,4}|\\d{1,2})['‘’“”\\"]?(?![\\w\\-°º])")
_TORRE_SII = re.compile(r"\\b(?:EDIF|ED|TORRE|BLOCK|BL|BK)\\.?\\s?([A-Z]|[IVX]{1,4}|\\d{1,2})\\b")


_SITIO_MANZANA = re.compile(r"\\b(?:sitio|lote)\\s+(?:n[°º.]\\s*|n[uú]mero\\s+)?0*(\\d{1,4})\\s*,?\\s*(?:de\\s+la\\s+)?manzana\\s+(?:n[°º.]\\s*|n[uú]mero\\s+)?(\\d{1,3}|[A-Z])\\b", re.I)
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
''')
c('''    if any(k["exacto"] for k in cands):
''', '''    # Tanda 10. "DPA" es la torre A si el mismo edificio trae DPB, DPC o DPD, o si el aviso nombra su torre.
    con_a = bool(c.get("torre")) or any(re.fullmatch(r"DP[B-Z]", t) for k in cands for t in k["resto"])
    con_d = any(k["resto"] and re.fullmatch("[A-CE-Z]", k["resto"][0]) for k in cands)      # "A- 201", "B- 201" y "D- 201"
    for k in cands:
        k["resto"] = _separar_dp(k["resto"], con_a)
        if con_d and k["resto"] and k["resto"][0] == "D":
            k["resto"][0] = "~D"
        t = _TORRE_SII.search((k["x"].get("address") or "").upper())
        k["torre"] = t.group(1) if t else None
    if any(k["exacto"] for k in cands):
''')
c('''        ok = [k for k in cands if fichas(k["resto"]) == sorted(unidad)]
''', '''        ok = [k for k in cands if _fichas(k["resto"]) == sorted(unidad)]
        # Tanda 10. El aviso dice "departamento 201 ... torre B" y el SII "B- 201", "DPB 201" o "EDIF B DP 201".
        torre = c.get("torre")
        if torre and all(t.isdigit() for t in unidad):
            con_torre = [k for k in cands if _fichas(k["resto"]) == sorted(unidad + [torre])]
            if not con_torre:
                con_torre = [k for k in cands if k["torre"] == torre and [t for t in _fichas(k["resto"]) if t.isdigit()][-len(unidad):] == unidad]
            otras = [k for k in ok if k["torre"] and k["torre"] != torre]
            ok = con_torre or [k for k in ok if k not in otras]
''')
c('''        def fichas(r):
            return sorted(t for t in r if t not in TIPOS_SII)
''', "")
c('''            num = [k for k in cands if [t for t in fichas(k["resto"]) if t.isdigit()]''', '''            num = [k for k in cands if [t for t in _fichas(k["resto"]) if t.isdigit()]''')
c('''        cands.append({"x": x, "resto": resto, "exacto": exacto, "punt": puntaje_calle(calle, c["calle"])})
''', '''        if c.get("torre"):
            calle = _TORRE_SII.sub(" ", calle)        # tanda 10, "INDEPENDENCIA EDIF A 4599 DP 1004"
        cands.append({"x": x, "resto": resto, "exacto": exacto, "punt": puntaje_calle(calle, c["calle"])})
''')
c('''        ok = [k for k in cands if not k["resto"] or k["resto"][0] in LOTES]
''', '''        ok = [k for k in cands if not k["resto"] or k["resto"][0] in LOTES]
        # Tanda 10. "calle Holanda 901 y 903" es "HOLANDA 901 B 903" en el SII (15187-2025).
        otros = set(c.get("otros") or [])
        if not ok and otros:
            ok = [k for k in cands if otros & set(k["resto"]) and all(t in otros or re.fullmatch("[A-Z]", t) for t in k["resto"])]
        # Tanda 10. "sitio N° 01, de la manzana D" es "CS D 1" en el SII (9860-2024).
        if not ok and c.get("loteo"):
            ok = [k for k in cands if sorted(t.lstrip("0") for t in k["resto"] if t not in _PIEZA_SII) == c["loteo"]]
''')
c('''    return {"calle": calle, "numero": m.group(1), "unidad": unidad or None}
''', '''    partes = {"calle": calle, "numero": m.group(1), "unidad": unidad or None}
    otros = [n for n in re.findall(r"\\d+", num_txt[m.end():]) if n != m.group(1)]
    if otros:
        partes["otros"] = otros                   # tanda 10, "727 y 717" busca primero el 727 y después el 717
    return partes
''')
c('''def buscar_direccion(api, c, estados):
    """Hasta tres formas de buscar, igual que la versión 2. Para apenas haya resultados."""
    calle = re.sub(r"(?i)^(calle|pasaje|avenida|av\\.?|pje\\.?|psje\\.?|camino)\\s+", "", c["calle"]).strip()
    u = "".join(t for t in unidad_aviso(c) if t.isdigit())
    intentos = [("A", {"street": calle, "streetNumber": str(int(c["numero"])), "comunaCode": c["comunaCode"]}),
                ("B", {"street": c["calle"], "streetNumber": c["numero"], "comunaCode": c["comunaCode"]}),
                ("C", {"street": sin_tildes(calle), "streetNumber": str(int(c["numero"])), "comunaCode": c["comunaCode"]})]
    if u:
        intentos[0][1]["unitNumber"] = u
    fallas = 0
    for nombre, cuerpo in intentos:
        estado, res = _buscar_con_reintento(api, cuerpo, nombre, estados)
        if estado == 200 and res:
            return "ok", res
        if estado not in (200, 404):
            fallas += 1
    # Si alguna forma de buscar no tuvo respuesta, no se puede decir que no existe. Queda como falla del servicio.
    return ("falla" if fallas else "nada"), []
''', '''def _intentos(c):
    calle = re.sub(r"(?i)^(calle|pasaje|avenida|av\\.?|pje\\.?|psje\\.?|camino)\\s+", "", c["calle"]).strip()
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
''')
c('''        caso = {**partes, "comunaCode": codigo}
        situacion, res = buscar_direccion(api, caso, estados)
''', '''        caso = {**partes, "comunaCode": codigo, "torre": torre_aviso(c.get("_textos")),
                "loteo": loteo_aviso(c.get("_textos"))}
        situacion, res, caso = buscar_direccion(api, caso, estados)
''')

# --- DR1. Remates de derechos ---------------------------------------------------------------------------------------
_grupo[:] = ["DR1", "motor/filtros.py"]
c('''# --- Reparto en las tablas del Excel ---''', '''# --- Remates de derechos (decisión de Diego del 21 de Diciembre de 2026) -------------------------------------------------
# Cuando se remata solo una parte de los derechos sobre la propiedad ("el 6,25% de los derechos", "los derechos de don X en el
# inmueble"), la causa no interesa y va a Descartadas. Casi todos los avisos nombran los derechos en los bienes comunes, así que
# solo cuenta si los derechos son lo que se remata, sin otra propiedad nombrada entre el verbo y la palabra, y antes del mínimo.
_BIEN = r"(?:departamentos?|depto|inmuebles?|propiedad(?:es)?|casas?|sitios?|lotes?|parcelas?|unidad|oficinas?|bodegas?|estacionamientos?|terrenos?|viviendas?|hijuelas?)"
_PORCION = (r"(?:(?<![\\d,.])\\d{1,2}(?:,\\d+)?\\s*%|(?<!cien )\\bpor\\s+ciento)\\s*(?:\\([^)]{0,40}\\)\\s*)?(?:de\\s+|del\\s+|sobre\\s+)(?:los\\s+|la\\s+|el\\s+|sus\\s+)?"
            r"(?:acciones\\s+y\\s+)?(?:derechos\\b|dominio\\b|" + _BIEN + r"\\b)")
_DE_ALGUIEN = (r"(?<!totalidad de los )(?<!todos los )(?<!100% de los )\\bderechos\\s+(?:hereditarios\\s+|cuotativos\\s+)?(?:"
               r"(?:equivalentes?|iguales|ascendentes|correspondientes)\\s+al?\\s"
               r"|(?:del|de\\s+la|de\\s+los|de|de\\s+el)\\s+(?:don\\b|doña\\b|demandad|ejecutad|deudor|(?-i:[A-ZÁÉÍÓÚÑ][a-záéíóúñ]+\\s+[A-ZÁÉÍÓÚÑ]))"
               r"|(?:de\\s+)?que\\s+(?:es\\s+dueñ|posee|tiene|le\\s+corresponde)"
               r"|(?:sobre|en)\\s+(?:el\\s+|la\\s+|un\\s+|una\\s+)?" + _BIEN + r"\\b)")
_DERECHOS = re.compile(rf"{_PORCION}|{_DE_ALGUIEN}", re.I)
_VERBO_REMATE = re.compile(r"\\b(?:remat|subast)\\w*", re.I)


def remate_de_derechos(texto: str) -> str | None:
    \"\"\"'Remate de derechos (6,25%)' si el aviso remata solo derechos sobre la propiedad. None si remata la propiedad.\"\"\"
    t = re.sub(r"\\s+", " ", texto or "")
    fin = re.search(r"m[ií]nim[oa]", t, re.I)
    t = t[:fin.start()] if fin else t
    for m in _DERECHOS.finditer(t):
        verbos = [v for v in _VERBO_REMATE.finditer(t, 0, m.start())]
        if not verbos or re.search(rf"\\b{_BIEN}\\b", t[verbos[-1].end():m.start()], re.I) or re.search(r"proporci[oó]n|bienes\\s+comunes", t[m.start():m.end() + 45], re.I):
            continue
        p = re.search(r"(?<![\\d,.])\\d{1,2}(?:,\\d+)?\\s*%", t[m.start():m.end() + 160])
        return "Remate de derechos" + (f" ({p.group(0).replace(' ', '')})" if p else "")
    return None


# --- Reparto en las tablas del Excel ---''')
c('''        # Ciclo 2, tanda 6, T1. Los terrenos sin calle desaparecen del todo''', '''        # Tanda 10, DR1. Remates de derechos a Descartadas (Diego, 21 de Diciembre de 2026). No se anotan en la memoria. Un aviso
        # pegado a otro o con varios remates sigue el camino de siempre, para no perder lo que venga con él.
        _dr = [remate_de_derechos(av["texto"]) if (av.get("n_remates") or 1) == 1 else None for av in c["avisos"]]
        if _dr and all(_dr) and not any("roles distintos en un mismo trozo" in a for a in c["alertas"]):
            descartados.append({"rol": c["rol"], "año": c["año"], "tribunal": c["tribunal"], "motivo": _dr[0], "monto": None})
            continue
        # Ciclo 2, tanda 6, T1. Los terrenos sin calle desaparecen del todo''')

# --- CR1. Avisos pegados ----------------------------------------------------------------------------------------------
_grupo[:] = ["CR1", "motor/cortador.py"]
c('''    r"|(?:(?<=\\. )|(?<=\\.’ )''', '''    r"|(?:(?<=\\. )|(?<=\\.- )|(?<=\\.’ )''')
c('''    r"|EXTRACTO\\s+(?:PARTICI|NOTIFICACI)"
''', '''    r"|EXTRACTO\\s+(?:PARTICI|NOTIFICACI|PARA\\s+PUBLICACI)"                # PARA PUBLICACIÓN (partidor pegado a 12450-2024, 20 de Diciembre)
''')
c('''    r"|(?:PRIMER|SEGUNDO|TERCER)\\s+LLAMADO\\b"  ''', '''    r"|(?:EN\\s+)?(?:PRIMER|SEGUNDO|TERCER|CUARTO|QUINTO|SEXTO)\\s+LLAMADO\\b"  ''')

# La edición del 6 de Octubre pasa de 110 a 111 avisos, porque el extracto de posesión efectiva pegado al 12153-2025 queda aparte
_grupo[:] = ["CR1", "pruebas/test_cortador.py"]
c('''# 106. Juzgado de Cobranza | "JUEZ ÁRBITRO ARTURO GÓMEZ Tomás". La edición pasa de 107 a 110 avisos.
''', '''# 106. Juzgado de Cobranza | "JUEZ ÁRBITRO ARTURO GÓMEZ Tomás". La edición pasa de 107 a 110 avisos.
# Tanda 10 del ciclo 3 (21 de Diciembre). "EXTRACTO PARA PUBLICACIÓN posesión efectiva" ya no va pegado al 12153-2025. Son 111.
''')
c('''por[103].rol == "9481" and "Árbitro" not in por[103].texto''', '''por[104].rol == "9481" and "Árbitro" not in por[104].texto''')
c('''"Gracia Domic aparte": por[104]''', '''"Gracia Domic aparte": por[105]''')
c('''por[108].texto.startswith("EXTRACTO. JUZGADO COBRANZA") and "GÓMEZ" not in por[108].texto''', '''por[109].texto.startswith("EXTRACTO. JUZGADO COBRANZA") and "GÓMEZ" not in por[109].texto''')
c('''"Gómez aparte": por[109]''', '''"Gómez aparte": por[110]''')
c('''Avisos {len(avisos)} (esperados 110)''', '''Avisos {len(avisos)} (esperados 111)''')
c('''if len(avisos) != 110 or''', '''if len(avisos) != 111 or''')

textos = {}
for g, f, v, n in C:
    if g not in pedidos: continue
    t = textos.get(f) or (raiz / f).read_bytes().decode("utf-8")
    if "\r\n" in t: v, n = v.replace("\n", "\r\n"), n.replace("\n", "\r\n")
    if t.count(v) != 1: sys.exit(f"{g} en {f}. El texto original aparece {t.count(v)} veces, no se escribió nada.\n{v[:300]}")
    textos[f] = t.replace(v, n)
for f, t in textos.items():
    compile(t, f, "exec"); (raiz / f).write_bytes(t.encode("utf-8"))
shutil.copytree(Path(__file__).resolve().parent / "pruebas", raiz / "pruebas", dirs_exist_ok=True)
print("Aplicados", ", ".join(pedidos), "en", ", ".join(textos))
