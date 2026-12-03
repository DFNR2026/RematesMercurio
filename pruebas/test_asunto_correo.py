"""Asunto del correo con Excel (3 de Diciembre de 2026, pedido de Diego).
El correo del robot dice "SIN PJUD (posee inciti)" para no confundirlo con el correo final de la tarea del PJUD."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from servidor import diario as D  # noqa: E402

enviados = []
D.enviar = lambda para, asunto, cuerpo, adjuntos=None, html=None: enviados.append(asunto)
D.para_todos = lambda: ["a@b.c"]
D.FECHA = "2026-12-03"
ok = 0
casos = [
    ("real", False, "El Mercurio, jueves 3 de diciembre del 2026 SIN PJUD (posee inciti)"),
    ("real", True, "El Mercurio, jueves 3 de diciembre del 2026 SIN PJUD (posee inciti). Puede estar incompleto"),
    ("ensayo", False, "ENSAYO. El Mercurio, jueves 3 de diciembre del 2026 SIN PJUD (posee inciti)"),
]
for modo, inc, esperado in casos:
    D.MODO = modo
    enviados.clear()
    D.correo_excel(Path("x.xlsx"), "Causas nuevas 3. Avisos sin rol 0", inc)
    assert enviados == [esperado], (enviados, esperado)
    ok += 1
# La tarea del PJUD busca el correo del robot por "SIN PJUD" y no debe tomar el correo final "INCITI + PJUD".
assert "INCITI + PJUD" not in casos[0][2]
ok += 1
print(f"test_asunto_correo {ok} OK")
