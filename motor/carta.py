# -*- coding: utf-8 -*-
"""Carta ANTES del remate para el demandado (1 de Enero de 2027, pedida por Diego).

Por cada causa de la tabla principal saca del aviso la fecha del remate y el nombre del demandado, y llena la plantilla Word
"Trato Abogado - Demandado/Plantillas base/Carta - Plantilla ANTES del remate.docx". La carta se guarda en Supabase, en
cartas/FECHA/, y el Excel lleva el enlace para descargarla en la columna Carta. Solo código, sin IA y sin costo.

Reglas de Diego.
- Nunca inventa. Lo que no está en el aviso queda con una línea para escribirlo a mano, y la celda lo dice.
- Las empresas no llevan carta.
- Un aviso se publica antes de su remate, así que una fecha anterior al diario nunca es la del remate.
- Los nombres de pila van primero, aunque el diario imprima primero los apellidos.

Nunca detiene el informe. Sin Supabase (pruebas en el PC) no hace nada y el Excel sale sin la columna."""
import datetime as dt
import os
import re
import tempfile
import unicodedata
import zipfile
from pathlib import Path
from xml.sax.saxutils import escape

RAIZ = Path(__file__).resolve().parent.parent
PLANTILLA = RAIZ / "Trato Abogado - Demandado" / "Plantillas base" / "Carta - Plantilla ANTES del remate.docx"
DIAS_ENLACE = 180          # el enlace del Excel sirve medio año. El remate es siempre antes

MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"]
LINEA = "____________________"


def en_palabras(d: dt.date) -> str:
    return f"{d.day} de {MESES[d.month - 1]} del {d.year}"


# --- Fecha del remate -------------------------------------------------------------------------------------------------
# Acepta "subastar á17 diciembre 2026", "subastará28 diciembre", "del año de 2026" y "del año en curso".
_FECHA = re.compile(r"(?<!\d)(\d{1,2})\s*(?:de\s+)?(" + "|".join(MESES) + r"|setiembre)\s*,?\s+(?:de\s+|del\s+)?(?:presente\s+a[ñn]o|a[ñn]o\s+en\s+curso|(?:a[ñn]o\s+)?(?:de\s+)?(\d{4}))\b", re.I)
_FECHA_NUM = re.compile(r"(?<!\d)(\d{1,2})[/-](\d{1,2})[/-]\s?(\d{4})\b")
_HORA = re.compile(r"^[\s,.]*(?:a\s+las\s+|a\s+contar\s+de\s+las\s+)?\d{1,2}\s?[:.]\s?\d{2}", re.I)
_VERBO = re.compile(r"(?i)remat|subast")
# Plazos que no son el remate (entrega del vale vista o de la garantía)
_PLAZO = re.compile(r"(?i)vale\s+vista|garant[ií]a|entregad[oa]|acompa[ñn]ar|a\s+m[aá]s\s+tardar|hasta\s+el|anterior")


def fecha_remate(texto: str, edicion: str):
    """Fecha del remate o None. Un aviso se publica antes de su remate, así que una fecha anterior al diario no se mira."""
    ed = dt.date.fromisoformat(edicion)
    cand = []
    for m in list(_FECHA.finditer(texto)) + list(_FECHA_NUM.finditer(texto)):
        try:
            if m.re is _FECHA:
                mes = 9 if m.group(2).lower() == "setiembre" else MESES.index(m.group(2).lower()) + 1
                d = dt.date(int(m.group(3) or ed.year), mes, int(m.group(1)))
            else:
                d = dt.date(int(m.group(3)), int(m.group(2)), int(m.group(1)))
        except ValueError:
            continue
        if not ed <= d <= ed + dt.timedelta(days=365):
            continue
        antes = texto[max(0, m.start() - 110):m.start()]
        puntos = 2 * bool(_HORA.match(texto[m.end():m.end() + 30])) + bool(_VERBO.search(antes)) - 3 * bool(_PLAZO.search(antes))
        cand.append((-puntos, m.start(), d))
    if not cand:
        return None
    mejor = min(cand)
    if mejor[0] >= 0:                                     # ni hora ni verbo de remate cerca. No se adivina
        return None
    if len({c[2] for c in cand if c[0] == mejor[0]}) > 1:  # dos fechas igual de buenas. No se adivina
        return None
    return mejor[2]


# --- Nombre del demandado ---------------------------------------------------------------------------------------------
_EMPRESA = re.compile(r"(?i)\b(?:spa|ltda|limitada|s\.\s?a\.?|sociedad|inversiones|inmobiliaria|e\.?\s?i\.?\s?r\.?\s?l|comercial|comercializadora|constructora|contructora|servicios|compa[ñn][ií]a|cia|maestranza|importadora|empresa|transportes|asesor[ií]as|banco|fundaci[oó]n|corporaci[oó]n|cooperativa|agr[ií]cola|hermanos|consultores|club|ingenier[ií]a|oftalmolog[ií]a|cl[ií]nica|s\.?p\.?a)(?!\w)")
_P = r"[A-ZÁÉÍÓÚÑ][A-Za-zÁÉÍÓÚÜÑáéíóúüñ]+"
_NOMBRE = rf"({_P}(?:\s+(?:(?:de|del|la|las|los|de\s+la|de\s+los|de\s+las)\s+)?{_P}){{2,6}})"
_PARTE = r"(?:(?:la|el|los)\s+)?(?:parte\s+)?(?:(?:demandad|ejecutad)[oa]s?(?:\(a\))?)"
_TRATO = r"(?:,?\s*(?:do[ñn]a|don\s?\(a\)|don|sr\.?a?|se[ñn]ora?)(?!\w)\.?)?"
_ANCLA_PARTE = re.compile(rf"(?i:\b{_PARTE}\s*[,:]?{_TRATO})\s*{_NOMBRE}")
_ANCLA_DUENO = re.compile(rf"(?i:\b(?:a\s+nombre|propiedad|dominio|derechos|corresponden?)\s+(?:de|a|del)\b(?:\s+{_PARTE})?{_TRATO})\s*{_NOMBRE}")
_NO_ES_NOMBRE = {"banco", "fojas", "registro", "propiedad", "conservador", "rol", "rut", "run", "numero", "chile", "santiago", "region",
                 "juzgado", "departamento", "edificio", "inmueble", "calle", "avenida", "comuna", "don", "dona", "bienes", "raices", "tribunal"}


def _plano(s: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFD", s.lower()) if unicodedata.category(c) != "Mn")


def _bonito(s: str) -> str:
    """'JUAN DE LA CRUZ PEREZ' da 'Juan de la Cruz Perez'. No agrega tildes que el diario no trae."""
    s = " ".join(s.split())
    return " ".join(p.lower() if p.lower() in ("de", "del", "la", "las", "los", "y") and i else p.capitalize() if p.isupper() else p
                    for i, p in enumerate(s.split()))


# Nombres de pila comunes en Chile. Sirven solo para saber si el diario imprimió primero los apellidos.
_PILA = set("""aaron abel abraham adan adela adolfo adrian adriana agustin agustina aida alan alba alberto alejandra alejandro alex alexander
alexandra alexis alfonso alfredo alicia aliro alison alonso alvaro amalia amanda amelia ana anabel andrea andres angel angela angelica angelina
angelo anibal anita anselmo antonia antonio ariel armando arnaldo arturo astrid augusto aurora axel barbara bastian beatriz belen benito benjamin
bernarda bernardita bernardo betty blanca boris brenda brian bruno camila camilo carla carlos carmen carolina catalina cecilia cesar christian
christopher clara claudia claudio constanza cristian cristina cristobal cristopher cynthia damaris damian daniel daniela danilo danitza dario david
debora delia denise denisse diana diego dina domingo doris edgardo edith edmundo eduardo edward edwin elba elena eliana elias elisa elizabeth elsa
emilia emilio emma enrique enzo erica erick erika ernesto esteban estefania ester esteban eugenia eugenio eva evelyn fabian fabiola federico felipe
felix fernanda fernando filomena flor francesca francisca francisco franco freddy gabriel gabriela gaston genoveva georgina gerardo german gilda
giovanna giovanni gisela gladys gloria gonzalo graciela gregorio guido guillermina guillermo gustavo hector henry heriberto hernan hilda horacio
hugo humberto ignacia ignacio ines ingrid irene iris irma isabel isidora ismael ivan ivonne jacqueline jaime javier javiera jeannette jennifer
jessica jimena joaquin joel johanna john jonathan jorge jose josefa josefina juan juana julia julian julio karen karina karla katherine kevin
laura leandro leonardo leonel leonor leontina leopoldo leticia lidia lilian liliana lorena lorenzo lucas lucia luciano luis luisa luz macarena
magdalena manuel marcela marcelo marcia marco marcos margarita maria mariana mariano maribel mariela marina mario marisel marisol marta martina
mateo matias mauricio max maximiliano mercedes miguel milton miriam mirta moises monica nancy natalia nelson nestor nicolas nicole ninoska noemi
nolberto nora norma octavio olga omar orlando oscar osvaldo pablo pamela paola patricia patricio paul paula paulina pedro pia pilar priscila
rafael ramiro ramon raquel raul rebeca rene ricardo rita robert roberto robinson rocio rodolfo rodrigo rolando romina rosa rosalia rosario roxana
ruben ruth salvador samuel sandra sara sebastian segundo sergio silvana silvia simon sofia sonia soledad susana tamara tatiana teresa tomas ulises
valentina valeria vanessa vanesa veronica vicente victor victoria viviana vladimir walter wilson ximena yasna yenny yessica yolanda""".split())
_APELLIDO_TAMBIEN = {"alonso", "martin", "vicente", "simon", "segundo", "abraham", "salvador", "rosario", "flor", "franco", "bruno", "benito"}


def ordenar(nombre: str) -> tuple:
    """Pone los nombres de pila primero. 'Ficticio Ejemplo Alberto Segundo' da 'Alberto Segundo Ficticio Ejemplo'.
    Solo lo cambia cuando está claro. Devuelve (nombre, True si cambió)."""
    partes, pend = [], []                                 # "de la Hoz" y "San Martín" cuentan como una sola palabra
    for p in nombre.split():
        pend.append(p)
        if _plano(p) not in ("de", "del", "la", "las", "los", "san", "santa", "von", "van"):
            partes.append(" ".join(pend)); pend = []
    if pend or len(partes) < 3:
        return nombre, False
    pila = [_plano(p) in _PILA for p in partes]
    clara = [a and _plano(p) not in _APELLIDO_TAMBIEN for a, p in zip(pila, partes)]
    # Con cuatro palabras basta que una de las dos últimas sea claramente un nombre de pila ("Juan Andres")
    if not pila[0] and not pila[1] and (clara[2] if len(partes) == 3 else len(partes) == 4 and any(clara[2:])):
        return " ".join(partes[2:] + partes[:2]), True
    return nombre, False


def nombre_demandado(demandado: str, texto: str) -> tuple:
    """(nombre, origen). Origen es 'empresa', 'aviso', 'caratula', 'apellido' o 'sin nombre'."""
    d = re.split(r"(?i)\s+(?:causa\s+)?rol\b|,?\s+(?:rut|run|r\.u\.[tn])\b|\s+y\s+otr[oa]s?\b", (demandado or "").strip())[0]
    if "/" in d:
        d = d.rsplit("/", 1)[1]
    d = re.sub(r"(?i)^subsidio\s+habitacional\s*(?:\w{1,3}\s+)?(?:con\s+)?", "", d).strip(" .,'’‘\"")
    if d and _EMPRESA.search(d):
        return None, "empresa"
    if re.search(r"\d", d):
        d = ""
    apellido = [p for p in _plano(d.split(",")[0]).split() if p not in ("de", "del", "la", "las", "los", "san", "santa")]
    hallados = {}
    for ancla in (_ANCLA_PARTE, _ANCLA_DUENO):
        for m in ancla.finditer(texto):
            n = re.sub(r"(?i)(?:\s+(?:rut|run|rol|fojas))+$", "", _bonito(m.group(1))); pl = _plano(n).split()
            if set(pl) & _NO_ES_NOMBRE:
                continue
            # Debe traer el apellido de la carátula. Sin carátula solo vale si el aviso dice que es el demandado.
            if (apellido and apellido[0] in pl[1:]) or (not d and ancla is _ANCLA_PARTE):
                hallados.setdefault(" ".join(pl), n)
    if len(hallados) == 1:
        return next(iter(hallados.values())), "aviso"
    if "," in d:                                          # "Ejemplo Muestra, Felipe Eduardo"
        ap, no = [x.strip() for x in d.split(",", 1)]
        if ap and no and "," not in no:
            return _bonito(f"{no} {ap}"), "caratula"
    if d:
        return ordenar(_bonito(d.replace(",", " ")))[0], "caratula" if len(d.split()) >= 3 else "apellido"
    return None, "sin nombre"


# --- Word -------------------------------------------------------------------------------------------------------------
def llenar(plantilla, salida, *, nombre, direccion, comuna, remate, hoy):
    datos = {"fecha_carta": en_palabras(hoy), "nombre_completo": nombre or "", "direccion": direccion or LINEA,
             "comuna": comuna or LINEA, "remate_fijado": en_palabras(remate) if remate else LINEA}
    with zipfile.ZipFile(plantilla) as zi, zipfile.ZipFile(salida, "w", zipfile.ZIP_DEFLATED) as zo:
        for it in zi.infolist():
            b = zi.read(it.filename)
            if it.filename == "word/document.xml":
                x = b.decode("utf-8")
                if not nombre:                            # sin nombre se quita su línea y queda "A quien habite esta propiedad"
                    x, n = re.subn(r"<w:p [^>]*>(?:(?!</w:p>).)*\{\{nombre_completo\}\}(?:(?!</w:p>).)*</w:p>", "", x, flags=re.S)
                    assert n == 1 and "O a quien habite esta propiedad" in x
                    x = x.replace("O a quien habite esta propiedad", "A quien habite esta propiedad")
                for k, v in datos.items():
                    x = x.replace("{{" + k + "}}", escape(v))
                assert "{{" not in x, "quedó un dato sin llenar"
                b = x.encode("utf-8")
            zo.writestr(it, b)


# --- Columna Carta del Excel ------------------------------------------------------------------------------------------
SIN_CARTA_EMPRESA = "Empresa, sin carta"
SIN_CARTA_PEGADO = "Aviso pegado a otro, sin carta"
SIN_CARTA_ERROR = "No se pudo crear la carta"


def datos_de(causa: dict) -> dict:
    """Lo que va en la carta de una causa de la tabla principal. {"motivo": ...} si no lleva carta."""
    textos = causa.get("_textos")
    if not textos:                                        # aviso pegado a otro. No se sabe de cuál es cada dato
        return {"motivo": SIN_CARTA_PEGADO}
    edicion = max(causa.get("ediciones") or [dt.date.today().isoformat()])
    nombres = [nombre_demandado(causa.get("demandado"), t) for t in textos]
    if any(o == "empresa" for _, o in nombres):
        return {"motivo": SIN_CARTA_EMPRESA}
    nombre = next((n for n, o in nombres if o == "aviso"), nombres[0][0])
    fechas = {f for f in (fecha_remate(t, edicion) for t in textos) if f}
    props = causa.get("_tasar") or []
    p = props[0] if props else {}
    direccion = re.sub(r"(?i)^calle\s+(?=[a-záéíóúñ])(?!(?:uno|dos|tres|cuatro|cinco|seis|siete|ocho|nueve|diez)\b)", "", (p.get("dir_base") or "").strip())
    return {"nombre": nombre, "direccion": direccion, "comuna": (p.get("comuna") or "").strip(),
            "remate": fechas.pop() if len(fechas) == 1 else None, "hoy": dt.date.fromisoformat(edicion),
            "varias": len(props) > 1}


def falta(d: dict) -> list:
    return [t for t, v in (("el nombre", d["nombre"]), ("la dirección", d["direccion"]), ("la comuna", d["comuna"]),
                           ("la fecha del remate", d["remate"])) if not v]


def texto_celda(d: dict) -> str:
    f = falta(d)
    notas = ["falta " + (", ".join(f[:-1]) + " y " + f[-1] if len(f) > 1 else f[0])] if f else []
    if d.get("varias"):
        notas.append("hay más de una propiedad")
    return "Descargar carta" + (f" ({', '.join(notas)})" if notas else "")


def nombre_archivo(causa: dict) -> str:
    """'Carta C-9747-2025 28 Juzgado Civil de Santiago.docx'. Sin tildes ni signos, que Supabase no acepta en los nombres."""
    trib = re.sub(r"[^A-Za-z0-9 ]+", "", "".join(c for c in unicodedata.normalize("NFD", str(causa.get("tribunal") or ""))
                                                 if unicodedata.category(c) != "Mn" and c not in "°ºª"))
    return " ".join(f"Carta C-{causa.get('rol')}-{causa.get('año')} {trib}".split())[:110] + ".docx"


def preparar(causas: list, guardar=None) -> dict:
    """Crea la carta de cada causa y deja en ella carta_texto y carta_link para el Excel. guardar(archivo, nombre, edicion)
    devuelve el enlace. Una carta que falla no detiene a las demás, y con dos fallas seguidas de Supabase no se insiste."""
    cuenta = {"cartas": 0, "sin_carta": 0, "fallas": 0}
    if guardar is None:
        if not (os.environ.get("SUPABASE_URL") and os.environ.get("SUPABASE_KEY")):
            return cuenta
        guardar = _guardar_en_supabase
    seguidas = 0
    with tempfile.TemporaryDirectory() as tmp:
        for c in causas:
            c["carta_link"] = ""
            try:
                d = datos_de(c)
                if d.get("motivo"):
                    c["carta_texto"] = d["motivo"]
                    cuenta["sin_carta"] += 1
                    continue
                if seguidas >= 2:
                    raise RuntimeError("Supabase no responde")
                archivo = Path(tmp) / "carta.docx"
                llenar(PLANTILLA, archivo, **{k: d[k] for k in ("nombre", "direccion", "comuna", "remate", "hoy")})
                seguidas += 1
                c["carta_link"] = guardar(archivo, nombre_archivo(c), d["hoy"].isoformat())
                seguidas = 0
                c["carta_texto"] = texto_celda(d)
                cuenta["cartas"] += 1
            except Exception as e:
                c["carta_link"], c["carta_texto"] = "", SIN_CARTA_ERROR
                cuenta["fallas"] += 1
                print(f"  Carta de C-{c.get('rol')}-{c.get('año')} no creada ({type(e).__name__}. {str(e)[:120]})")
    return cuenta


def _guardar_en_supabase(archivo: Path, nombre: str, edicion: str) -> str:
    from servidor import estado as E
    prefijo = "" if (os.environ.get("MODO", "real").strip() or "real") == "real" else "pruebas/ensayo/"
    remoto = f"{prefijo}cartas/{edicion}/{nombre}"
    E.subir(archivo, remoto, "application/vnd.openxmlformats-officedocument.wordprocessingml.document")
    return E.enlace(remoto, DIAS_ENLACE * 86400, nombre)
