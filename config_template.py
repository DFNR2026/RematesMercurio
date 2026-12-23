# TEMPLATE — Copiar como config.py y completar credenciales
# NO subir config.py a GitHub (está en .gitignore)
"""
Configuración global del sistema de análisis de remates judiciales.
"""
import os

# === RUTAS (auto-detectadas, no cambiar) ===
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
REPORTES_DIR           = os.path.join(BASE_DIR, "Informe final")
CAUSAS_XLSX   = os.path.join(BASE_DIR, "causas_ojv.xlsx")

# === CLAVES API ===
ANTHROPIC_API_KEY = "sk-ant-XXXXXXXXXX"  # <-- PEGAR TU API KEY DE ANTHROPIC AQUÍ
# La IA es Claude Haiku (motor/ia_comun.py). DeepSeek se retiró del programa el 17 de Octubre de 2026.
# Tasación comercial con inciti (motor/tasacion.py, 24 de Noviembre de 2026). En GitHub viene del secreto INCITI_API_KEY.
# Vacía, el robot no tasa y el Excel queda como antes. En el PC no se usa (el robot no corre en el PC).
INCITI_API_KEY = ""
# Solo para los scripts de Exploracion_tasacion, en el PC de Diego.
INCITI_API_KEY_PRODUCCION = ""
INCITI_API_KEY_STAGING = ""

# === EXCEL SHEETS ===
SHEET_REFERENCIA = "REFERENCIA"
SHEET_CAUSAS = "CAUSAS"

# === EL MERCURIO DIGITAL ===
MERCURIO_USER     = ""   # <-- RUT sin puntos ni guión
MERCURIO_PASS     = ""   # <-- Contraseña El Mercurio Digital
MERCURIO_BASE_URL = "https://digital.elmercurio.com"
