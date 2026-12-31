"""Remates de partición (juez o jueza partidor, partidora o árbitro). Decisión de Diego del 17 de Octubre de 2026.
En el Mercurio se eliminan del todo y no aparecen en ninguna tabla. Solo se cuentan por dentro para el cuadre de roles.
Copia sin cambios de lógica de D:\\Agendar_Remates\\db\\carga.py (normalizar, PARTICION y es_partidor).
"""
import re, unicodedata


def normalizar(t: str | None) -> str:
    t = unicodedata.normalize("NFKD", t or "")
    t = "".join(c for c in t if not unicodedata.combining(c)).lower()
    t = re.sub(r"[°º.,;:()]", " ", t)
    return re.sub(r"\s+", " ", t).strip()


# Se busca al comienzo del aviso, sin importar mayúsculas (el diario escribe "Juez partidor", "JUEZ PARTIdor", "ANTE ARBITRO").
PARTICION = re.compile(r"\bJUEZA?\s+(?:[ÁA]RBITRO|PARTIDORA?)\b|\bANTE\s+(?:EL\s+|LA\s+)?[ÁA]RBITRO\b|\bPARTICI[OÓ]N\b|\bPARTICIONAL\b|\bTRIBUNAL\s+ARBITRAL\b", re.I)


# Tanda 14. "PARTIDOR EDUARDO ESPINOSA G. rematará", sin la palabra juez, al comienzo del aviso (13 de Noviembre de 2026).
_PARTIDOR_SOLO = re.compile(r"\W*(?:(?:EXTRACTO|REMATE)\W+)?PARTIDORA?\s+[A-ZÁÉÍÓÚÑ]")


# Tanda 16. Nada ante un árbitro sale en el Excel (decisión de Diego del 31 de Diciembre de 2026). Tres avisos lo nombraban lejos del
# comienzo ("dictada por Sra. Arbitro", "Juicio arbitral") o decían "TRIBUNAL ARBITRAL". Si el aviso nombra un juzgado que no sea el que
# designó al árbitro, no se elimina por esto, porque puede ser una causa civil con un aviso arbitral pegado detrás.
_ARBITRO = re.compile(r"\b[áa]rbitr(?:[oa]s?|al(?:es)?|aje)\b", re.I)
_JUZGADO = re.compile(r"\bjuz\w*|\bjdo\b|\bcivil(?:es)?\b|\bletras\b|pjud", re.I)
_NO_ES_JUZGADO = re.compile(r"(?:designad[oa]|nombrad[oa])\s+(?:como\s+\w+\s+)?por\s+(?:el\s+)?(?:\S+\s+){0,4}?juzgado(?:\s+(?:de\s+)?(?:civil|letras))?"
                            r"|(?:c[oó]digo(?:\s+de\s+procedimiento)?|procedimiento|registro|estado)\s+civil", re.I)


def es_arbitral(texto: str) -> bool:
    return bool(_ARBITRO.search(texto)) and not _JUZGADO.search(_NO_ES_JUZGADO.sub(" ", texto))


def es_partidor(tribunal: str | None, texto: str) -> bool:
    t = normalizar(tribunal)
    return t.startswith(("juez partidor", "jueza partidora", "juez arbitro", "jueza arbitro")) or bool(PARTICION.search(texto[:300])) \
        or bool(_PARTIDOR_SOLO.match(texto)) or es_arbitral(texto)
