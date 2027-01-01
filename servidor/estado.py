"""Memoria del robot en Supabase Storage, bucket privado "mercurio" (19 de Octubre de 2026).

La dirección y la clave vienen de las variables de entorno SUPABASE_URL y SUPABASE_KEY
(secretos de GitHub). Nunca se imprimen.
"""
from __future__ import annotations
import http.client, json, os, time, urllib.error, urllib.parse, urllib.request
from pathlib import Path

BUCKET = "mercurio"
PAUSAS = (3, 10)      # segundos antes del segundo y del tercer intento (22 de Diciembre de 2026)


def _abrir(req: urllib.request.Request, segundos: int) -> tuple[int, bytes]:
    """Hace el pedido y devuelve (respuesta, contenido). Si Supabase falla por un momento (sin conexión, 429 o 5xx),
    lo repite hasta 2 veces. Un 400 o un 404 no se repite, porque quiere decir que el archivo no está."""
    for pausa in (*PAUSAS, None):
        try:
            with urllib.request.urlopen(req, timeout=segundos) as r:
                return r.status, r.read()
        except urllib.error.HTTPError as e:
            if pausa is None or (e.code < 500 and e.code != 429):
                raise
        except (OSError, http.client.HTTPException):
            if pausa is None:
                raise
        time.sleep(pausa)


def _url(remoto: str) -> str:
    base = os.environ["SUPABASE_URL"].strip().rstrip("/")
    return f"{base}/storage/v1/object/{BUCKET}/{urllib.parse.quote(remoto)}"


def _cabeceras() -> dict:
    k = os.environ["SUPABASE_KEY"].strip()
    return {"apikey": k, "Authorization": f"Bearer {k}"}


def existe(remoto: str) -> bool:
    req = urllib.request.Request(_url(remoto), headers=_cabeceras(), method="GET")
    try:
        return _abrir(req, 60)[0] == 200
    except urllib.error.HTTPError as e:
        if e.code in (400, 404):
            return False
        raise


def bajar(remoto: str, local: Path) -> None:
    req = urllib.request.Request(_url(remoto), headers=_cabeceras(), method="GET")
    try:
        Path(local).write_bytes(_abrir(req, 120)[1])
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"Supabase no entregó {remoto} (respuesta {e.code}). {e.read()[:300]!r}") from None


def subir(local: Path, remoto: str, tipo: str = "application/octet-stream") -> None:
    datos = Path(local).read_bytes()
    cab = _cabeceras() | {"Content-Type": tipo, "x-upsert": "true"}
    req = urllib.request.Request(_url(remoto), data=datos, headers=cab, method="POST")
    try:
        respuesta = _abrir(req, 120)[0]
        if respuesta != 200:
            raise RuntimeError(f"Supabase no guardó {remoto} (respuesta {respuesta})")
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"Supabase no guardó {remoto} (respuesta {e.code}). {e.read()[:300]!r}") from None


def enlace(remoto: str, segundos: int, nombre: str) -> str:
    """Enlace firmado para descargar un archivo del bucket privado sin clave, por el tiempo pedido (1 de Enero de 2027, columna
    Carta del Excel). Solo abre ese archivo."""
    base = os.environ["SUPABASE_URL"].strip().rstrip("/")
    req = urllib.request.Request(f"{base}/storage/v1/object/sign/{BUCKET}/{urllib.parse.quote(remoto)}",
                                 data=json.dumps({"expiresIn": segundos}).encode(), method="POST",
                                 headers=_cabeceras() | {"Content-Type": "application/json"})
    try:
        firmado = json.loads(_abrir(req, 60)[1])["signedURL"]
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"Supabase no dio el enlace de {remoto} (respuesta {e.code})") from None
    firmado = urllib.parse.quote(firmado, safe="/?=&%.-_~+")          # Supabase devuelve la ruta con sus espacios
    return f"{base}/storage/v1{firmado}&download={urllib.parse.quote(nombre)}"


def subir_texto(texto: str, remoto: str) -> None:
    tmp = Path("_texto_tmp.txt")
    tmp.write_text(texto, encoding="utf-8")
    subir(tmp, remoto, "text/plain; charset=utf-8")
    tmp.unlink()
