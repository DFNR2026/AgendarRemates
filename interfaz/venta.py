"""Gestión de venta de las propiedades compradas en remate (pedido de Diego, 11 de Diciembre de 2026).

Una tabla por propiedad que Diego agrega desde Buscar remates. Los montos que escribe Diego se guardan en Supabase, proyecto
Agendar_Calendario, tabla public.venta_propiedades (creada el 11 de Diciembre con su aprobación). La clave publicable del PC
puede leer, agregar y editar esa tabla, y NO puede borrar. Quitar una fila la deja con activa = false.

La Tasación Inciti la hace el robot del proyecto Mercurio (D:\\Mercurio, solo de consulta) y queda en Supabase, proyecto
mercurio-robot, bucket privado "mercurio", archivo estado/tasaciones.csv. La agenda solo lo LEE, con la clave publicable de
mercurio-robot y una regla que deja leer únicamente ese archivo (agenda_lee_solo_tasaciones, aprobada por Diego el 11 de
Diciembre). Nunca escribe en el Mercurio.

Cruce de la tasación con la propiedad. El Mercurio guarda la causa como "rol-año|tribunal" con el tribunal tal como lo leyó
(motor/tasacion.py, _clave). La agenda guarda causas.clave con el tribunal normalizado (db/carga.py, clave_causa). Por eso la
llave del Mercurio se normaliza con la MISMA función antes de comparar.

Los cálculos (costos máximos, promedio, delta, % de retorno y puja sugerida) se hacen aquí y no se guardan en Supabase,
así nunca quedan desactualizados. Ninguna prueba llama a Supabase (pruebas/test_venta.py usa una conexión de mentira).
"""
from __future__ import annotations

import csv
import datetime as dt
import importlib.util
import io
import json
import math
import re
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

from interfaz import datos as D
from interfaz.datos import rol_texto

RAIZ = Path(__file__).resolve().parent.parent

TABLA = "venta_propiedades"
TASACIONES = "mercurio/estado/tasaciones.csv"         # bucket/archivo en el proyecto mercurio-robot
TRAMITACION_POR_DEFECTO = 500_000                      # pedido de Diego, editable por fila
REMODELACION_POR_DEFECTO = 1_000_000                   # pedido de Diego del 11 de Diciembre, editable por fila
VENTA_BAJO_PROMEDIO = 15_000_000                       # precio de venta por defecto, promedio de tasaciones menos esto (Diego, 1 de Enero de 2027)
MARGEN_POR_DEFECTO = 20_000_000                        # margen objetivo por defecto (Diego, 1 de Enero de 2027)
PRINCIPAL = "mercurio/estado/principal.csv"            # tabla principal de cada día, la guarda el Mercurio (1 de Enero de 2027)
DIAS_SEMANAS = 45                                      # cuántos días hacia atrás se revisan al armar los sets. Puesto por Claude.
POR_DEFECTO = {"costo_tramitacion": TRAMITACION_POR_DEFECTO, "costo_remodelacion": REMODELACION_POR_DEFECTO}
ESPERA_SEG = 15                                        # tiempo máximo por pedido a Supabase. Puesto por Claude.
CACHE_TASACIONES_SEG = 600                             # se vuelve a bajar a lo más cada 10 minutos. Puesto por Claude.

DEUDAS = ["deuda_agua", "deuda_gas", "deuda_luz", "deuda_contribuciones", "deuda_derechos_aseo"]   # aseo, renombrada el 11 de Diciembre
COSTOS = DEUDAS + ["costo_tramitacion", "costo_remodelacion"]          # todo lo que se gasta, sin la puja
EDITABLES = COSTOS + ["puja_maxima", "tasacion_propiteq", "precio_venta", "margen_objetivo"]
FOTO = ["bien_clave", "causa_clave", "direccion", "tribunal", "rol", "anio", "minimo_monto", "minimo_moneda"]


def _ahora():
    return dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")


class ErrorVenta(ValueError):
    """Error que se muestra tal cual en la página."""


# ─────────────────────────── Configuración ───────────────────────────

def leer_config(raiz: Path = RAIZ) -> dict:
    p = raiz / "config.py"
    if not p.exists():
        return {}
    spec = importlib.util.spec_from_file_location("config_venta", p)
    c = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(c)
    return {"url": getattr(c, "SUPABASE_URL", ""), "clave": getattr(c, "SUPABASE_KEY", ""),
            "merc_url": getattr(c, "MERCURIO_SUPABASE_URL", ""), "merc_clave": getattr(c, "MERCURIO_SUPABASE_KEY", "")}


def pedir(url, clave, metodo="GET", cuerpo=None, cabeceras=None):
    """Un pedido HTTP a Supabase. Devuelve (código, texto). Se reemplaza en las pruebas."""
    cab = {"apikey": clave, "Authorization": f"Bearer {clave}", **(cabeceras or {})}
    datos = None
    if cuerpo is not None:
        datos = json.dumps(cuerpo).encode("utf-8")
        cab["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=datos, headers=cab, method=metodo)
    try:
        with urllib.request.urlopen(req, timeout=ESPERA_SEG) as r:
            return r.status, r.read().decode("utf-8")
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8", "replace")


# ─────────────────────────── Números ───────────────────────────

def entero(valor):
    """Lo que escribe Diego en una celda. Acepta "$20.000.000", "20000000" o vacío (None). Nunca negativo."""
    if valor is None:
        return None
    if isinstance(valor, bool):
        raise ErrorVenta("Monto no válido.")
    if isinstance(valor, (int, float)):
        n = valor
    else:
        t = str(valor).strip().replace("$", "").replace(" ", "").replace(".", "")
        if t == "":
            return None
        if "," in t:                                    # los centavos no existen en estos montos
            t = t.split(",")[0]
        if not t.isdigit():
            raise ErrorVenta(f"Monto no válido ({valor}). Escribe solo números.")
        n = int(t)
    if n < 0:
        raise ErrorVenta("El monto no puede ser negativo.")
    return int(round(n))


def redondear(x):
    """Redondeo al entero más cercano, con .5 hacia arriba, igual que Math.round de la página (round de Python no lo hace así)."""
    return math.floor(x + 0.5)


def valor(fila: dict, campo: str):
    """Lo que escribió Diego. Si la celda está vacía, lo que puso la automatización (columna auto). Nunca al revés."""
    if fila.get(campo) is not None:
        return fila[campo]
    return ((fila.get("auto") or {}).get(campo) or {}).get("valor")


def calcular(fila: dict, inciti_clp=None) -> dict:
    """Columnas calculadas de una fila. Una celda vacía cuenta como 0 en las sumas.
    Costos sin la puja = deudas + tramitaciones + remodelación.
    Puja sugerida = precio de venta - margen deseado - costos sin la puja.
    Puja usada = la puja máxima escrita. Si está vacía, la puja sugerida (si es positiva), pedido de Diego del 11 de Diciembre,
    porque sin puja los costos máximos quedaban chicos y el % de retorno salía absurdo (11.457%).
    Costos máximos = costos sin la puja + puja usada. Delta = precio de venta - costos máximos, solo si hay puja usada.
    % de retorno = delta / costos máximos x 100. Promedio de tasaciones = promedio de las que existan.
    Precio de venta vacío = promedio de tasaciones menos 15.000.000. Margen vacío = 20.000.000 (Diego, 1 de Enero de 2027).
    La página repite esta cuenta en calcV() para mostrarla al instante. pruebas/test_venta.py comprueba que las dos den lo mismo."""
    costos = sum(valor(fila, k) or 0 for k in COSTOS)
    tas = [x for x in (inciti_clp, valor(fila, "tasacion_propiteq")) if x]
    prom = redondear(sum(tas) / len(tas)) if tas else None
    venta, margen, puja = fila.get("precio_venta"), fila.get("margen_objetivo"), fila.get("puja_maxima")
    venta_auto, margen_auto = venta is None and prom is not None and prom > VENTA_BAJO_PROMEDIO, margen is None
    if venta_auto:
        venta = prom - VENTA_BAJO_PROMEDIO
    if margen_auto:
        margen = MARGEN_POR_DEFECTO
    sugerida = venta - margen - costos if venta is not None and margen is not None else None
    if puja is not None:
        usada, fuente = puja, "maxima"
    elif sugerida is not None and sugerida > 0:
        usada, fuente = sugerida, "sugerida"
    else:
        usada, fuente = None, None
    cmax = costos + (usada or 0)
    delta = venta - cmax if venta is not None and usada is not None else None
    pct = redondear(delta / cmax * 1000) / 10 if delta is not None and cmax > 0 else None
    return {"costos_sin_puja": costos, "costos_maximos": cmax, "promedio_tasaciones": prom, "n_tasaciones": len(tas),
            "delta": delta, "retorno_pct": pct, "puja_sugerida": sugerida, "puja_usada": usada, "puja_fuente": fuente,
            "venta_usada": venta, "venta_auto": venta_auto, "margen_usado": margen, "margen_auto": margen_auto}


# ─────────────────────────── Tasaciones de Inciti (solo lectura) ───────────────────────────

def llave_mercurio(causa: str) -> str | None:
    """'1180-2024|3° JUZGADO CIVIL DE SANTIAGO' del Mercurio -> '1180-2024|3 juzgado civil de santiago' como causas.clave."""
    from db.carga import normalizar
    if not causa or "|" not in causa:
        return None
    rol_anio, tribunal = causa.split("|", 1)
    return f"{rol_anio.strip()}|{normalizar(tribunal)}"


# Motivos del Mercurio cuando no hay valor (columna resultado de tasaciones.csv, motor/tasacion.py). 11 de Diciembre de 2026.
MOTIVOS = {"sin_comparables": "Inciti no encontró ventas parecidas para tasar",
           "falla": "Falló la tasación del Mercurio ese día"}


def leer_tasaciones(texto: str) -> dict:
    """Del CSV del Mercurio, una tasación por causa. Manda la más reciente CON valor, igual que el Mercurio, que solo reutiliza
    las filas "tasada" (motor/tasacion.py, buscar_en_memoria). Si ninguna tiene valor, queda la más reciente con su motivo en
    palabras. Se guardan también la dirección y el rol de avalúo que tasó Inciti según el SII, para que Diego compruebe en la
    tabla que la tasación es de esa propiedad (pedido del 11 de Diciembre)."""
    por_causa = {}
    for f in csv.DictReader(io.StringIO(texto)):
        llave = llave_mercurio(f.get("causa") or "")
        if not llave:
            continue
        try:
            clp = int(float(f["valor_clp"])) if (f.get("valor_clp") or "").strip() else None
        except ValueError:
            clp = None
        res = (f.get("resultado") or "").strip()
        orden = (clp is not None, f.get("fecha") or "", f.get("hora") or "")
        dato = {"clp": clp, "uf": f.get("valor_uf") or None, "fecha": f.get("fecha") or None,
                "pdf": f.get("pdf_url") or None,
                "texto": None if clp else (MOTIVOS.get(res) or (res.replace("_", " ").capitalize() if res else "Sin tasación")),
                "dir_sii": (f.get("direccion_sii") or "").strip() or None, "rol_sii": (f.get("rol_avaluo") or "").strip() or None,
                "comuna": (f.get("comuna") or "").strip() or None, "_orden": orden}
        previo = por_causa.get(llave)
        if previo is None or orden >= previo["_orden"]:
            por_causa[llave] = dato
    for d in por_causa.values():
        d.pop("_orden", None)
    return por_causa


_CACHE = {"cuando": 0.0, "datos": None, "error": None}


def tasaciones(conf: dict, pedir_fn=None, ahora=None) -> tuple[dict, str | None]:
    """(tasaciones por causa, error o None). Si falla, devuelve lo último que se bajó y el error para mostrarlo."""
    pedir_fn = pedir_fn or pedir           # se busca al usar, así las pruebas pueden poner un Supabase de mentira
    ahora = time.time() if ahora is None else ahora
    if _CACHE["datos"] is not None and ahora - _CACHE["cuando"] < CACHE_TASACIONES_SEG:
        return _CACHE["datos"], _CACHE["error"]
    if not conf.get("merc_url") or not conf.get("merc_clave"):
        return {}, "Falta MERCURIO_SUPABASE_URL o MERCURIO_SUPABASE_KEY en config.py, la Tasación Inciti no se puede leer."
    url = f"{conf['merc_url'].rstrip('/')}/storage/v1/object/authenticated/{TASACIONES}"
    try:
        codigo, texto = pedir_fn(url, conf["merc_clave"])
    except Exception as e:
        codigo, texto = None, f"{type(e).__name__}"
    if codigo == 200:
        _CACHE.update(cuando=ahora, datos=leer_tasaciones(texto), error=None)
    else:
        _CACHE.update(cuando=ahora, datos=_CACHE["datos"] or {},
                      error=f"No se pudo leer la Tasación Inciti del Mercurio ({codigo or texto}).")
    return _CACHE["datos"], _CACHE["error"]


def olvidar_tasaciones():
    _CACHE.update(cuando=0.0, datos=None, error=None)


# ─────────────────────────── Tabla en Supabase ───────────────────────────

def _rest(conf, consulta=""):
    if not conf.get("url") or not conf.get("clave"):
        raise ErrorVenta("Falta SUPABASE_URL o SUPABASE_KEY en config.py.")
    return f"{conf['url'].rstrip('/')}/rest/v1/{TABLA}{consulta}"


def _revisar(codigo, texto, que):
    if codigo not in (200, 201, 204):
        raise ErrorVenta(f"Supabase no aceptó {que} ({codigo}). {texto[:200]}")


def filas_supabase(conf, pedir_fn=None) -> list[dict]:
    pedir_fn = pedir_fn or pedir           # se busca al usar, así las pruebas pueden poner un Supabase de mentira
    codigo, texto = pedir_fn(_rest(conf, "?select=*&activa=eq.true&order=creado_en.asc"), conf["clave"])
    _revisar(codigo, texto, "la lectura de la tabla de venta")
    return json.loads(texto or "[]")


def copiar(conf, carpeta, hoy: str, pedir_fn=None, guardar: int = 30):
    """23 de Diciembre (auditoría). Los montos de Ventas viven solo en Supabase. Una vez al día se deja una copia de TODAS las filas,
    también las quitadas, en respaldos\\ventas_AAAA-MM-DD.json, y se guardan 30. Devuelve la ruta, o None si ya estaba la de hoy.
    Una respuesta vacía no se guarda, para que un problema de permisos no vaya reemplazando las copias buenas."""
    destino = Path(carpeta) / f"ventas_{hoy}.json"
    if destino.exists():
        return None
    codigo, texto = (pedir_fn or pedir)(_rest(conf, "?select=*&order=creado_en.asc"), conf["clave"])
    _revisar(codigo, texto, "la copia de la tabla de venta")
    filas = json.loads(texto or "[]")
    if not filas:
        return None
    destino.parent.mkdir(exist_ok=True)
    temporal = destino.with_suffix(".tmp")
    temporal.write_text(json.dumps(filas, ensure_ascii=False, indent=1), encoding="utf-8")
    temporal.replace(destino)
    for viejo in sorted(destino.parent.glob("ventas_????-??-??.json"))[:-guardar]:
        try:
            viejo.unlink()
        except OSError:
            pass                       # archivo en uso, se borra otro día
    return destino


# ─────────────────────────── Datos de la base local (solo lectura) ───────────────────────────

_FOTO_SQL = ("SELECT b.id AS bien_id, b.clave AS bien_clave, c.clave AS causa_clave, r.direccion, r.comuna, a.tribunal, a.tipo_id, a.rol, a.anio, "
             "r.minimo_monto, r.minimo_moneda, r.minimo_costas_clp, r.fecha_remate, r.id AS remate_id, e.fecha AS edicion "
             "FROM remates r JOIN avisos a ON a.id = r.aviso_id JOIN ediciones e ON e.id = a.edicion_id "
             "JOIN bienes b ON b.id = r.bien_id LEFT JOIN causas c ON c.id = b.causa_id ")


def _dict(cur, fila):
    return {d[0]: v for d, v in zip(cur.description, fila)} if fila else None


def foto_de_remate(con, remate_id: int) -> dict:
    cur = con.execute(_FOTO_SQL + "WHERE r.id = ?", (remate_id,))
    f = _dict(cur, cur.fetchone())
    if not f:
        raise ErrorVenta("Ese remate no tiene una propiedad identificada, no se puede agregar a la tabla de venta.")
    return f


def foto_de_bien(con, bien_clave: str) -> dict | None:
    """La publicación más nueva de la propiedad (vale la versión más nueva del aviso, decisión del 17 de Octubre)."""
    cur = con.execute(_FOTO_SQL + "WHERE b.clave = ? ORDER BY e.fecha DESC, r.id DESC LIMIT 1", (bien_clave,))
    return _dict(cur, cur.fetchone())


# Rol de avalúo impreso en el aviso. Mismo patrón que el Mercurio (D:\\Mercurio\\motor\\tasacion.py, _ROL_AVALUO y rol_avaluo,
# solo copiado, el Mercurio no se toca). Medido el 11 de Diciembre, 83 de 1.088 propiedades de la base lo traen (7%).
_ROL_AVALUO = re.compile(r"(?i)rol\s+(?:de\s+)?aval[uú]o(?:\s+fiscal)?(?:\s+(?:n[°ºo]\.?|n[uú]mero|nro\.?))?\s*:?\s*(\d{1,5})\s*-\s*(\d{1,5})\b")


def rol_avaluo_aviso(textos):
    """El rol de avalúo impreso en los avisos de la propiedad, si hay uno solo. Si no hay o hay varios distintos, None."""
    roles = {f"{int(a)}-{int(b)}" for t in textos or [] for a, b in _ROL_AVALUO.findall(t or "")}
    return roles.pop() if len(roles) == 1 else None


def rol_avaluo(sii, aviso):
    """Rol de avalúo para la columna de contribuciones (Diego, 11 de Diciembre). Manda el del SII que encontró Inciti, que está
    verificado. Si no hay, el impreso en el aviso. Si los dos existen y no coinciden, se avisa."""
    if sii:
        return {"rol": sii, "fuente": "SII", "aviso_dice": aviso if aviso and aviso != sii else None}
    if aviso:
        return {"rol": aviso, "fuente": "aviso", "aviso_dice": None}
    return None


# Portales de pago de agua, luz y gas por comuna (pedido de Diego del 11 de Diciembre). Datos en db/portales_pago.json, armados con
# búsquedas en la web, con la fuente de cada empresa en PORTALES_PAGO.md. Lo que no se pudo confirmar queda en blanco.
PORTALES = RAIZ / "db" / "portales_pago.json"
_PORTALES = {}


def _llave_comuna(c):
    from db.carga import normalizar
    return re.sub(r"[\s-]", "", normalizar(c or ""))     # "Til Til", "Tiltil" y "Til-Til" son la misma


def portales(comuna, ruta=None):
    """Empresas de agua, luz y gas de la comuna, cada una con su página de pago. None si la comuna no está en la lista."""
    ruta = Path(ruta or PORTALES)
    if ruta not in _PORTALES:
        try:
            d = json.loads(ruta.read_text(encoding="utf-8"))
            _PORTALES[ruta] = (d.get("empresas") or {}, {_llave_comuna(v["comuna"]): v for v in (d.get("comunas") or {}).values()})
        except (OSError, ValueError, KeyError):
            _PORTALES[ruta] = ({}, {})
    empresas, comunas = _PORTALES[ruta]
    c = comunas.get(_llave_comuna(comuna)) if comuna else None
    if not c:
        return None
    arma = lambda lista: [{"empresa": e, "url": (empresas.get(e) or {}).get("url"), "verificada": bool((empresas.get(e) or {}).get("verificada")),
                           "nota": (empresas.get(e) or {}).get("nota")} for e in lista]
    return {"agua": arma(c.get("agua") or []), "luz": arma(c.get("luz") or []), "gas": arma(c.get("gas") or []), "nota": c.get("nota")}


def textos_de_bien(con, bien_clave):
    return [r[0] for r in con.execute("SELECT a.texto FROM remates r JOIN avisos a ON a.id = r.aviso_id JOIN bienes b ON b.id = r.bien_id "
                                      "WHERE b.clave = ?", (bien_clave,))]


def _direccion(f):
    return ", ".join(x for x in (f.get("direccion"), f.get("comuna")) if x) or None


# ─────────────────────────── Acciones de la página ───────────────────────────

def _propiedades(con, bien_clave: str) -> int:
    """Cuántas propiedades distintas tiene la causa. La Tasación Inciti viene por causa, no por propiedad (22 de Diciembre)."""
    return con.execute("SELECT COUNT(*) FROM bienes WHERE causa_id IN (SELECT causa_id FROM bienes WHERE clave = ?)", (bien_clave,)).fetchone()[0]


def veces_rematada(con, bien_clave: str) -> int:
    """Cuántas veces se ha intentado rematar, según el diario (ediciones desde el 1 de Septiembre de 2026). 1 más cada nuevo llamado."""
    return 1 + con.execute("SELECT COUNT(*) FROM cambios k JOIN bienes b ON b.id = k.bien_id WHERE b.clave = ? AND k.campo = 'nuevo_llamado'",
                           (bien_clave,)).fetchone()[0]


def listar(conf, con, pedir_fn=None, filas=None) -> dict:
    """Las propiedades de Diego (Mis propiedades). Con filas, las de un set semanal."""
    pedir_fn = pedir_fn or pedir           # se busca al usar, así las pruebas pueden poner un Supabase de mentira
    if filas is None:
        filas = filas_supabase(conf, pedir_fn)
    tas, error_tas = tasaciones(conf, pedir_fn)
    salida = []
    for f in filas:
        local = foto_de_bien(con, f["bien_clave"]) if con is not None else None
        if local:                                       # lo de la base local manda, Supabase guarda la foto por si acaso
            f = {**f, "direccion": _direccion(local) or f.get("direccion"), "tribunal": local["tribunal"] or f.get("tribunal"),
                 "rol": local["rol"] or f.get("rol"), "anio": local["anio"] or f.get("anio"),
                 "minimo_monto": local["minimo_monto"], "minimo_moneda": local["minimo_moneda"],
                 "causa_clave": local["causa_clave"] or f.get("causa_clave")}
        t = tas.get(f.get("causa_clave") or "") or {}
        if not t.get("clp") and f.get("inciti_clp"):        # la tasación que quedó guardada al armar el set semanal
            t = {**t, "clp": f["inciti_clp"]}
        aviso_rol = rol_avaluo_aviso(textos_de_bien(con, f["bien_clave"])) if con is not None else None
        rol_txt = rol_texto(local["tipo_id"], local["rol"], local["anio"]) if local else (
            f"{f.get('rol')}-{f.get('anio')}" if f.get("rol") else "Sin rol")
        salida.append({**{k: f.get(k) for k in FOTO + EDITABLES}, "id": f.get("id"), "auto": f.get("auto") or {}, "activa": bool(f.get("activa")),
                       "veces": veces_rematada(con, f["bien_clave"]) if con is not None else 1, "rol_txt": rol_txt,
                       "fecha_remate": local["fecha_remate"] if local else None,
                       "minimo_costas_clp": local["minimo_costas_clp"] if local else None,   # en UF se suman enteras (ley de bancos)
                       # 11 de Diciembre (Diego). Comuna para buscar los derechos de aseo y rol de avalúo para las contribuciones.
                       "comuna": (local["comuna"] if local else None) or t.get("comuna"),
                       "portales": portales((local["comuna"] if local else None) or t.get("comuna")),
                       "rol_avaluo": rol_avaluo(t.get("rol_sii"), aviso_rol) or rol_avaluo(f.get("rol_avaluo"), None),
                       "propiedades_causa": _propiedades(con, f["bien_clave"]), "inciti": t or None, **calcular(f, t.get("clp"))})
    return {"filas": salida, "error_tasaciones": error_tas}


def agregar(conf, con, remate_id: int, pedir_fn=None) -> dict:
    """Agrega la propiedad del remate a la tabla. Si ya estaba (aunque se hubiera quitado), vuelve a aparecer con sus montos."""
    pedir_fn = pedir_fn or pedir           # se busca al usar, así las pruebas pueden poner un Supabase de mentira
    f = foto_de_remate(con, remate_id)
    foto = {"bien_clave": f["bien_clave"], "causa_clave": f["causa_clave"], "direccion": _direccion(f),
            "tribunal": f["tribunal"], "rol": f["rol"], "anio": f["anio"], "minimo_monto": f["minimo_monto"],
            "minimo_moneda": f["minimo_moneda"], "activa": True, "origen": "diego"}
    codigo, texto = pedir_fn(_rest(conf, "?on_conflict=bien_clave"), conf["clave"], "POST", [foto],
                             {"Prefer": "resolution=merge-duplicates,return=minimal"})
    _revisar(codigo, texto, "agregar la propiedad")
    return {"bien_clave": f["bien_clave"]}


def editar(conf, bien_clave: str, campo: str, valor, pedir_fn=None) -> dict:
    pedir_fn = pedir_fn or pedir           # se busca al usar, así las pruebas pueden poner un Supabase de mentira
    if campo not in EDITABLES:
        raise ErrorVenta("Esa columna no se puede escribir.")
    n = entero(valor)
    if n is None and campo in POR_DEFECTO:
        n = POR_DEFECTO[campo]                         # vacío vuelve al valor de siempre (tramitaciones y remodelación)
    q = "?bien_clave=eq." + urllib.parse.quote(bien_clave, safe="")
    codigo, texto = pedir_fn(_rest(conf, q), conf["clave"], "PATCH", {campo: n, "actualizado_en": _ahora()},
                             {"Prefer": "return=representation"})
    _revisar(codigo, texto, "el cambio")
    if not json.loads(texto or "[]"):
        raise ErrorVenta("Esa propiedad ya no está en la tabla de venta.")
    return {"campo": campo, "valor": n}


def quitar(conf, bien_clave: str, pedir_fn=None) -> dict:
    pedir_fn = pedir_fn or pedir           # se busca al usar, así las pruebas pueden poner un Supabase de mentira
    q = "?bien_clave=eq." + urllib.parse.quote(bien_clave, safe="")
    codigo, texto = pedir_fn(_rest(conf, q), conf["clave"], "PATCH", {"activa": False, "actualizado_en": _ahora()},
                             {"Prefer": "return=minimal"})
    _revisar(codigo, texto, "quitar la propiedad")
    return {}


def historial(conf, con, pedir_fn=None) -> dict:
    """Propiedades quitadas de la tabla de venta (Diego, 11 de Diciembre). Nada se borra. Quitar deja la fila con activa en falso
    y la hora en actualizado_en, que aquí se muestra como el momento en que se quitó. Lo más nuevo arriba."""
    pedir_fn = pedir_fn or pedir           # se busca al usar, así las pruebas pueden poner un Supabase de mentira
    codigo, texto = pedir_fn(_rest(conf, "?select=*&activa=eq.false&origen=eq.diego&order=actualizado_en.desc"), conf["clave"])
    _revisar(codigo, texto, "la lectura del historial de venta")
    salida = []
    for f in json.loads(texto or "[]"):
        local = foto_de_bien(con, f["bien_clave"]) if con is not None else None
        salida.append({"bien_clave": f["bien_clave"],
                       "direccion": (_direccion(local) if local else None) or f.get("direccion") or "Sin dirección",
                       "tribunal": (local["tribunal"] if local else None) or f.get("tribunal") or "Sin tribunal",
                       "rol_txt": rol_texto(local["tipo_id"], local["rol"], local["anio"]) if local else (
                           f"{f.get('rol')}-{f.get('anio')}" if f.get("rol") else "Sin rol"),
                       "quitada_en": f.get("actualizado_en"), "precio_venta": f.get("precio_venta"),
                       "puja_maxima": f.get("puja_maxima")})
    return {"filas": salida}


def restaurar(conf, bien_clave: str, pedir_fn=None) -> dict:
    """Devuelve a la tabla una propiedad quitada, con todos sus montos."""
    pedir_fn = pedir_fn or pedir           # se busca al usar, así las pruebas pueden poner un Supabase de mentira
    q = "?bien_clave=eq." + urllib.parse.quote(bien_clave, safe="")
    codigo, texto = pedir_fn(_rest(conf, q), conf["clave"], "PATCH", {"activa": True, "actualizado_en": _ahora()},
                             {"Prefer": "return=representation"})
    _revisar(codigo, texto, "volver a la tabla")
    if not json.loads(texto or "[]"):
        raise ErrorVenta("Esa propiedad no está en el historial.")
    return {}


# ─────────────────────────── Sets semanales (Diego, 1 de Enero de 2027) ───────────────────────────
# Cada semana, de lunes a domingo según la fecha del diario, junta las causas que pasaron los filtros del Mercurio. Un aviso repetido queda
# solo en la primera semana. Si el remate fracasó y se publica de nuevo, vuelve a aparecer en la semana nueva.

MESES = ["Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio", "Julio", "Agosto", "Septiembre", "Octubre", "Noviembre", "Diciembre"]


def lunes(fecha: str) -> str:
    d = dt.date.fromisoformat(fecha)
    return (d - dt.timedelta(days=d.weekday())).isoformat()


def nombre_semana(semana: str) -> str:
    """'2027-01-04' da 'Año 2027 - Enero - Semana 1 (lunes 4 al domingo 10 de Enero)'. El mes es el de su lunes."""
    a = dt.date.fromisoformat(semana)
    b = a + dt.timedelta(days=6)
    de = "" if a.month == b.month else f" de {MESES[a.month - 1]}"
    return f"Año {a.year} - {MESES[a.month - 1]} - Semana {(a.day - 1) // 7 + 1} (lunes {a.day}{de} al domingo {b.day} de {MESES[b.month - 1]})"


def _api(conf, ruta):
    return _rest(conf).rsplit("/", 1)[0] + "/" + ruta


def semanas(conf, pedir_fn=None) -> list[dict]:
    """Los sets que existen, del más nuevo al más antiguo."""
    codigo, texto = (pedir_fn or pedir)(_api(conf, "v_venta_semanas?select=semana,n&order=semana.desc"), conf["clave"])
    _revisar(codigo, texto, "la lectura de las semanas")
    return [{"semana": s["semana"], "n": s["n"], "nombre": nombre_semana(s["semana"])} for s in json.loads(texto or "[]")]


def listar_semana(conf, con, semana: str, pedir_fn=None) -> dict:
    """Las propiedades de un set. El orden lo pone la página, que es la que sabe el valor de la UF."""
    pedir_fn = pedir_fn or pedir
    semana = dt.date.fromisoformat(semana).isoformat()           # si no es una fecha, error y no llega a Supabase
    codigo, texto = pedir_fn(_api(conf, f"venta_semanas?select=llamado,{TABLA}(*)&semana=eq.{semana}&order=id.asc"), conf["clave"])
    _revisar(codigo, texto, "la lectura de la semana")
    filas = [{**x[TABLA]} for x in json.loads(texto or "[]") if x.get(TABLA)]
    return listar(conf, con, pedir_fn, filas)


def _bienes_de(con, causa_clave, edicion):
    """Propiedades de la causa publicadas en esa edición, con los datos de ese aviso."""
    cur = con.execute(_FOTO_SQL + "WHERE c.clave = ? AND e.fecha = ? ORDER BY r.id", (causa_clave, edicion))
    vistos = {}
    for fila in cur.fetchall():
        f = _dict(cur, fila)
        vistos.setdefault(f["bien_clave"], f)
    return list(vistos.values())


def _es_otro_llamado(con, bien_clave, desde, hasta, remate_antes=None, remate_ahora=None) -> bool:
    """El remate anterior ya había pasado cuando salió este aviso, y este trae una fecha que viene. Con las fechas basta, así la nube, que
    solo tiene la edición del día, decide lo mismo que el PC. Si falta alguna fecha, manda lo que detectó la base."""
    if remate_antes and remate_ahora:
        return str(remate_antes)[:10] < hasta <= str(remate_ahora)[:10]
    return con.execute("SELECT 1 FROM cambios k JOIN bienes b ON b.id = k.bien_id JOIN remates r ON r.id = k.remate_nuevo JOIN avisos a ON a.id = r.aviso_id "
                       "JOIN ediciones e ON e.id = a.edicion_id WHERE b.clave = ? AND k.campo = 'nuevo_llamado' AND e.fecha > ? AND e.fecha <= ?",
                       (bien_clave, desde, hasta)).fetchone() is not None


def importar_semanas(conf, con, hoy: str, pedir_fn=None) -> dict:
    """Lleva a los sets las causas filtradas que el Mercurio guardó y que todavía no están. Devuelve {nuevas, error}. Una edición que la agenda
    no ha bajado se deja para la próxima vez. No pisa nada de lo que escribió Diego."""
    pedir_fn = pedir_fn or pedir
    if not conf.get("merc_url") or not conf.get("merc_clave"):
        return {"nuevas": 0, "error": "Falta MERCURIO_SUPABASE_URL o MERCURIO_SUPABASE_KEY en config.py."}
    codigo, texto = pedir_fn(f"{conf['merc_url'].rstrip('/')}/storage/v1/object/authenticated/{PRINCIPAL}", conf["merc_clave"])
    if codigo != 200:
        return {"nuevas": 0, "error": f"Todavía no se puede leer la tabla filtrada del Mercurio ({codigo})."}
    desde = (dt.date.fromisoformat(hoy) - dt.timedelta(days=DIAS_SEMANAS)).isoformat()
    filas = sorted((f for f in csv.DictReader(io.StringIO(texto)) if (f.get("edicion") or "") >= desde), key=lambda f: f["edicion"])
    candidatos = [(f, b) for f in filas for b in _bienes_de(con, llave_mercurio(f.get("causa") or "") or "", f["edicion"])]
    if not candidatos:
        return {"nuevas": 0, "error": None}
    claves = sorted({b["bien_clave"] for _, b in candidatos})
    ya = {}
    for i in range(0, len(claves), 40):
        lista = ",".join('"' + c.replace('"', "") + '"' for c in claves[i:i + 40])
        codigo, texto = pedir_fn(_api(conf, "venta_semanas?select=bien_clave,edicion,llamado,fecha_remate&bien_clave=in.(" + urllib.parse.quote(lista, safe="") + ")"), conf["clave"])
        _revisar(codigo, texto, "la lectura de las semanas")
        for x in json.loads(texto or "[]"):
            ya.setdefault(x["bien_clave"], []).append((x["edicion"], x["llamado"], x.get("fecha_remate")))
    props, sets = {}, []
    for f, b in candidatos:
        k, ed = b["bien_clave"], f["edicion"]
        previas = sorted(ya.get(k, []), key=lambda x: x[:2])
        if previas and (ed <= previas[-1][0] or not _es_otro_llamado(con, k, previas[-1][0], ed, previas[-1][2], b["fecha_remate"])):
            continue
        n = max((x[1] for x in previas), default=0) + 1
        ya.setdefault(k, []).append((ed, n, b["fecha_remate"]))
        sets.append({"bien_clave": k, "semana": lunes(ed), "edicion": ed, "fecha_remate": b["fecha_remate"], "llamado": n})
        clp = (f.get("valor_clp") or "").strip()
        rol = rol_avaluo((f.get("rol_avaluo") or "").strip() or None, rol_avaluo_aviso(textos_de_bien(con, k)))
        props[k] = {"bien_clave": k, "causa_clave": b["causa_clave"], "direccion": _direccion(b), "tribunal": b["tribunal"], "rol": b["rol"], "anio": b["anio"],
                    "minimo_monto": b["minimo_monto"], "minimo_moneda": b["minimo_moneda"], "minimo_costas_clp": int(b["minimo_costas_clp"]) if b["minimo_costas_clp"] else None,
                    "comuna": b["comuna"] or (f.get("comuna") or "").strip() or None, "rol_avaluo": rol["rol"] if rol else None,
                    "inciti_clp": int(float(clp)) if clp else None}
    if not sets:
        return {"nuevas": 0, "error": None}
    # Primero nacen las que no existen, fuera de Mis propiedades. Después se ponen al día los datos del aviso, sin tocar lo de Diego.
    codigo, texto = pedir_fn(_rest(conf, "?on_conflict=bien_clave"), conf["clave"], "POST", [{**p, "activa": False, "origen": "robot"} for p in props.values()],
                             {"Prefer": "resolution=ignore-duplicates,return=minimal"})
    _revisar(codigo, texto, "agregar las propiedades de la semana")
    lotes = {}                 # lo que esta vez vino vacío no borra lo que ya se sabía. Supabase exige las mismas columnas en cada lote
    for p in props.values():
        p = {k: v for k, v in p.items() if v is not None}
        lotes.setdefault(tuple(sorted(p)), []).append(p)
    for lote in lotes.values():
        codigo, texto = pedir_fn(_rest(conf, "?on_conflict=bien_clave"), conf["clave"], "POST", lote, {"Prefer": "resolution=merge-duplicates,return=minimal"})
        _revisar(codigo, texto, "los datos de las propiedades de la semana")
    codigo, texto = pedir_fn(_api(conf, "venta_semanas?on_conflict=bien_clave,semana"), conf["clave"], "POST", sets, {"Prefer": "resolution=ignore-duplicates,return=minimal"})
    _revisar(codigo, texto, "armar la semana")
    return {"nuevas": len(sets), "error": None}


def guardar_uf(conf, uf, pedir_fn=None) -> None:
    """La UF del día para las tandas automáticas, que comparan la puja con el mínimo fuera de la agenda."""
    if uf and 30_000 < float(uf) < 80_000:
        (pedir_fn or pedir)(_api(conf, "venta_parametros?on_conflict=clave"), conf["clave"], "POST", [{"clave": "uf", "valor": float(uf), "actualizado_en": _ahora()}],
                            {"Prefer": "resolution=merge-duplicates,return=minimal"})


def elegir(conf, bien_clave: str, pedir_fn=None) -> dict:
    """Pasa una propiedad de un set semanal a Mis propiedades, con los datos que ya tiene."""
    q = "?bien_clave=eq." + urllib.parse.quote(bien_clave, safe="")
    codigo, texto = (pedir_fn or pedir)(_rest(conf, q), conf["clave"], "PATCH", {"activa": True, "origen": "diego", "actualizado_en": _ahora()}, {"Prefer": "return=representation"})
    _revisar(codigo, texto, "agregar a Mis propiedades")
    if not json.loads(texto or "[]"):
        raise ErrorVenta("Esa propiedad no está en ninguna semana.")
    return {}


def claves_en_tabla(conf, pedir_fn=None) -> set:
    """bien_clave de las propiedades que están en la tabla de venta. Vacío si Supabase no responde."""
    pedir_fn = pedir_fn or pedir           # se busca al usar, así las pruebas pueden poner un Supabase de mentira
    try:
        return {f["bien_clave"] for f in filas_supabase(conf, pedir_fn)}
    except Exception:
        return set()


def bienes_en_tabla(conf, con, pedir_fn=None) -> list:
    """bien_id locales de las propiedades que están en la tabla, para que Buscar remates diga "En ventas"."""
    pedir_fn = pedir_fn or pedir           # se busca al usar, así las pruebas pueden poner un Supabase de mentira
    claves = sorted(claves_en_tabla(conf, pedir_fn))
    if not claves:
        return []
    marcas = ",".join("?" * len(claves))
    return [r[0] for r in con.execute(f"SELECT id FROM bienes WHERE clave IN ({marcas}) ORDER BY id", claves)]


def buscar(conf, con, hoy, tribunal="", rol="", anio="", direccion="", limite=50, pedir_fn=None) -> dict:
    """Buscador propio de Ventas (Diego, 11 de Diciembre de 2026). Sirve para las propiedades compradas y para proyectar remates
    que todavía no ocurren, así que busca en TODOS los remates, pasados y futuros, de todas las ediciones, sin filtros escondidos.
    Trae la publicación más nueva de cada propiedad (la misma búsqueda del calendario con pasados y sin edición). Pide al menos
    un dato para no traer todo."""
    pedir_fn = pedir_fn or pedir
    if not any((x or "").strip() for x in (tribunal, rol, anio, direccion)):
        return {"total": 0, "mostrados": 0, "resultados": [], "vacio": True}
    r = D.buscar(con, hoy, tribunal, rol, anio, edicion="", pasados=True, limite=limite, direccion=direccion)
    en_tabla = set(bienes_en_tabla(conf, con, pedir_fn))
    salida = []
    for it in r["resultados"]:
        fecha = it.get("fecha_remate")
        salida.append({"remate_id": it["remate_id"], "bien_id": it["bien_id"], "rol": it["rol"], "inmueble": it.get("inmueble"),
                       "tribunal": it["tribunal"], "caratula": it["caratula"], "direccion": it["direccion"],
                       "remate_txt": it["remate_corto"], "fecha_remate": fecha, "futuro": bool(fecha and fecha >= hoy),
                       "minimo": it["minimo"], "en_tabla": it["bien_id"] in en_tabla})
    return {"total": r["total"], "mostrados": len(salida), "resultados": salida, "vacio": False}

