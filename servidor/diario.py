"""Corrida diaria del robot del Mercurio en GitHub Actions (19 de Octubre de 2026).

Pasos.
1. Si la edición de hoy ya se envió (marca en Supabase), no hace nada. Si quedó procesada pero
   el correo no salió, reenvía el Excel guardado. Esto se mira antes que la marca de "hoy no hubo informe".
2. Baja de Supabase el historial (estado/causas_ojv.xlsx) y las respuestas de Haiku (estado/ia_respuestas.zip).
   Si un intento anterior de hoy alcanzó a guardar el historial y se cayó antes de mandar el correo, parte del
   respaldo de antes de hoy, para que las causas de hoy no salgan como ya informadas (22 de Diciembre de 2026).
3. Corre main.py --fecha HOY, el mismo programa del PC.
4. Según el código de salida de main.py guarda la memoria nueva y manda el correo.
   4 con Excel      le faltó leer algo. Si no es el último intento, el Excel queda guardado en incompletos/ y se vuelve a
                    intentar. Solo en el último intento se manda lo que haya, con el aviso de que puede estar incompleto
                    (decisión de Diego del 23 de Diciembre de 2026, antes se mandaba al primer intento).
   0 o 4 con Excel  respaldo del historial viejo, historial nuevo, respuestas y Excel a Supabase. Correo con el Excel.
   0 sin Excel      no hubo causas nuevas. Guarda las respuestas, y el historial si cambió (regla de los 4 días).
                    Correo que lo dice.
   otro caso        no se sube el historial. Si no es el último intento, sale para que el siguiente reintente.
                    Desde las 6:00, una sola vez, avisa que todavía no hay informe y que el último intento es a las 7:05.
                    En el último intento (desde las 7:00) avisa cuántos intentos se hicieron y que no se intenta más.
   2 o 5 a las 7    (el 2 desde el 23 de Diciembre de 2026) el diario todavía no muestra la edición, o (17 de Diciembre) se leyó el diario completo y no aparece la sección 1616. En vez de
                    rendirse, avisa al abogado y a Diego que se presume que no la han publicado y que se seguirá
                    intentando a las 8, a las 9 y por última vez a las 10. Deja la marca avisos/FECHA_sin_1616.txt.
                    Con esa marca los intentos de las 8 y las 9 no mandan correos si fallan, y el de las 10 es el último.
                    Sin esa marca, un intento de las 8 a las 10 solo trabaja si el día no terminó (sin enviado ni
                    sin_informe), por ejemplo si el intento de las 7:05 nunca corrió.
5. Tasación con inciti (24 de Noviembre de 2026). Baja estado/tasaciones.csv antes de main.py y la sube después de
   cualquier intento en que cambió (con respaldo), para no pagar dos veces una tasación. Si no se pudo bajar, ese
   intento no tasa. El correo con Excel lleva una línea con el conteo del día y del mes, sin costos.

Variables de entorno.
    MODO            real (por defecto) o ensayo. En ensayo el correo va solo a CORREO_DIEGO,
                    lo que se guarda va a pruebas/ensayo/ y no se mira la marca de enviado. Desde el 1 de
                    Diciembre de 2026 el ensayo parte del historial de antes de la corrida real de esa fecha.
    FECHA           AAAA-MM-DD. Por defecto hoy en hora de Chile (TZ=America/Santiago).
    INTENTO_FINAL   1 fuerza el último intento (corridas a mano). Si no viene, es último desde las 7:00 de Chile.
    SUPABASE_URL, SUPABASE_KEY, GMAIL_USER, GMAIL_APP_PASSWORD, CORREO_ABOGADO, CORREO_DIEGO.
    INCITI_API_KEY  key de inciti. Sin ella no se tasa. TASACION_TOPE tope de tasaciones pagadas por intento
                    (40 en real, 5 en ensayo si no viene).
"""
from __future__ import annotations
import csv, html, json, os, re, shutil, signal, subprocess, sys, time, traceback, zipfile
from datetime import date, datetime
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
os.chdir(RAIZ)

from servidor import estado as E  # noqa: E402
from servidor.correo import enviar  # noqa: E402

MODO = os.environ.get("MODO", "real").strip() or "real"
FECHA = (os.environ.get("FECHA") or "").strip() or date.today().isoformat()
AHORA = datetime.now()  # hora de Chile, porque el flujo fija TZ=America/Santiago
_forzado = os.environ.get("INTENTO_FINAL", "").strip()
FORZADO = _forzado == "1"
FINAL = FORZADO or (not _forzado and AHORA.hour >= 7)
HORA_AVISO = 6        # desde esta hora, un aviso de que todavía no hay informe
ULTIMO_INTENTO = "7:05"
HORA_ULTIMO_EXTRA = 10   # sin sección 1616 a las 7, se sigue a las 8, 9 y 10 (decisión de Diego, 17 de Diciembre de 2026)
EXTENDIDO = False        # True si hoy ya se avisó que no aparece la sección 1616. Lo fija main()
LIMITE_MAIN = 30 * 60    # main.py se corta a los 30 minutos. GitHub mata la corrida entera a los 40 y ahí no sale ningún aviso
DIAS_SIN_COMMIT = 45     # GitHub apaga los horarios de un repositorio público a los 60 días sin actividad
CORREO = ""              # "pendiente" con el Excel guardado y sin mandar, "enviado" cuando el correo salió. Lo fija main()
P = "" if MODO == "real" else "pruebas/ensayo/"
MARCA = f"{P}enviados/{FECHA}.txt"
MARCA_6AM = f"{P}avisos/{FECHA}_todavia_no.txt"
MARCA_FINAL = f"{P}avisos/{FECHA}_sin_informe.txt"
MARCA_SIN_1616 = f"{P}avisos/{FECHA}_sin_1616.txt"
INCOMPLETO = f"{P}incompletos/{FECHA}"           # Excel, historial y nombre del mejor intento incompleto de hoy
CONTADOR = f"{P}intentos/{FECHA}.txt"
DIAS = ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"]
INFORMES = RAIZ / "Informe final"
TASACIONES = RAIZ / "tasaciones.csv"            # memoria de tasaciones (motor/tasacion.py)
TAS_ANTES = RAIZ / "_tasaciones_antes.csv"
TAS_RESUMEN = RAIZ / "_tasaciones_hoy.json"
PRINCIPAL = RAIZ / "_principal_hoy.csv"         # tabla principal del día para Agendar_Remates (1 de Enero de 2027)
BUSQ = RAIZ / "busquedas_no_encontradas.csv"     # registro de búsquedas sin tasación (2 de Diciembre de 2026)
BUSQ_ANTES = RAIZ / "_busquedas_antes.csv"
CARPETA_IA = RAIZ / "ia_respuestas"
PIE = ("Este correo lo envía un programa automático cada mañana. No es necesario responderlo.\n"
       "Ante cualquier duda, hable con Diego.")


def log(msg: str) -> None:
    print(f"[diario] {msg}", flush=True)


def es_final() -> bool:
    """Último intento del día. A mano siempre. Si hoy se avisó que no aparece la sección 1616, el último es el de las 10.
    Si no, el de las 7 en adelante, como siempre."""
    if FORZADO:
        return True
    if EXTENDIDO:
        return AHORA.hour >= HORA_ULTIMO_EXTRA
    return FINAL


MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto",
         "septiembre", "octubre", "noviembre", "diciembre"]


def fecha_texto() -> str:
    """'2026-10-19' da 'lunes 19 de octubre del 2026'. Mismo formato que motor.filtros.fecha_palabras,
    copiado aquí para que los avisos de falla no dependan de importar el programa."""
    d = date.fromisoformat(FECHA)
    return f"{DIAS[d.weekday()]} {d.day} de {MESES[d.month - 1]} del {d.year}"


def para_todos() -> list[str]:
    diego = os.environ.get("CORREO_DIEGO", "").strip()
    if MODO != "real":
        return [diego]
    abogado = os.environ.get("CORREO_ABOGADO", "").strip()
    return list(dict.fromkeys(x for x in (abogado, diego) if x))


def correr_main(entorno: dict) -> tuple[int, str]:
    """Corre main.py y devuelve (código, salida). Si pasa de LIMITE_MAIN lo corta, con el navegador incluido, y lo trata como
    error (código 1), para que alcance a salir el aviso y a guardarse lo que se tasó (23 de Diciembre de 2026)."""
    p = subprocess.Popen([sys.executable, "main.py", "--fecha", FECHA], env=entorno, stdout=subprocess.PIPE,
                         stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace", start_new_session=True)
    try:
        salida, _ = p.communicate(timeout=LIMITE_MAIN)
        return p.returncode, salida or ""
    except subprocess.TimeoutExpired:
        if hasattr(os, "killpg"):
            os.killpg(p.pid, signal.SIGKILL)
        else:
            p.kill()
        salida, _ = p.communicate()
        return 1, (salida or "") + f"\nmain.py pasó de {LIMITE_MAIN // 60} minutos y se cortó. Algún servicio dejó de responder.\n"


def dias_sin_commit() -> tuple[int, date] | None:
    """Días desde el último commit de la copia que bajó GitHub, y su fecha. None si no se puede saber."""
    try:
        s = subprocess.check_output(["git", "log", "-1", "--format=%ct"], cwd=RAIZ, text=True, stderr=subprocess.DEVNULL).strip()
        d = datetime.fromtimestamp(int(s)).date()
        return (AHORA.date() - d).days, d
    except Exception:
        return None


def vigilar_commits() -> None:
    """Aviso solo a Diego desde los 45 días sin commits, cada 5 días y todos los días desde el 57 (pedido de Diego del 23 de
    Diciembre de 2026). Nunca detiene la corrida."""
    try:
        r = dias_sin_commit()
        if not r or r[0] < DIAS_SIN_COMMIT or ((r[0] - DIAS_SIN_COMMIT) % 5 and r[0] < 57):
            return
        dias, d = r
        quedan = 60 - dias
        enviar([os.environ["CORREO_DIEGO"]], f"AVISO Mercurio. {dias} días sin commits en GitHub",
               f"No se ha hecho ningún commit en RematesMercurio desde el {d.day} de {MESES[d.month - 1]} del {d.year}, hace {dias} días.\n"
               + (f"Si en {quedan} día(s) más no se hace uno, GitHub apaga el flujo y el robot deja de correr.\n" if quedan > 0 else
                  "GitHub puede apagar el flujo en cualquier momento, y el robot dejaría de correr.\n")
               + "Basta con publicar cualquier cambio de un documento con Claude Code.")
        log(f"Aviso a Diego. {dias} días sin commits")
    except Exception as e:
        log(f"No se pudo revisar la fecha del último commit ({type(e).__name__}). La corrida sigue")


def link_corrida() -> str:
    s, r, i = (os.environ.get(k, "") for k in ("GITHUB_SERVER_URL", "GITHUB_REPOSITORY", "GITHUB_RUN_ID"))
    return f"{s}/{r}/actions/runs/{i}" if i else "(sin enlace)"


def zip_ia(destino: Path) -> int:
    n = 0
    with zipfile.ZipFile(destino, "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted((CARPETA_IA / "direccion").glob("*.json")):
            z.write(f, f"direccion/{f.name}")
            n += 1
    return n


def contar_ia() -> int:
    return len(list((CARPETA_IA / "direccion").glob("*.json")))


def guardar_memoria(con_historial: bool) -> None:
    if con_historial:
        E.subir(RAIZ / "_causas_antes.xlsx", f"{P}respaldos/causas_ojv_antes_{FECHA}.xlsx")
        E.subir(RAIZ / "causas_ojv.xlsx", f"{P}estado/causas_ojv.xlsx")
        log("Historial nuevo guardado en Supabase, con respaldo del anterior")
    n = zip_ia(RAIZ / "_ia_respuestas.zip")
    E.subir(RAIZ / "_ia_respuestas.zip", f"{P}estado/ia_respuestas.zip", "application/zip")
    log(f"Respuestas de Haiku guardadas en Supabase ({n} archivos)")


def _respuestas_del_dia(z, carpeta: Path) -> int:
    """Agrega a la captura las respuestas guardadas de Haiku de los avisos de hoy (decisión de Diego del 10 de Noviembre
    de 2026). Así cada día se puede rehacer solo con su captura, sin bajar estado/ia_respuestas.zip. Rearma los avisos
    desde la captura, sin internet y sin llamar a Haiku. Nunca detiene la corrida."""
    try:
        from motor.edicion import procesar, paginas_desde_captura
        from motor import direccion as DR
        rollos, _ = paginas_desde_captura(carpeta)
        res = procesar(rollos, FECHA, cliente=None)
        n, vistos = 0, set()
        for av in [a for c in res["causas"] for a in c["avisos"]] + res["sin_rol"]:
            f = DR.CARPETA_RESPUESTAS / f"{DR.huella(av['texto'], av['n_remates'])}.json"
            if f.name not in vistos and f.exists():
                vistos.add(f.name)
                z.write(f, f"{FECHA}/ia_respuestas/direccion/{f.name}")
                n += 1
        return n
    except Exception as e:
        log(f"No se pudieron agregar las respuestas de Haiku a la captura ({type(e).__name__}). La corrida sigue")
        return 0


def guardar_captura(salida: str) -> None:
    """Sube a Supabase el texto de las páginas de remates que leyó el lector hoy (carpeta capturas/FECHA, con su
    navegacion.json) y la salida de main.py, en capturas/FECHA.zip. Sirve para revisar después cualquier aviso en el PC
    con las respuestas guardadas de Haiku (decisión de Diego del 1 de Noviembre, mejora continua). Nunca detiene la
    corrida. Si algo falla, solo deja la línea en el log."""
    try:
        carpeta = next((c / FECHA for c in (RAIZ / "capturas", RAIZ / "Capturas") if (c / FECHA).is_dir()), None)
        if carpeta is None:
            log("No hay captura del día para guardar (el lector no alcanzó a leer el diario)")
            return
        destino = RAIZ / "_captura.zip"
        n = 0
        with zipfile.ZipFile(destino, "w", zipfile.ZIP_DEFLATED) as z:
            for f in sorted(carpeta.iterdir()):
                if f.is_file():
                    z.write(f, f"{FECHA}/{f.name}")
                    n += 1
            z.writestr(f"{FECHA}/salida_main.txt", salida)
            n_ia = _respuestas_del_dia(z, carpeta)
        E.subir(destino, f"{P}capturas/{FECHA}.zip", "application/zip")
        log(f"Captura del día guardada en Supabase ({n} archivos, {n_ia} respuestas de Haiku, {destino.stat().st_size // 1024} KB)")
    except Exception as e:
        log(f"No se pudo guardar la captura del día ({type(e).__name__}). La corrida sigue")


def correo_excel(excel: Path, salida: str, incompleto: bool) -> None:
    m = re.search(r"Causas nuevas (\d+)\. Avisos sin rol (\d+)", salida)
    n, sin_rol = (int(m.group(1)), int(m.group(2))) if m else (None, 0)
    ft = fecha_texto()
    lineas = ["Buenos días.", "", f"Se adjunta el reporte de remates de propiedades de El Mercurio del {ft}."]
    if n is not None:
        lineas.append(f"Trae {n} causa(s) nueva(s)" + (f" y {sin_rol} aviso(s) sin rol para revisar." if sin_rol else "."))
    if incompleto:
        lineas += ["", "ATENCIÓN. Este informe puede estar incompleto. Al programa le faltó leer algo.",
                   "En el Excel, la hoja Resumen explica qué faltó. Diego ya fue avisado.",
                   "Si lo necesita, puede revisar los remates en El Mercurio, Clasificados, sección 1616."]
    conteo = linea_tasaciones()
    if conteo:
        lineas += ["", conteo]
    lineas += ["", PIE]
    # Desde el 3 de Diciembre de 2026 (Diego). El correo con Excel dice que no trae el PJUD, para distinguirlo del
    # correo final "INCITI + PJUD" que manda la tarea de la Deuda desde el PC del abogado.
    asunto = f"El Mercurio, {ft} SIN PJUD (posee inciti)" + (". Puede estar incompleto" if incompleto else "")
    if MODO != "real":
        asunto = "ENSAYO. " + asunto
    enviar(para_todos(), asunto, "\n".join(lineas), [excel])
    log(f"Correo con el Excel enviado a {len(para_todos())} destinatario(s)")


def bajar_historial() -> None:
    """Baja el historial. En modo ensayo usa el respaldo que guardó la corrida real de esa fecha antes de anotar sus causas
    (respaldos/causas_ojv_antes_FECHA.xlsx). Así el ensayo ve las mismas causas nuevas que vio la corrida real y no las
    toma como ya informadas (1 de Diciembre de 2026, el ensayo del 24 de Noviembre no tasó nada por eso). Si ese día no
    hay respaldo, usa el historial de siempre.

    Modo real (22 de Diciembre de 2026). Si ya existe el respaldo de HOY y se llegó hasta aquí, un intento anterior guardó
    el historial con las causas de hoy y se cayó antes de mandar el correo. Se parte del respaldo. Con el historial nuevo
    todas saldrían como ya informadas y al abogado le llegaría "Sin causas nuevas". Solo vale para la edición de hoy. En una
    fecha pasada se perderían las filas de los días siguientes."""
    if MODO != "real":
        respaldo = f"respaldos/causas_ojv_antes_{FECHA}.xlsx"
        if E.existe(respaldo):
            E.bajar(respaldo, RAIZ / "causas_ojv.xlsx")
            log(f"Ensayo con el historial de antes de la corrida real del día ({respaldo})")
            return
        log("Ensayo sin respaldo de la corrida real del día. Se usa el historial de siempre")
    elif FECHA == AHORA.date().isoformat() and E.existe(f"respaldos/causas_ojv_antes_{FECHA}.xlsx"):
        E.bajar(f"respaldos/causas_ojv_antes_{FECHA}.xlsx", RAIZ / "causas_ojv.xlsx")
        log("Un intento anterior de hoy guardó el historial y no alcanzó a mandar el correo. Se parte del historial de antes de hoy")
        return
    E.bajar("estado/causas_ojv.xlsx", RAIZ / "causas_ojv.xlsx")


def bajar_tasaciones() -> bool:
    """Baja la memoria de tasaciones. Si falla, ese intento no tasa (para no pagar dos veces). Nunca detiene la corrida."""
    try:
        for f in (TASACIONES, TAS_ANTES, TAS_RESUMEN):
            if f.exists():
                f.unlink()
        if E.existe("estado/tasaciones.csv"):
            E.bajar("estado/tasaciones.csv", TASACIONES)
            shutil.copy2(TASACIONES, TAS_ANTES)
            log("Memoria de tasaciones bajada de Supabase")
        else:
            log("Todavía no hay memoria de tasaciones en Supabase. Se empieza una nueva")
        sumar_tasaciones_de_ensayo()
        return True
    except Exception as e:
        log(f"No se pudo bajar la memoria de tasaciones ({type(e).__name__}). Este intento no tasa")
        return False


def sumar_tasaciones_de_ensayo() -> None:
    """Agrega a la memoria las tasaciones que pagó un ensayo y no están (23 de Diciembre de 2026). Los ensayos guardan aparte,
    en pruebas/ensayo/, y sin esto la misma propiedad se pagaba otra vez. Solo agrega filas."""
    otra, tmp = "pruebas/ensayo/estado/tasaciones.csv", RAIZ / "_tasaciones_ensayo.csv"
    if not E.existe(otra):
        return
    E.bajar(otra, tmp)
    from motor.tasacion import agregar_memoria, leer_memoria
    clave = lambda f: tuple(f.get(k) for k in ("fecha", "hora", "causa", "rol_avaluo"))  # noqa: E731
    hay = {clave(f) for f in leer_memoria(TASACIONES)}
    nuevas = [f for f in leer_memoria(tmp) if f.get("cobrada") == "si" and clave(f) not in hay]
    for f in nuevas:
        agregar_memoria(f, TASACIONES)
    if nuevas:
        log(f"Se sumaron {len(nuevas)} tasaciones pagadas en ensayos")


def bajar_busquedas() -> None:
    """Baja el registro de búsquedas sin tasación. Si no se puede, ese intento no lo sube (para no pisarlo)."""
    try:
        for f in (BUSQ, BUSQ_ANTES):
            if f.exists():
                f.unlink()
        if E.existe(f"{P}estado/busquedas_no_encontradas.csv"):
            E.bajar(f"{P}estado/busquedas_no_encontradas.csv", BUSQ)
            shutil.copy2(BUSQ, BUSQ_ANTES)
        else:
            BUSQ_ANTES.write_bytes(b"")
    except Exception as e:
        BUSQ_ANTES.unlink(missing_ok=True)
        log(f"No se pudo bajar el registro de búsquedas sin tasación ({type(e).__name__}). Hoy no se sube")


def subir_busquedas() -> None:
    """Sube el registro de búsquedas sin tasación si creció. Nunca detiene la corrida."""
    try:
        if not BUSQ.exists() or not BUSQ_ANTES.exists() or BUSQ.read_bytes() == BUSQ_ANTES.read_bytes():
            return
        E.subir(BUSQ, f"{P}estado/busquedas_no_encontradas.csv", "text/csv; charset=utf-8")
        log("Registro de búsquedas sin tasación guardado en Supabase")
    except Exception as e:
        log(f"No se pudo guardar el registro de búsquedas sin tasación ({type(e).__name__}). La corrida sigue")


def subir_tasaciones() -> None:
    """Sube la memoria de tasaciones si cambió, con respaldo de la anterior. Si no había memoria al empezar y ahora
    sí hay una en Supabase, no la pisa y deja la de hoy aparte en respaldos/. Nunca detiene la corrida."""
    try:
        if not TASACIONES.exists():
            return
        if TAS_ANTES.exists() and TASACIONES.read_bytes() == TAS_ANTES.read_bytes():
            return
        destino = f"{P}estado/tasaciones.csv"
        if TAS_ANTES.exists():
            E.subir(TAS_ANTES, f"{P}respaldos/tasaciones_antes_{FECHA}_{AHORA:%H%M}.csv", "text/csv; charset=utf-8")
        elif E.existe(destino):
            E.subir(TASACIONES, f"{P}respaldos/tasaciones_conflicto_{FECHA}_{AHORA:%H%M}.csv", "text/csv; charset=utf-8")
            log("La memoria de tasaciones apareció en Supabase durante la corrida. No se pisó. La de hoy quedó en respaldos/")
            return
        E.subir(TASACIONES, destino, "text/csv; charset=utf-8")
        log("Memoria de tasaciones guardada en Supabase")
    except Exception as e:
        log(f"No se pudo guardar la memoria de tasaciones ({type(e).__name__}). La corrida sigue")


def subir_principal() -> None:
    """Suma la tabla principal de hoy a estado/principal.csv, que lee Ventas de Agendar_Remates (1 de Enero de 2027, Diego).
    Nunca detiene la corrida."""
    try:
        if not PRINCIPAL.exists():
            return
        from motor.principal import sumar
        destino, antes, tmp = f"{P}estado/principal.csv", "", RAIZ / "_principal_suma.csv"
        try:
            if E.existe(destino):
                E.bajar(destino, tmp)
                antes = tmp.read_text(encoding="utf-8")
            nuevo = sumar(antes, PRINCIPAL.read_text(encoding="utf-8"))
            if nuevo != antes:
                tmp.write_text(nuevo, encoding="utf-8", newline="")
                E.subir(tmp, destino, "text/csv; charset=utf-8")
                log("Tabla principal guardada en Supabase para Agendar_Remates")
        finally:
            tmp.unlink(missing_ok=True)
    except Exception as e:
        log(f"No se pudo guardar la tabla principal para Agendar_Remates ({type(e).__name__}). La corrida sigue")


def linea_tasaciones() -> str | None:
    """La línea con el conteo de tasaciones de inciti del día para el correo con Excel (14 de Diciembre de 2026, Diego).
    Nunca detiene el correo. Solo si el resumen es de hoy (lo escribe motor/tasacion.py con la fecha del día en que corre)."""
    try:
        if not TAS_RESUMEN.exists():
            return None
        r = json.loads(TAS_RESUMEN.read_text(encoding="utf-8"))
        if r.get("fecha") != date.today().isoformat():
            return None
        from motor.tasacion import linea_conteo
        return linea_conteo(r)
    except Exception as e:
        log(f"No se pudo armar la línea de tasaciones ({type(e).__name__}). El correo sale sin ella")
        return None


def correo_tasaciones() -> None:
    """Correo solo a Diego con las tasaciones del día y su costo, en negrita (decisión de Diego del 24 de Noviembre).
    Desde el 14 de Diciembre de 2026 ya no se manda (Diego lo encontró innecesario). El conteo va en una línea del correo
    con Excel (linea_tasaciones). Se deja la función por si se quiere volver a usar."""
    try:
        if not TAS_RESUMEN.exists():
            return
        r = json.loads(TAS_RESUMEN.read_text(encoding="utf-8"))
        if not (r.get("pagadas_hoy") or r.get("fallas") or r.get("tope_alcanzado")):
            return
        from motor.tasacion import texto_correo
        lineas = texto_correo(r)
        ft = fecha_texto()
        pie = "Este correo va solo a Diego. El abogado no lo recibe."
        plano = f"Tasaciones de inciti del {ft}.\n\n" + "\n".join(lineas) + f"\n\n{pie}"
        cuerpo_html = (f"<p>Tasaciones de inciti del {html.escape(ft)}.</p><p><b>"
                       + "<br>".join(html.escape(x) for x in lineas) + f"</b></p><p>{html.escape(pie)}</p>")
        pref = "ENSAYO. " if MODO != "real" else ""
        enviar([os.environ["CORREO_DIEGO"]], f"{pref}Tasaciones de inciti, {ft}", plano, html=cuerpo_html)
        log("Correo de tasaciones enviado a Diego")
    except Exception as e:
        log(f"No se pudo mandar el correo de tasaciones ({type(e).__name__}). La corrida sigue")


def correo_sin_causas(con_fallos: bool) -> None:
    ft = fecha_texto()
    if con_fallos:
        texto = (f"El programa leyó El Mercurio del {ft} y no encontró remates nuevos, pero no pudo leer todo.\n"
                 "Puede que falte algo. Diego ya fue avisado.\n"
                 "Si lo necesita, puede revisar los remates en El Mercurio, Clasificados, sección 1616.")
    else:
        texto = (f"El programa leyó El Mercurio del {ft} sin problemas.\n"
                 "Hoy no hubo remates nuevos que cumplan los criterios. Por eso no se adjunta Excel.")
    asunto = f"Remates El Mercurio, {ft}. Sin causas nuevas"
    if MODO != "real":
        asunto = "ENSAYO. " + asunto
    enviar(para_todos(), asunto, f"Buenos días.\n\n{texto}\n\n{PIE}")
    log("Correo sin causas nuevas enviado")


def motivo_simple(codigo: int) -> str:
    ft = fecha_texto()
    return {
        2: (f"El Mercurio Digital todavía no muestra la edición del {ft}.\n"
            "Por eso no hay informe de hoy. No es un problema de su computador."),
        3: (f"El programa no pudo leer El Mercurio del {ft}.\n"
            "Esto NO significa que no haya remates. Significa que el programa no logró entrar al diario.\n"
            "No es un problema de su computador."),
        4: (f"El programa leyó El Mercurio del {ft}, pero le faltó una parte.\n"
            "Para no mandarle un informe incompleto, lo está intentando de nuevo.\n"
            "No es un problema de su computador."),
        5: (f"No se ha encontrado la sección 1616 en ninguna parte de El Mercurio del {ft}.\n"
            "Se presume que El Mercurio todavía no la ha publicado.\n"
            "No es un problema de su computador ni del programa."),
    }.get(codigo, (f"El programa tuvo un error y no generó el informe del {ft}.\n"
                   "No es un problema de su computador ni de su internet."))


def aviso_todavia_no(codigo: int) -> None:
    """Desde las 6:00, una sola vez por día. Va al abogado y a Diego."""
    ft = fecha_texto()
    texto = (f"Todavía no es posible hacer el informe de remates del {ft}.\n"
             f"{motivo_simple(codigo).replace('Por eso no hay informe de hoy. ', '')}\n"
             + ("El programa lo seguirá intentando solo hasta las 7:05. Si a esa hora todavía no aparece, "
                "se intentará también a las 8, a las 9 y por última vez a las 10 de la mañana.\n"
                if codigo in (2, 5) else
                f"El programa lo seguirá intentando solo. El último intento será a las {ULTIMO_INTENTO} de la mañana.\n")
             + "Si sale bien antes, le llegará el informe como siempre.")
    pref = "ENSAYO. " if MODO != "real" else ""
    enviar(para_todos(), f"{pref}Remates El Mercurio, {ft}. Todavía no hay informe", f"Buenos días.\n\n{texto}\n\n{PIE}")
    log("Aviso de las 6 enviado")


def aviso_sin_1616(codigo: int = 5) -> None:
    """Desde el 23 de Diciembre de 2026 también cuando a las 7 no aparece la edición entera (código 2). 17 de Diciembre de 2026. A las 7, una sola vez, cuando se leyó el diario completo y no aparece la sección 1616.
    Va al abogado y a Diego. Texto pedido por Diego."""
    ft = fecha_texto()
    texto = (f"Todavía no es posible hacer el informe de remates del {ft}.\n"
             + (f"No se ha encontrado la sección 1616 en ninguna parte de El Mercurio del {ft}. " if codigo == 5 else
                f"El Mercurio Digital todavía no muestra la edición del {ft}. ")
             + "Se presume que todavía no se ha publicado.\n"
             "No es un problema de su computador ni del programa.\n"
             "Se seguirá intentando a las 8, a las 9 y el último intento será a las 10 de la mañana.\n"
             "Si sale bien antes, le llegará el informe como siempre.")
    pref = "ENSAYO. " if MODO != "real" else ""
    enviar(para_todos(), f"{pref}Remates El Mercurio, {ft}. Todavía no aparecen los remates",
           f"Buenos días.\n\n{texto}\n\n{PIE}")
    log(f"Aviso de las 7 enviado (código {codigo}, se sigue a las 8, 9 y 10)")


def aviso_correo_pendiente(detalle: str) -> None:
    """Solo a Diego. El Excel de hoy está guardado en Supabase y falló el correo. Al abogado no se le dice que no hay
    informe, porque los intentos de las 8, 9 y 10 lo reenvían (22 de Diciembre de 2026)."""
    enviar([os.environ["CORREO_DIEGO"]], f"AVISO Mercurio {FECHA}. El Excel está listo y no salió el correo",
           f"El Excel del {fecha_texto()} quedó guardado en Supabase, en informes/, pero falló el correo al abogado.\n"
           "Se vuelve a mandar solo a las 8, a las 9 y a las 10.\n\n"
           f"Corrida en GitHub\n{link_corrida()}\n\n{detalle}\n")


ASUNTO_FALLA = {1: "Error del programa", 2: "El diario no mostró la edición", 3: "No se pudo leer el diario",
                4: "Lectura incompleta", 5: "No apareció la sección 1616"}


def que_paso(codigo: int, salida: str) -> str:
    """Explicación para Diego, en palabras, al comienzo del aviso de falla. Antes el correo solo decía "Código 1" y el error
    quedaba al final, entre 60 líneas (27 de Diciembre de 2026)."""
    if codigo != 1:
        return motivo_simple(codigo)
    if "se cortó. Algún servicio dejó de responder" in salida:
        return f"El programa pasó de {LIMITE_MAIN // 60} minutos y se cortó. Algún servicio dejó de responder."
    leidas = re.search(r"Navegador cerrado\. (\d+) páginas leídas", salida)
    etapa = (f"El diario se leyó bien ({leidas.group(1)} páginas). El programa se cayó después, al procesar los avisos."
             if leidas else "El programa se cayó mientras leía el diario." if "Iniciando Playwright" in salida
             else "La falla no fue al leer el diario. Fue al preparar la corrida, guardar en Supabase o mandar el correo.")
    errores = re.findall(r"(?m)^((?:[\w.]*(?:Error|Exception|Interrupt))\b.*)$", salida)
    lugares = re.findall(r'File "[^"]*?([\w-]+[/\\][\w.-]+\.py|main\.py)", line (\d+), in (\w+)', salida)
    if errores:
        etapa += f"\nError. {errores[-1][:200]}"
    if lugares:
        etapa += f"\nLugar. {lugares[-1][0]}, línea {lugares[-1][1]}, en {lugares[-1][2]}"
    return etapa + "\nPara arreglarlo, pásale este correo completo a Claude. Al final van las últimas líneas del programa."


def avisos_de_falla(codigo: int, salida: str, solo_diego: bool = False, intentos: int = 0) -> None:
    ft = fecha_texto()
    simple = motivo_simple(codigo)
    hasta = str(HORA_ULTIMO_EXTRA) if EXTENDIDO else ULTIMO_INTENTO
    if codigo == 5 and EXTENDIDO:
        simple = (f"La sección 1616 siguió sin aparecer en El Mercurio del {ft}.\n"
                  "Se presume que El Mercurio no la publicó hoy o la publicará más tarde.\n"
                  "No es un problema de su computador ni del programa.")
    if codigo == 2 and EXTENDIDO:
        simple = (f"El Mercurio Digital siguió sin mostrar la edición del {ft}.\n"
                  "No es un problema de su computador ni del programa.")
    if intentos:
        simple = (f"Se hicieron {intentos} intento(s) entre las 5 y las {hasta} de la mañana y el problema sigue. "
                  "No se intentará más por hoy.\n" + simple)
    simple += ("\nDiego ya fue avisado.\n"
               "Mientras tanto puede revisar los remates en El Mercurio, Clasificados, sección 1616.")
    abogado = [x for x in para_todos() if x != os.environ.get("CORREO_DIEGO", "").strip()]
    pref = "ENSAYO. " if MODO != "real" else ""
    if abogado and not solo_diego:
        enviar(abogado, f"{pref}Remates El Mercurio, {ft}. Hoy no hay informe", f"Buenos días.\n\n{simple}\n\n{PIE}")
    cola = "\n".join(salida.strip().splitlines()[-60:])
    enviar([os.environ["CORREO_DIEGO"]], f"{pref}AVISO Mercurio {FECHA}. Código {codigo}. {ASUNTO_FALLA.get(codigo, 'Falla')}",
           f"Falló la corrida del {ft} (modo {MODO}). Código de salida {codigo}.\n\nQué pasó\n{que_paso(codigo, salida)}\n\n"
           f"No se subió el historial a Supabase.\n\nLo que vio el abogado\n{simple}\n\n"
           f"Corrida en GitHub\n{link_corrida()}\n\nÚltimas líneas del programa\n{cola}\n")
    log("Avisos de falla enviados")


def guardar_incompleto(excel: Path, salida: str) -> None:
    """Deja en Supabase el Excel y el historial de un intento incompleto, por si el último intento falla del todo."""
    E.subir(excel, f"{INCOMPLETO}.xlsx")
    E.subir(RAIZ / "causas_ojv.xlsx", f"{INCOMPLETO}_causas_ojv.xlsx")
    m = re.search(r"Causas nuevas \d+\. Avisos sin rol \d+", salida)
    E.subir_texto(f"{excel.name}\n{m.group(0) if m else ''}", f"{INCOMPLETO}.txt")
    log(f"El Excel puede estar incompleto y no es el último intento. Queda guardado ({excel.name}) y se vuelve a intentar")


def traer_incompleto() -> tuple[Path, str]:
    E.bajar(f"{INCOMPLETO}.txt", RAIZ / "_incompleto.txt")
    nombre, _, linea = (RAIZ / "_incompleto.txt").read_text(encoding="utf-8").partition("\n")
    INFORMES.mkdir(exist_ok=True)
    E.bajar(f"{INCOMPLETO}.xlsx", INFORMES / nombre)
    E.bajar(f"{INCOMPLETO}_causas_ojv.xlsx", RAIZ / "causas_ojv.xlsx")
    return INFORMES / nombre, linea


def avisar_key_inciti() -> None:
    """Solo a Diego, una vez al día, si inciti rechazó la key o la cuenta (23 de Diciembre de 2026). Antes se veía igual que
    una falla pasajera del servicio. Nunca detiene la corrida."""
    try:
        r = json.loads(TAS_RESUMEN.read_text(encoding="utf-8")) if TAS_RESUMEN.exists() else {}
        marca = f"{P}avisos/{FECHA}_key_inciti.txt"
        if not r.get("rechazo") or E.existe(marca):
            return
        enviar([os.environ["CORREO_DIEGO"]], f"AVISO Mercurio {FECHA}. inciti rechazó la cuenta",
               f"inciti respondió {r['rechazo']} y hoy no se pudo tasar. No es una falla pasajera. Puede ser la key vencida, "
               "la cuenta suspendida o el plan sin saldo.\nMientras no se arregle, el informe sale igual pero sin tasaciones.")
        E.subir_texto(f"respuesta {r['rechazo']}", marca)
    except Exception as e:
        log(f"No se pudo avisar por la key de inciti ({type(e).__name__}). La corrida sigue")


def main() -> int:
    global EXTENDIDO, CORREO
    EXTENDIDO = E.existe(MARCA_SIN_1616)
    log(f"Edición {FECHA}. Modo {MODO}. Hora {AHORA:%H:%M}. Último intento {'sí' if es_final() else 'no'}"
        + (". Hoy se sigue hasta las 10 porque a las 7 no aparecía la edición o la sección 1616" if EXTENDIDO else ""))
    if MODO == "real" and E.existe(MARCA):
        E.bajar(MARCA, RAIZ / "_marca.txt")
        marca = (RAIZ / "_marca.txt").read_text(encoding="utf-8")
        if marca.startswith("enviado"):
            log(f"La edición {FECHA} ya se envió ({marca.strip()}). No se hace nada")
            return 0
        if marca.startswith("pendiente_correo excel="):
            nombre = marca.split("=", 1)[1].strip()
            log(f"El Excel {nombre} quedó guardado pero el correo no salió. Se reenvía")
            CORREO = "pendiente"
            INFORMES.mkdir(exist_ok=True)
            E.bajar(f"{P}informes/{nombre}", INFORMES / nombre)
            correo_excel(INFORMES / nombre, "", "INCOMPLETO" in nombre)
            CORREO = "enviado"
            E.subir_texto(f"enviado excel={nombre} (reenviado)", MARCA)
            return 0
    if MODO == "real" and not os.environ.get("INTENTO_FINAL") and E.existe(MARCA_FINAL):
        log("Hoy ya se avisó que no hubo informe. No se intenta más")
        return 0

    intentos = 1
    if E.existe(CONTADOR):
        E.bajar(CONTADOR, RAIZ / "_intentos.txt")
        intentos = int((RAIZ / "_intentos.txt").read_text(encoding="utf-8").strip() or 0) + 1
    E.subir_texto(str(intentos), CONTADOR)
    log(f"Intento número {intentos} de hoy")
    if intentos == 1 and MODO == "real" and not FORZADO:
        vigilar_commits()

    bajar_historial()
    shutil.copy2(RAIZ / "causas_ojv.xlsx", RAIZ / "_causas_antes.xlsx")
    E.bajar("estado/ia_respuestas.zip", RAIZ / "_ia_bajado.zip")
    try:
        with zipfile.ZipFile(RAIZ / "_ia_bajado.zip") as z:
            z.extractall(CARPETA_IA)
    except zipfile.BadZipFile:
        # El archivo de respuestas llegó dañado (10 de Noviembre de 2026). Antes la corrida se caía aquí en todos los
        # intentos y ese día no salía informe. Ahora se guarda el archivo dañado aparte y la corrida sigue. Haiku lee de
        # nuevo los avisos de hoy, que cuesta centavos. Si lo que falla es la bajada, se reintenta como siempre.
        (CARPETA_IA / "direccion").mkdir(parents=True, exist_ok=True)
        try:
            E.subir(RAIZ / "_ia_bajado.zip", f"{P}respaldos/ia_respuestas_danado_{FECHA}.zip", "application/zip")
        except Exception:
            pass
        log("El archivo de respuestas de Haiku llegó dañado. Se guardó aparte en respaldos/ y la corrida sigue sin él")
    log(f"Memoria bajada de Supabase. Respuestas de Haiku disponibles {contar_ia()}")
    entorno = dict(os.environ)
    bajar_busquedas()
    if not bajar_tasaciones():
        entorno["TASACION_APAGADA"] = "1"
    if MODO != "real" and not entorno.get("TASACION_TOPE"):
        entorno["TASACION_TOPE"] = "5"          # en ensayo se pagan pocas tasaciones

    PRINCIPAL.unlink(missing_ok=True)
    inicio = time.time()
    codigo, salida = correr_main(entorno)
    print(salida, flush=True)
    excels = sorted((p for p in INFORMES.glob("Reporte *.xlsx") if p.stat().st_mtime >= inicio - 1),
                    key=lambda p: p.stat().st_mtime)
    excel = excels[-1] if excels else None
    log(f"main.py terminó con código {codigo}. Excel {excel.name if excel else 'ninguno'}")
    guardar_captura(salida)
    subir_tasaciones()
    subir_principal()
    subir_busquedas()
    avisar_key_inciti()

    if codigo == 4 and excel and not es_final():
        guardar_incompleto(excel, salida)
        guardar_memoria(con_historial=False)
        excel = None                       # sigue abajo como un intento que no salió bien
    elif (codigo not in (0, 4) or (codigo == 4 and not excel)) and es_final() and E.existe(f"{INCOMPLETO}.txt"):
        excel, salida = traer_incompleto()
        codigo = 4
        log(f"El último intento falló. Se manda el Excel incompleto de un intento anterior ({excel.name})")
    if codigo in (0, 4) and excel:
        guardar_memoria(con_historial=True)
        E.subir(excel, f"{P}informes/{excel.name}",
                "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
        E.subir_texto(f"pendiente_correo excel={excel.name}", MARCA)
        CORREO = "pendiente"
        correo_excel(excel, salida, incompleto=(codigo == 4))
        CORREO = "enviado"
        E.subir_texto(f"enviado excel={excel.name}", MARCA)
        return 0
    if codigo == 0:
        # Regla de los 4 días. Sin causas nuevas, main.py igual anota las causas repetidas del día. Si el historial cambió,
        # se sube, para que el trencito de 4 días no pierda ese día.
        cambio = (RAIZ / "causas_ojv.xlsx").read_bytes() != (RAIZ / "_causas_antes.xlsx").read_bytes()
        guardar_memoria(con_historial=cambio)
        correo_sin_causas(con_fallos=False)
        E.subir_texto("enviado sin causas nuevas", MARCA)
        return 0
    if codigo in (2, 5) and FINAL and not FORZADO and not EXTENDIDO and AHORA.hour < HORA_ULTIMO_EXTRA:
        aviso_sin_1616(codigo)
        E.subir_texto(f"avisado a las {AHORA:%H:%M}, {intentos} intentos", MARCA_SIN_1616)
        log("No aparece la edición o la sección 1616. Se sigue intentando a las 8, 9 y 10")
        return 0
    if not es_final():
        if not EXTENDIDO and AHORA.hour >= HORA_AVISO and not E.existe(MARCA_6AM):
            aviso_todavia_no(codigo)
            E.subir_texto(f"avisado a las {AHORA:%H:%M}, código {codigo}", MARCA_6AM)
        log("No salió bien y no es el último intento. El siguiente intento lo vuelve a probar")
        return 0
    if codigo == 4:
        guardar_memoria(con_historial=False)
        correo_sin_causas(con_fallos=True)
        avisos_de_falla(codigo, salida, solo_diego=True, intentos=intentos)
        E.subir_texto(f"código {codigo}, {intentos} intentos", MARCA_FINAL)
        return 1
    avisos_de_falla(codigo, salida, intentos=intentos)
    E.subir_texto(f"código {codigo}, {intentos} intentos", MARCA_FINAL)
    return 1


def al_fallar(detalle: str) -> None:
    """Un error inesperado cortó el intento. Decide a quién se le avisa."""
    print(detalle, flush=True)
    if CORREO == "enviado":
        log("El correo con el Excel sí salió. Falló solo guardar la marca de enviado")
        return
    if not es_final():
        return
    try:
        if CORREO == "pendiente" and not FORZADO and AHORA.hour < HORA_ULTIMO_EXTRA:
            aviso_correo_pendiente(detalle)
            return
        if not FORZADO and AHORA.hour in (8, 9):
            # A las 8 y a las 9 solo a Diego y el día sigue abierto. Con Supabase caído toda la mañana, el abogado recibía el
            # mismo "Hoy no hay informe" en cada intento (23 de Diciembre de 2026).
            avisos_de_falla(1, detalle, solo_diego=True)
            return
        avisos_de_falla(1, detalle)
        # Marca de fin del día, para que un intento de las 8 a las 10 no vuelva a avisar (17 de Diciembre de 2026)
        E.subir_texto("código 1, error inesperado", MARCA_FINAL)
    except Exception:
        traceback.print_exc()


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception:
        al_fallar(traceback.format_exc())
        sys.exit(1)
