# PLANTILLA. Copiar como config.py (que NO va a GitHub) y completar las credenciales.
from pathlib import Path

RAIZ = Path(__file__).resolve().parent

# El Mercurio Digital
MERCURIO_USER = ""   # RUT sin puntos ni guion
MERCURIO_PASS = ""   # contraseña
MERCURIO_BASE_URL = "https://digital.elmercurio.com"

# Carpetas (relativas al proyecto)
PERFIL_NAVEGADOR = RAIZ / "perfil_navegador"   # sesión guardada, separada de la del Mercurio
CAPTURAS = RAIZ / "capturas"                    # texto de cada página leída, por fecha

# Supabase, proyecto Agendar_Calendario (20 de Octubre). La agenda baja de aquí lo que la nube leyó cada mañana.
SUPABASE_URL = "https://hkxxufbzerkbdpjaowrz.supabase.co"
SUPABASE_KEY = ""          # en el PC, la clave PUBLICABLE (sb_publishable_...), que solo lee (F3-08). La secreta va solo en los secretos de GitHub.
CARGA_REAL_APROBADA = False   # la agenda real (agendar_remates.db) solo se actualiza cuando Diego lo apruebe

# 11 de Diciembre de 2026. Tasación Inciti para la tabla de venta. La lee del proyecto mercurio-robot (Supabase), SOLO el archivo
# estado/tasaciones.csv del bucket "mercurio", con la clave publicable y la regla agenda_lee_solo_tasaciones. Nunca escribe allá.
MERCURIO_SUPABASE_URL = "https://tvzlkocnbfstareakwoc.supabase.co"
MERCURIO_SUPABASE_KEY = ""   # clave publicable (sb_publishable_...) de mercurio-robot
