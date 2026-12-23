"""Respaldo diario de la base (30 de Octubre, hallazgo F3-01 de la auditoría).
Lo llama el servidor de la agenda al abrirse, antes de tocar la base. Guarda una copia por día en la carpeta 'respaldos'
que queda junto a la base (D:\\Agendar_Remates\\respaldos para la base real) y deja solo las últimas GUARDAR.
La copia se hace con la función de respaldo de SQLite (sirve aunque la base esté abierta) y se revisa con quick_check
antes de guardarla. Si la base está dañada no se guarda nada y no se borra ningún respaldo bueno.
"""
import datetime as dt
import sqlite3
from pathlib import Path



class ErrorRespaldo(Exception):
    """La base está sana pero hoy no se pudo guardar la copia (disco lleno, archivo en uso). No impide abrir la agenda."""


GUARDAR = 14          # días de respaldo que se conservan. Puesto por Claude, sugerencia del auditor.


def carpeta_de(ruta_base):
    return Path(ruta_base).parent / "respaldos"


def respaldar(ruta_base, hoy=None, guardar=GUARDAR):
    """Devuelve la ruta del respaldo nuevo, o None si la base no existe o ya hay respaldo de hoy.
    Lanza sqlite3.DatabaseError si la base está dañada o si falta habiendo respaldos, y ErrorRespaldo si la base está sana y
    solo falló la copia."""
    ruta_base = Path(ruta_base)
    if not ruta_base.exists():
        # 22 de Diciembre (auditoría). Antes se creaba una base vacía en silencio, sin las causas de Diego, y la rotación iba borrando
        # los respaldos buenos en 14 días.
        if any(carpeta_de(ruta_base).glob(f"{ruta_base.stem}_????-??-??*.db")):
            raise sqlite3.DatabaseError(f"No está el archivo {ruta_base.name} y sí hay respaldos. No se creó una base vacía.")
        return None
    hoy = hoy or dt.date.today().isoformat()
    carpeta = carpeta_de(ruta_base)
    destino = carpeta / f"{ruta_base.stem}_{hoy}.db"
    if destino.exists():
        return None
    temporal = carpeta / f"{ruta_base.stem}_{hoy}.tmp"
    try:
        carpeta.mkdir(exist_ok=True)
        # 22 de Diciembre (auditoría). Se abre normal y no en solo lectura. Si el PC se apagó mientras se escribía, SQLite necesita
        # escribir para deshacer lo que quedó a medias. En solo lectura fallaba y la agenda decía "base dañada" estando sana.
        origen = sqlite3.connect(ruta_base)
        try:
            copia = sqlite3.connect(temporal)
            try:
                origen.backup(copia)
                revision = copia.execute("PRAGMA quick_check").fetchone()[0]
            finally:
                copia.close()
        except sqlite3.DatabaseError as e:
            # Puede ser la base dañada o solo la copia (disco lleno). Lo decide la revisión de la propia base.
            try:
                sana = origen.execute("PRAGMA quick_check").fetchone()[0] == "ok"
            except sqlite3.DatabaseError:
                sana = False
            if sana:
                raise ErrorRespaldo(str(e)) from e
            revision = "error al copiar"
        finally:
            origen.close()
        if revision != "ok":
            temporal.unlink(missing_ok=True)
            raise sqlite3.DatabaseError(f"La base {ruta_base.name} no pasó la revisión ({revision}). No se guardó respaldo.")
        temporal.replace(destino)
    except (OSError, ErrorRespaldo) as e:
        try:
            temporal.unlink(missing_ok=True)
        except OSError:
            pass
        raise ErrorRespaldo(str(e)) from e
    for p in sorted(carpeta.glob(f"{ruta_base.stem}_????-??-??.db"))[:-guardar]:
        try:
            p.unlink()
        except OSError:          # en uso o bloqueado. Se borra otro día, no impide abrir (22 de Diciembre)
            pass
    return destino


def pagina_base_danada(ruta_base, error):
    """Escribe en la carpeta de respaldos una página que explica que la base está dañada y qué respaldos hay.
    La abre el servidor en el navegador en vez de quedar mudo (F3-01, 30 de Octubre). Devuelve su ruta."""
    import html
    from interfaz.datos import larga
    ruta_base = Path(ruta_base)
    carpeta = carpeta_de(ruta_base)
    carpeta.mkdir(exist_ok=True)
    dias = sorted((p.stem[len(ruta_base.stem) + 1:] for p in carpeta.glob(f"{ruta_base.stem}_????-??-??.db")), reverse=True)
    lista = "".join(f"<li>{html.escape(larga(d))}</li>" for d in dias) or "<li>No hay respaldos guardados.</li>"
    pagina = carpeta / "BASE_DANADA.html"
    pagina.write_text(f"""<!doctype html><html lang="es"><head><meta charset="utf-8"><title>La agenda no pudo abrir</title>
<style>body{{font-family:Segoe UI,Arial,sans-serif;background:#1d2024;color:#e8eaed;max-width:720px;margin:40px auto;padding:0 16px;line-height:1.5}}
h1{{color:#ff6b6b}}code{{background:#2b3036;padding:2px 6px}}</style></head><body>
<h1>La agenda no pudo abrir su base de datos</h1>
<p>No se cambió nada. La base es <code>{html.escape(str(ruta_base))}</code>.</p>
<p>Detalle del error. {html.escape(str(error))}</p>
<p>Los respaldos están en <code>{html.escape(str(carpeta))}</code>. Hay de estos días.</p><ul>{lista}</ul>
<p>Pídele a Claude que revise la base y la reponga desde el respaldo más nuevo que esté sano.</p>
</body></html>""", encoding="utf-8")
    return pagina
