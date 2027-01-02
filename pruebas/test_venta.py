"""Prueba 21. Gestión de venta (11 de Diciembre de 2026). Cálculos de la tabla, cruce con la Tasación Inciti del Mercurio y
lectura y escritura en la tabla venta_propiedades, SIN internet. Supabase se reemplaza por uno de mentira en memoria.
Correr desde D:\\Agendar_Remates con. python -m pruebas.test_venta
Carga en una base temporal la edición del 14 de Octubre del banco, sin Haiku.
"""
import json, sys, tempfile, threading, urllib.parse, urllib.request
from pathlib import Path
RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
from db.crear_base import crear
from db.carga import clave_causa
from motor.procesar_edicion import cargar_edicion
from interfaz import venta as V

FALLAS = []
def revisar(nombre, condicion, detalle=""):
    print(("OK    " if condicion else "FALLA ") + nombre, detalle)
    if not condicion: FALLAS.append(nombre)

# Ninguna prueba sale a internet. Si algo intenta abrir una conexión real, la prueba falla. Solo el servidor local de la prueba
# (127.0.0.1) se abre con la función original.
_URLOPEN = urllib.request.urlopen
SALIDAS = []
def _sin_internet(*a, **k):
    SALIDAS.append(a[0] if a else None)
    raise OSError("La prueba intentó salir a internet")
urllib.request.urlopen = _sin_internet


class SupabaseDeMentira:
    """Imita lo justo de PostgREST (tabla venta_propiedades) y de Storage (tasaciones.csv del Mercurio)."""
    def __init__(self, csv_tasaciones="", falla_tasaciones=False):
        self.filas, self.csv, self.falla = {}, csv_tasaciones, falla_tasaciones
        self.pedidos, self.n = [], 0
        self.principal, self.sem, self.param = None, [], {}        # sets semanales (1 de Enero de 2027)

    def __call__(self, url, clave, metodo="GET", cuerpo=None, cabeceras=None):
        self.pedidos.append((metodo, url, clave))
        u = urllib.parse.urlparse(url)
        q = urllib.parse.parse_qs(u.query)
        if "/storage/v1/object/authenticated/mercurio/estado/tasaciones.csv" in u.path:
            return (500, "caído") if self.falla else (200, self.csv)
        if "/authenticated/mercurio/estado/principal.csv" in u.path:
            return (200, self.principal) if self.principal is not None else (400, "no está")
        if u.path.endswith("/rest/v1/v_venta_semanas"):
            n = {}
            for s in self.sem: n[s["semana"]] = n.get(s["semana"], 0) + 1
            return 200, json.dumps([{"semana": k, "n": v} for k, v in sorted(n.items(), reverse=True)])
        if u.path.endswith("/rest/v1/venta_parametros"):
            self.param[cuerpo[0]["clave"]] = cuerpo[0]["valor"]; return 201, ""
        if u.path.endswith("/rest/v1/venta_semanas"):
            if metodo == "POST":
                for s in cuerpo:
                    assert s["bien_clave"] in self.filas, "la propiedad tiene que existir antes"
                    if not any(x["bien_clave"] == s["bien_clave"] and x["semana"] == s["semana"] for x in self.sem): self.sem.append(dict(s))
                return 201, ""
            if "semana" in q:
                return 200, json.dumps([{"llamado": s["llamado"], "venta_propiedades": self.filas[s["bien_clave"]]} for s in self.sem if "eq." + s["semana"] == q["semana"][0]])
            en = q["bien_clave"][0]
            return 200, json.dumps([s for s in self.sem if '"' + s["bien_clave"] + '"' in en])
        if not u.path.endswith("/rest/v1/venta_propiedades"):
            return 404, "no existe"
        if metodo == "GET":
            act = (q.get("activa") or [None])[0]
            filas = [f for f in self.filas.values() if (act is None or bool(f["activa"]) == (act == "eq.true"))
                     and ("origen" not in q or "eq." + f.get("origen", "diego") == q["origen"][0])]
            return 200, json.dumps(sorted(filas, key=lambda f: f["id"]))
        if metodo == "POST":                         # upsert por bien_clave, solo pisa lo que se manda
            for nueva in cuerpo:
                f = self.filas.get(nueva["bien_clave"])
                if f is not None and "ignore-duplicates" in (cabeceras or {}).get("Prefer", ""):
                    continue
                if f is None:
                    self.n += 1
                    f = {"id": self.n, **{k: None for k in V.FOTO + V.EDITABLES}, "costo_tramitacion": 500_000, "costo_remodelacion": 1_000_000, "activa": True}
                    self.filas[nueva["bien_clave"]] = f
                f.update(nueva)
            return 201, ""
        if metodo == "PATCH":
            clave_bien = q["bien_clave"][0].removeprefix("eq.")
            f = self.filas.get(clave_bien)
            if f is None:
                return 200, "[]"
            f.update(cuerpo)
            return 200, json.dumps([f])
        return 405, "método"


CONF = {"url": "https://agenda.supabase.co", "clave": "sb_publishable_agenda",
        "merc_url": "https://mercurio.supabase.co", "merc_clave": "sb_publishable_mercurio"}

# 1. Cálculos con el ejemplo del bosquejo (calculado a mano).
fila = {"deuda_agua": 320_000, "deuda_gas": 0, "deuda_luz": 85_000, "deuda_contribuciones": 1_200_000, "deuda_derechos_aseo": 0,
        "puja_maxima": 60_000_000, "costo_tramitacion": 500_000, "costo_remodelacion": 4_000_000,
        "tasacion_propiteq": 88_000_000, "precio_venta": 89_000_000, "margen_objetivo": 20_000_000}
c = V.calcular(fila, 92_400_000)
revisar("costos máximos suman deudas, tramitaciones, remodelación y puja", c["costos_maximos"] == 66_105_000, c["costos_maximos"])
revisar("promedio de Inciti y Propiteq", c["promedio_tasaciones"] == 90_200_000 and c["n_tasaciones"] == 2)
revisar("delta esperable es venta menos costos máximos", c["delta"] == 22_895_000)
revisar("% de retorno es delta sobre costos máximos", c["retorno_pct"] == 34.6, c["retorno_pct"])
revisar("puja sugerida es venta menos margen menos costos sin la puja", c["puja_sugerida"] == 62_895_000, c["puja_sugerida"])

# 2. Promedio con una sola tasación, y sin ninguna, sin error.
revisar("promedio solo con Inciti", V.calcular({}, 61_300_000)["promedio_tasaciones"] == 61_300_000)
revisar("promedio solo con Propiteq", V.calcular({"tasacion_propiteq": 47_500_000})["promedio_tasaciones"] == 47_500_000)
revisar("promedio sin tasaciones queda vacío", V.calcular({})["promedio_tasaciones"] is None and V.calcular({})["n_tasaciones"] == 0)
revisar("% de retorno sin costos no divide por cero", V.calcular({"precio_venta": 50_000_000, "margen_objetivo": 50_000_000})["retorno_pct"] is None)
revisar("sin precio de venta no hay delta ni puja sugerida",
        V.calcular({"margen_objetivo": 5})["delta"] is None and V.calcular({"margen_objetivo": 5})["puja_sugerida"] is None)

# 3. Lo que escribe Diego en una celda.
revisar("monto con signo y puntos", V.entero("$20.000.000") == 20_000_000)
revisar("celda vacía es None", V.entero("  ") is None and V.entero(None) is None)
for malo in ("-5", "abc", "12a", -5, True):
    try:
        V.entero(malo); revisar(f"rechaza {malo!r}", False)
    except V.ErrorVenta:
        revisar(f"rechaza {malo!r}", True)

# 4. La llave del Mercurio (tribunal tal cual) calza con la de la agenda (tribunal normalizado).
revisar("llave del Mercurio normalizada igual que causas.clave",
        V.llave_mercurio("1180-2024|3° JUZGADO CIVIL DE SANTIAGO") == clave_causa("1180", "2024", "3° Juzgado Civil de Santiago"))
revisar("causa sin tribunal no se cruza", V.llave_mercurio("1180-2024") is None)

# 5. La tasación más reciente de cada causa. Si la más reciente no tiene valor, queda su texto.
CSV = ("fecha,hora,causa,rol_avaluo,comuna_code,comuna,direccion_sii,coordenadas,tipo,m2_util,m2_total,valor_uf,valor_clp,uf_usada,pdf_url,como,resultado,cobrada\n"
       "2026-12-02,07:10:00,1180-2024|3° JUZGADO CIVIL DE SANTIAGO,,,,,,,,,1500,60000000,40000,https://x/viejo.pdf,,,\n"
       "2026-12-05,07:10:00,1180-2024|3° JUZGADO CIVIL DE SANTIAGO,,,,,,,,,1532.5,61300000,40000,https://x/nuevo.pdf,,,\n"
       "2026-12-05,07:11:00,9032-2023|24° Juzgado Civil de Santiago,,,,,,,,,,,,,,Tasación no encontrada,\n")
T = V.leer_tasaciones(CSV)
k1180 = clave_causa("1180", "2024", "3° Juzgado Civil de Santiago")
revisar("toma la tasación más reciente", T[k1180]["clp"] == 61_300_000 and T[k1180]["pdf"] == "https://x/nuevo.pdf")
revisar("sin valor muestra el texto del Mercurio", T[clave_causa("9032", "2023", "24° Juzgado Civil de Santiago")]["texto"] == "Tasación no encontrada")

# 6. Lectura de tasaciones. Error con aviso y sin config.
V.olvidar_tasaciones()
datos, err = V.tasaciones({**CONF, "merc_clave": ""}, SupabaseDeMentira(CSV))
revisar("sin clave del Mercurio avisa y no se cae", datos == {} and "MERCURIO_SUPABASE_KEY" in err)
V.olvidar_tasaciones()
datos, err = V.tasaciones(CONF, SupabaseDeMentira(CSV, falla_tasaciones=True))
revisar("si el Mercurio no responde avisa y no se cae", datos == {} and "No se pudo leer" in err)
V.olvidar_tasaciones()
sb_cache = SupabaseDeMentira(CSV)
V.tasaciones(CONF, sb_cache, ahora=1000); V.tasaciones(CONF, sb_cache, ahora=1100)
revisar("tasaciones se bajan una vez cada 10 minutos", len(sb_cache.pedidos) == 1)
revisar("tasaciones se leen con la clave del Mercurio", sb_cache.pedidos[0][2] == "sb_publishable_mercurio")
V.olvidar_tasaciones()

# 7. Agregar, editar, quitar y volver a agregar con una propiedad real del banco del 14 de Octubre.
tmp = tempfile.TemporaryDirectory()
con = crear(Path(tmp.name) / "venta.db")
cargar_edicion(con, "2026-10-14", "x", RAIZ / "banco_pruebas" / "2026-10-14")
rem = con.execute("SELECT r.id, b.clave, c.clave FROM remates r JOIN bienes b ON b.id = r.bien_id JOIN causas c ON c.id = b.causa_id "
                  "JOIN avisos a ON a.id = r.aviso_id WHERE r.direccion IS NOT NULL AND r.minimo_monto IS NOT NULL ORDER BY r.id LIMIT 1").fetchone()
revisar("hay una propiedad del banco para probar", rem is not None)
remate_id, bien_clave, causa_clave = rem
sb = SupabaseDeMentira("fecha,hora,causa,valor_clp,valor_uf,pdf_url,resultado\n2026-12-05,07:00:00,"
                       + causa_clave.split("|")[0] + "|" + causa_clave.split("|")[1].upper() + ",50000000,1250,https://x/a.pdf,\n")
V.agregar(CONF, con, remate_id, sb)
f = sb.filas[bien_clave]
revisar("agregar guarda la foto de la propiedad", f["causa_clave"] == causa_clave and f["direccion"] and f["minimo_monto"])
revisar("tramitaciones nace en 500.000 y remodelación en 1.000.000", f["costo_tramitacion"] == 500_000 and f["costo_remodelacion"] == 1_000_000)
revisar("agregar escribe con la clave de la agenda", sb.pedidos[-1][2] == "sb_publishable_agenda")
V.editar(CONF, bien_clave, "precio_venta", "$80.000.000", sb)
V.editar(CONF, bien_clave, "puja_maxima", "60000000", sb)
V.editar(CONF, bien_clave, "costo_tramitacion", "", sb)
revisar("editar guarda el monto como número", f["precio_venta"] == 80_000_000 and f["puja_maxima"] == 60_000_000)
revisar("tramitaciones vacía vuelve a 500.000", f["costo_tramitacion"] == 500_000)
try:
    V.editar(CONF, bien_clave, "activa", "1", sb); revisar("no deja escribir una columna que no es de Diego", False)
except V.ErrorVenta:
    revisar("no deja escribir una columna que no es de Diego", True)
try:
    V.editar(CONF, "no-existe", "precio_venta", "1", sb); revisar("avisa si la propiedad ya no está", False)
except V.ErrorVenta:
    revisar("avisa si la propiedad ya no está", True)
L = V.listar(CONF, con, sb)
r = L["filas"][0]
revisar("la tabla trae la fila con la Tasación Inciti cruzada por la causa", len(L["filas"]) == 1 and r["inciti"]["clp"] == 50_000_000)
revisar("la tabla calcula con lo guardado", r["costos_maximos"] == 61_500_000 and r["delta"] == 18_500_000 and r["promedio_tasaciones"] == 50_000_000)
revisar("la tabla trae la fecha del remate para la UF", bool(r["fecha_remate"]))
revisar("la tabla trae las costas del mínimo", "minimo_costas_clp" in r)
V.quitar(CONF, bien_clave, sb)
revisar("quitar no borra, deja la fila inactiva", f["activa"] is False and bien_clave in sb.filas)
revisar("una fila quitada no sale en la tabla", V.listar(CONF, con, sb)["filas"] == [])
# 23 de Diciembre (auditoría). Copia diaria de Ventas en el PC, con las quitadas también.
import tempfile as _tf
_car = Path(_tf.mkdtemp()) / "respaldos"
_vac = V.copiar(CONF, _car, "2026-12-22", lambda *a, **k: (200, "[]"))
_c1, _c2 = V.copiar(CONF, _car, "2026-12-23", sb), V.copiar(CONF, _car, "2026-12-23", sb)
revisar("copia de Ventas. guarda también lo quitado, una vez al día, y no guarda una respuesta vacía",
        _vac is None and _c2 is None and [f["activa"] for f in json.loads(_c1.read_text(encoding="utf-8"))] == [False], str(_c1.read_text(encoding="utf-8")))
for _k in range(1, 32): V.copiar(CONF, _car, f"2027-01-{_k:02d}", sb)
revisar("copia de Ventas. quedan 30", len(list(_car.glob("ventas_*.json"))) == 30)
revisar("nunca se pide borrar a Supabase", all(m != "DELETE" for m, _, _ in sb.pedidos))
V.agregar(CONF, con, remate_id, sb)
revisar("volver a agregar recupera los montos escritos", f["activa"] is True and f["precio_venta"] == 80_000_000)
revisar("Buscar remates sabe qué propiedades están en la tabla", V.claves_en_tabla(CONF, sb) == {bien_clave}
        and V.bienes_en_tabla(CONF, con, sb) == [con.execute("SELECT id FROM bienes WHERE clave = ?", (bien_clave,)).fetchone()[0]])
# Buscador propio de Ventas. Remates pasados y futuros, sin filtros escondidos, marca lo que ya está en la tabla.
rol_num, anio_num = causa_clave.split("|")[0].split("-")
revisar("buscador de Ventas sin datos no trae nada", V.buscar(CONF, con, "2026-10-14", pedir_fn=sb)["vacio"] is True)
b_pas = V.buscar(CONF, con, "2027-06-01", rol=rol_num, anio=anio_num, pedir_fn=sb)
b_fut = V.buscar(CONF, con, "2026-01-01", rol=rol_num, anio=anio_num, pedir_fn=sb)
ids_bien = [x["bien_id"] for x in b_pas["resultados"]]
bien_id = con.execute("SELECT id FROM bienes WHERE clave = ?", (bien_clave,)).fetchone()[0]
revisar("buscador de Ventas trae remates que ya pasaron", bien_id in ids_bien and not [x for x in b_pas["resultados"] if x["bien_id"] == bien_id][0]["futuro"])
revisar("buscador de Ventas trae remates que vienen, para proyectar", [x for x in b_fut["resultados"] if x["bien_id"] == bien_id][0]["futuro"] is True)
revisar("buscador de Ventas marca lo que ya está en la tabla", [x for x in b_pas["resultados"] if x["bien_id"] == bien_id][0]["en_tabla"] is True)
from interfaz import datos as D_
_todos = D_.buscar(con, "2027-06-01", direccion="a", pasados=True)["total"]
revisar("buscador de Ventas no esconde los remates que ya pasaron (el del calendario sí)",
        V.buscar(CONF, con, "2027-06-01", direccion="a", pedir_fn=sb)["total"] == _todos > 0
        and D_.buscar(con, "2027-06-01", direccion="a")["total"] == 0, _todos)
revisar("la tabla trae el rol completo con su letra", V.listar(CONF, con, sb)["filas"][0]["rol_txt"].endswith("-" + causa_clave.split("|")[0]))
try:
    V.agregar({"url": "", "clave": ""}, con, remate_id, sb); revisar("sin config.py avisa", False)
except V.ErrorVenta:
    revisar("sin config.py avisa", True)
con.close()

# 8. El servidor local de la agenda con el Supabase de mentira.
import urllib.error
from interfaz import servidor as S
V.pedir, V.leer_config = sb, (lambda *a, **k: CONF)
V.olvidar_tasaciones()
srv = S.servidor(Path(tmp.name) / "venta.db", 0)          # puerto libre que elige el sistema
threading.Thread(target=srv.serve_forever, daemon=True).start()
def llamar(ruta, cuerpo=None):
    req = urllib.request.Request(f"http://127.0.0.1:{srv.server_address[1]}" + ruta, data=json.dumps(cuerpo).encode() if cuerpo is not None else None,
                                 headers={"Content-Type": "application/json"}, method="POST" if cuerpo is not None else "GET")
    try:
        with _URLOPEN(req, timeout=20) as r:
            return r.status, json.loads(r.read())
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read())
c1, j1 = llamar("/api/venta")
revisar("servidor. entrega la tabla de venta", c1 == 200 and len(j1["filas"]) == 1 and j1["filas"][0]["bien_clave"] == bien_clave)
c2, _ = llamar("/api/venta/editar", {"bien_clave": bien_clave, "campo": "precio_venta", "valor": "$90.000.000"})
revisar("servidor. guarda una celda", c2 == 200 and llamar("/api/venta")[1]["filas"][0]["precio_venta"] == 90_000_000)
c3, j3 = llamar("/api/venta/editar", {"bien_clave": bien_clave, "campo": "precio_venta", "valor": "noventa"})
revisar("servidor. un monto mal escrito vuelve con su mensaje", c3 == 400 and j3["error"] == "Monto no válido (noventa). Escribe solo números.")
c4, j4 = llamar(f"/api/venta/buscar?rol={rol_num}&anio={anio_num}")
revisar("servidor. buscador de Ventas con remates pasados y lo que ya está en la tabla",
        c4 == 200 and any(x["bien_id"] == bien_id and x["en_tabla"] and not x["futuro"] for x in j4["resultados"]))
c5, _ = llamar("/api/venta/agregar", {"remate_id": remate_id})
revisar("servidor. agrega desde el buscador", c5 == 200)
c6, _ = llamar("/api/venta/quitar", {"bien_clave": bien_clave})
revisar("servidor. quita de la tabla", c6 == 200 and llamar("/api/venta")[1]["filas"] == [])
c7, j7 = llamar("/api/venta/historial")
revisar("servidor. lo quitado queda en el historial con la hora", c7 == 200 and len(j7["filas"]) == 1 and j7["filas"][0]["bien_clave"] == bien_clave
        and j7["filas"][0]["quitada_en"])
c8, _ = llamar("/api/venta/restaurar", {"bien_clave": bien_clave})
revisar("servidor. vuelve a la tabla desde el historial", c8 == 200 and len(llamar("/api/venta")[1]["filas"]) == 1 and llamar("/api/venta/historial")[1]["filas"] == [])
srv.shutdown(); srv.server_close()

# 9. La página. Cabecera nueva, engranaje, botón Ventas, tabla con las columnas en el orden de Diego y botón en el buscador.
import re
html = (RAIZ / "interfaz" / "agenda.html").read_text(encoding="utf-8")
cen = html[html.index("function renderCentro("):html.index("function icoVV(")]
cab = html[html.index("function cabeceraHTML("):html.index("function minimoV(")]
revisar("página. la leyenda y la fecha de hoy ya no están en la cabecera",
        'class="ley"' not in html and "Ventana del vale vista" not in html and "hoy_txt" not in cen and "let h=cabeceraHTML();" in cen)
revisar("página. letra, tema y Actualizar ahora solo dentro del engranaje",
        all(html.count(f'data-acc="{x}"') == 1 and f'data-acc="{x}"' in cab for x in ("letraMenos", "letraBase", "letraMas", "tema", "nubeAct"))
        and 'data-acc="conf"' in cab and '${UI.conf?`<div class="pop"' in cab)
revisar("página. el engranaje se cierra con un clic fuera", "if(UI.conf&&!e.target.closest('.eng-env')){UI.conf=false;renderCentro();}" in html)
revisar("página. botón Ventas con la casita y el signo peso", '<button class="modo-b casita" data-acc="venta"' in cab and "${CASITA(34)}<span>Ventas</span>" in cab
        and ">$</text></svg>`;" in html)
m = re.search(r"const COLS_V=\[(.*?)\];\n", html)
cols = re.findall(r"\['(\w+)','([^']+)'(,1)?\]", m.group(1)) if m else []
ORDEN = ["minimo", "deuda_agua", "deuda_gas", "deuda_luz", "deuda_contribuciones", "deuda_derechos_aseo", "puja_maxima",
         "costo_tramitacion", "costo_remodelacion", "costos_maximos", "inciti", "tasacion_propiteq", "promedio_tasaciones",
         "precio_venta", "delta", "retorno_pct", "margen_objetivo"]
revisar("página. las 17 columnas después de la dirección van en el orden de Diego", [c[0] for c in cols] == ORDEN, [c[0] for c in cols])
revisar("página. llevan cajita justo las columnas que escribe Diego", {c[0] for c in cols if c[2]} == set(V.EDITABLES))
g = re.search(r"const GRUPOS_V=\[(.*?)\];", html)
revisar("página. los grupos de colores suman las 17 columnas", bool(g) and sum(int(x) for x in re.findall(r"',(\d+),'#", g.group(1))) == 17)
revisar("página. la dirección va primero, con el tribunal y el rol en líneas separadas",
        """<div class="d1">${E(f.direccion||'Sin dirección')}${botonCopiarV(f.direccion)}</div><div class="d2"><span>${E(f.tribunal||'Sin tribunal')}</span><span class="rolv">${E(f.rol_txt)}</span></div>${vecesV(f)}${pieSemV(f)}</td>""" in html
        and ".tv .d2{display:inline-flex;flex-direction:column;gap:2px}" in html)
revisar("página. resumen arriba con propiedades, costos máximos y delta", "<small>Propiedades</small>" in html and "<small>Costos máximos sumados</small>" in html
        and "<small>Delta esperable sumado" in html)
revisar("página. la puja sugerida va bajo el margen", "Puja sugerida <b>${f.puja_sugerida==null?'—':fmtSig(f.puja_sugerida)}</b>" in html)
revisar("página. el promedio avisa cuando hay una sola tasación", """f.n_tasaciones===1?'<div class="nota-v">con 1 tasación</div>'""" in html)
_tar = html[html.index("function tarjetaRes("):html.index("function renderRes(")]
revisar("página. el buscador del calendario no tiene nada de Ventas", "venta" not in _tar.lower() and "ventaBtn" not in html)
_vb = html[html.index("function ventaBusHTML("):html.index("async function ventaBuscar(")]
revisar("página. Ventas tiene su propio buscador con tribunal, rol, año y dirección",
        all(f'data-vbus="{n}"' in html for n in ("trib",)) and "${c('rol','Rol'" in _vb and "${c('anio','Año'" in _vb and "${c('dir','Dirección o comuna'" in _vb
        and 'data-acc="ventaAgregar"' in _vb and "'/api/venta/buscar?'" in html and "'/api/venta/agregar'" in html)
revisar("página. el buscador de Ventas dice si el remate ya pasó o viene", "x.futuro?'Remate futuro':'Remate pasado'" in _vb)
revisar("página. en Ventas no se ve la lupa del calendario ni la fila de El Mercurio del engranaje",
        "document.querySelector('.riel').hidden=UI.modo==='venta';" in html and ".riel[hidden]{display:none}" in html
        and "${v?'':`<div class=\"pop-f\"><span>El Mercurio</span>" in cab and "if(UI.modo==='venta')UI.panel=null;" in html)
revisar("página. guardar una celda y no redibujar la tabla mientras se escribe",
        "if(t.dataset.venta){await ventaEditar(t);return;}" in html and "&&UI.modo!=='venta')cargar();" in html)
revisar("página. la tabla de venta no muestra el calendario ni la columna de causas",
        "if(UI.modo==='venta'){document.getElementById('centro').innerHTML=h+ventaHTML();return;}" in cen
        and "document.getElementById('izq').hidden=UI.modo==='venta';" in html and ".izq[hidden],.riel[hidden]{display:none}" in html)


mv = html[html.index("function minimoV("):html.index("function falta(")]
cv = html[html.index("function celdaV("):html.index("function ventaHTML(")]
revisar("página. el calendario tiene su propio botón al lado de Ventas y ya no hay Volver al calendario",
        'data-acc="modoCal" aria-pressed="${!v}"' in cab and "${CALEND(34)}<span>Calendario</span>" in cab and "Volver al calendario" not in html
        and "else if(a==='modoCal'){if(UI.modo==='venta'){UI.modo=null;" in html)
revisar("página. Puja máxima destacada", "const DEST_V=['puja_maxima'];" in html and ".cv.dest{" in html and ".tv th.dest{" in html
        and "${DEST_V.includes(k)?' dest':''}" in cv)
revisar("página. aviso rojo cuando falta un dato", "function falta(x){return `<span class=\"falta\">¡Falta ${x}!</span>`;}" in html
        and "k==='delta'&&v==null?falta(sinV?'precio de venta':'puja máxima')" in cv and "falta(fv?'precio de venta':'margen')" in cv
        and "falta('puja máxima')" in cv and "falta('una tasación')" in cv)
revisar("página. mínimo en UF primero en pesos con la UF del día del remate y ley de bancos",
        "(ley de bancos)" in mv and "UF.tabla[r]" in mv and "fmtCLP(Math.ceil(f.minimo_monto*v)+co)}<div class=\"lb\">(ley de bancos)</div>" in mv)

# 10. Celda de Inciti con la propiedad que tasó y el motivo cuando no hay valor (11 de Diciembre). Filas con el formato real del
# archivo del Mercurio (dos copiadas de tasaciones.csv del 11 de Diciembre) más una de falla inventada para C-1334-2025.
CSV_REAL = ("fecha,hora,causa,rol_avaluo,comuna_code,comuna,direccion_sii,coordenadas,tipo,m2_util,m2_total,valor_uf,valor_clp,uf_usada,pdf_url,como,resultado,cobrada\n"
            '2026-12-11,05:06:04,652-2026|1° Juzgado Civil de Viña del Mar,2999-6,14601,Melipilla,CIRCUNVALACION 1761 BL 823 302,"{""type"": ""Point""}",departamento,58,0,,,,,por rol impreso,sin_comparables,no\n'
            '2026-12-11,05:06:36,1334-2025|3° Juzgado Civil de Santiago,738-21,14202,Lampa,PJE LAS VERTIENTES 2301,"{""type"": ""Point""}",casa,65,194,2657.23,110322976,41517.96,https://storage.googleapis.com/x.pdf,por dirección,tasada,si\n'
            '2026-12-12,05:06:00,1334-2025|3° Juzgado Civil de Santiago,,,,,,,,,,,,,,falla,no\n')
TR = V.leer_tasaciones(CSV_REAL)
t1334 = TR[clave_causa("1334", "2025", "3° Juzgado Civil de Santiago")]
revisar("Inciti. trae la dirección y el rol que tasó según el SII", t1334["dir_sii"] == "PJE LAS VERTIENTES 2301" and t1334["rol_sii"] == "738-21" and t1334["comuna"] == "Lampa")
revisar("Inciti. una falla posterior no tapa la tasación buena, igual que el Mercurio", t1334["clp"] == 110_322_976)
revisar("Inciti. sin ventas parecidas se dice en palabras", TR[clave_causa("652", "2026", "1° Juzgado Civil de Viña del Mar")]["texto"] == "Inciti no encontró ventas parecidas para tasar")
revisar("Inciti. una falla sola se dice en palabras", V.leer_tasaciones(CSV_REAL.split("\n")[0] + "\n" + CSV_REAL.split("\n")[3] + "\n")[clave_causa("1334", "2025", "3° Juzgado Civil de Santiago")]["texto"] == "Falló la tasación del Mercurio ese día")
revisar("Inciti. C-21399-2023 no recibe la tasación de C-1334-2025 aunque la calle se parezca", clave_causa("21399", "2023", "15° Juzgado Civil de Santiago") not in TR)
ci = html[html.index("if(k==='inciti'){"):html.index("if(k==='promedio_tasaciones')")]
revisar("página. la celda de Inciti muestra la propiedad que tasó", "Tasó ${E(t.dir_sii)}" in ci and "Rol SII ${E(t.rol_sii)}" in ci and ci.count("${sii}") == 2)
revisar("página. sin tasación dice por qué, y no confunde un error de lectura con no tasada",
        "'El Mercurio no ha tasado esta causa'" in ci and "VENTA.err_tas?'Sin dato, no se pudo leer el archivo del Mercurio'" in ci)

# 11. Historial de la tabla de venta (11 de Diciembre). Nada se borra.
sbh = SupabaseDeMentira()
con2 = crear(Path(tmp.name) / "venta2.db"); cargar_edicion(con2, "2026-10-14", "x", RAIZ / "banco_pruebas" / "2026-10-14")
V.agregar(CONF, con2, remate_id, sbh); V.editar(CONF, bien_clave, "precio_venta", "70000000", sbh); V.quitar(CONF, bien_clave, sbh)
Hh = V.historial(CONF, con2, sbh)["filas"]
revisar("historial. lo quitado aparece con su hora, su rol y sus montos", len(Hh) == 1 and Hh[0]["quitada_en"] and Hh[0]["precio_venta"] == 70_000_000
        and Hh[0]["rol_txt"].startswith("C-"))
V.restaurar(CONF, bien_clave, sbh)
revisar("historial. volver a la tabla recupera la fila con sus montos", V.historial(CONF, con2, sbh)["filas"] == []
        and V.listar(CONF, con2, sbh)["filas"][0]["precio_venta"] == 70_000_000)
try:
    V.restaurar(CONF, "no-existe", sbh); revisar("historial. avisa si la propiedad no está", False)
except V.ErrorVenta:
    revisar("historial. avisa si la propiedad no está", True)
revisar("historial. nunca se pide borrar a Supabase", all(m != "DELETE" for m, _, _ in sbh.pedidos))
con2.close()
revisar("página. columna Derechos de aseo", "['deuda_derechos_aseo','Derechos de aseo',1]" in html and "Derechos de agua" not in html)
revisar("página. sin la X en la fila, se elimina con clic derecho en la dirección",
        "quitarv" not in html and "document.addEventListener('contextmenu',e=>{const td=e.target.closest('td.dir[data-bien]');if(!td||UI.modo!=='venta')return;e.preventDefault();" in html
        and ">Eliminar gestión de venta de esta propiedad</button>" in html and 'data-acc="ventaQuitar"' in html[html.index("function menuV("):])
revisar("página. botón Historial con Volver a la tabla", 'data-acc="ventaHist"' in html and 'data-acc="ventaRestaurar"' in html and "'/api/venta/historial'" in html
        and "'/api/venta/restaurar'" in html and "if(!iso)return 'Sin fecha';" in html)
revisar("página. la tabla cabe en el ancho, sin desplazamiento horizontal",
        ".tv{table-layout:fixed;width:100%;min-width:0;" in html and ".marco-v{overflow-x:visible}" in html and ".cv{width:100%;min-width:0;" in html
        and html.rindex(".cv{width:100%") > html.index(".cv{width:124px") and "<colgroup>" in html)

# 12. Rol de avalúo, TGR, derechos de aseo, sin título, resumen chico, títulos centrados y letra más grande (11 de Diciembre, noche).
revisar("rol. lee el rol de avalúo impreso en el aviso", V.rol_avaluo_aviso(["... Rol de Avalúo N° 738-21 de la comuna de Lampa ..."]) == "738-21"
        and V.rol_avaluo_aviso(["rol de avaluo fiscal: 05200-095"]) == "5200-95")
revisar("rol. con dos roles distintos en los avisos no elige ninguno", V.rol_avaluo_aviso(["Rol de avalúo 1-2", "rol de avalúo 3-4"]) is None)
revisar("rol. manda el del SII y avisa si el aviso dice otro", V.rol_avaluo("738-21", "738-22") == {"rol": "738-21", "fuente": "SII", "aviso_dice": "738-22"}
        and V.rol_avaluo("738-21", "738-21")["aviso_dice"] is None)
revisar("rol. sin SII usa el del aviso, y sin ninguno no hay rol", V.rol_avaluo(None, "66-90") == {"rol": "66-90", "fuente": "aviso", "aviso_dice": None}
        and V.rol_avaluo(None, None) is None)
sbr = SupabaseDeMentira(CSV_REAL.replace("1334-2025|3° Juzgado Civil de Santiago", causa_clave.split("|")[0] + "|" + causa_clave.split("|")[1].upper()))
con3 = crear(Path(tmp.name) / "venta3.db"); cargar_edicion(con3, "2026-10-14", "x", RAIZ / "banco_pruebas" / "2026-10-14")
V.olvidar_tasaciones(); V.agregar(CONF, con3, remate_id, sbr)
f3 = V.listar(CONF, con3, sbr)["filas"][0]; V.olvidar_tasaciones(); con3.close()
revisar("rol. la tabla trae el rol del SII de la tasación y la comuna", f3["rol_avaluo"] and f3["rol_avaluo"]["rol"] == "738-21" and f3["rol_avaluo"]["fuente"] == "SII"
        and f3["comuna"])
ex = html[html.index("function extraV("):html.index("function celdaV(")]
revisar("página. enlace a la TGR en el título de Deuda contribuciones",
        "const LINK_V={deuda_contribuciones:'https://tgr.gob.cl/tramites-tgr/certificado-de-deuda-de-contribuciones/'};" in html and '<a href="${LINK_V[k]}" target="_blank" rel="noopener"' in html[html.index("cab2=COLS_V"):html.index("cab2=COLS_V")+400])
revisar("página. derechos de aseo busca en Google la municipalidad de la comuna",
        "https://www.google.com/search?q=${encodeURIComponent('derechos de aseo municipalidad '+f.comuna)}" in ex and "k==='deuda_derechos_aseo'" in ex)
revisar("página. el rol va sobre la cajita de contribuciones con su fuente", "k==='deuda_contribuciones'" in ex and "Rol ${E(r.rol)}" in ex and '<span class="extra-v gris">Rol sin dato</span>' in ex
        and "${extraV(f,k)}${inp}" in html)
revisar("página. sin el título Gestión de venta ni su explicación", "Gestión de venta</h2>" not in html and "Lo que va en cajitas lo escribes tú" not in html)
revisar("página. títulos de columna centrados, resumen chico y letra más grande",
        ".venta .tv th{font-size:12.5px;text-align:center;vertical-align:middle;" in html and ".venta .resumen{display:flex;" in html
        and ".venta .tv{font-size:14px}" in html and html.rindex(".venta .tv{font-size:14px}") > html.index(".tv{table-layout:fixed"))


# 13. Pedidos de Diego del 11 de Diciembre en la noche. Columna de aseo con su nombre, remodelación base, puja sugerida cuando
# falta la máxima, la misma cuenta en la página y en Python, formato al escribir, comuna bajo el rol, San Bernardo y portales de pago.
import random, shutil, subprocess
fuente_py = (RAIZ / "interfaz" / "venta.py").read_text(encoding="utf-8")
revisar("aseo. la columna se llama deuda_derechos_aseo en Python y en la página", "deuda_derechos_aseo" in V.DEUDAS
        and "derechos_agua" not in fuente_py and "derechos_agua" not in html)
sbd = SupabaseDeMentira(); con4 = crear(Path(tmp.name) / "venta4.db"); cargar_edicion(con4, "2026-10-14", "x", RAIZ / "banco_pruebas" / "2026-10-14")
V.agregar(CONF, con4, remate_id, sbd); V.editar(CONF, bien_clave, "costo_remodelacion", "3.000.000", sbd)
V.editar(CONF, bien_clave, "costo_remodelacion", "", sbd)
revisar("remodelación vacía vuelve a 1.000.000", sbd.filas[bien_clave]["costo_remodelacion"] == 1_000_000 and V.REMODELACION_POR_DEFECTO == 1_000_000)
revisar("portales. la tabla trae los portales de la comuna", "portales" in V.listar(CONF, con4, sbd)["filas"][0])
con4.close()

# 9. Margen lleno y puja máxima vacía. Antes daba 10.807% porque los costos no traían puja. Calculado a mano.
c9 = V.calcular({"precio_venta": 60_000_000, "margen_objetivo": 10_000_000, "costo_tramitacion": 500_000})
revisar("sin puja máxima usa la puja sugerida", c9["puja_sugerida"] == 49_500_000 and c9["puja_usada"] == 49_500_000 and c9["puja_fuente"] == "sugerida")
revisar("con la puja sugerida el delta es justo el margen", c9["costos_maximos"] == 50_000_000 and c9["delta"] == 10_000_000 and c9["retorno_pct"] == 20.0, c9)
c9b = V.calcular({"precio_venta": 60_000_000, "margen_objetivo": 10_000_000, "costo_tramitacion": 500_000, "puja_maxima": 40_000_000})
revisar("con puja máxima escrita manda la máxima", c9b["puja_usada"] == 40_000_000 and c9b["puja_fuente"] == "maxima" and c9b["delta"] == 19_500_000)
c9c = V.calcular({"precio_venta": 60_000_000, "margen_objetivo": 70_000_000, "costo_tramitacion": 500_000})
revisar("si el margen no deja puja no inventa delta ni %", c9c["puja_usada"] is None and c9c["delta"] is None and c9c["retorno_pct"] is None)
# 1 de Enero de 2027 (Diego). Margen vacío son 20 millones y precio vacío es el promedio de tasaciones menos 15 millones.
c9d = V.calcular({"precio_venta": 60_000_000, "costo_tramitacion": 500_000})
revisar("por defecto. margen vacío son 20 millones", c9d["margen_auto"] and c9d["puja_sugerida"] == 39_500_000 and c9d["delta"] == 20_000_000, c9d)
c9e = V.calcular({"tasacion_propiteq": 99_000_000, "costo_tramitacion": 500_000, "costo_remodelacion": 1_000_000}, 112_580_603)
revisar("por defecto. precio de venta es el promedio menos 15 millones", c9e["venta_auto"] and c9e["venta_usada"] == 90_790_302 and c9e["puja_sugerida"] == 69_290_302, c9e)
c9f = V.calcular({"tasacion_propiteq": 12_000_000})
revisar("por defecto. una tasación menor que 15 millones no inventa un precio", c9f["venta_usada"] is None and c9f["delta"] is None)
_au = {"auto": {"deuda_agua": {"valor": 100_000}, "tasacion_propiteq": {"valor": 80_000_000}}}
revisar("automático. se usa si Diego no escribió nada", V.calcular(_au)["costos_sin_puja"] == 100_000 and V.calcular(_au)["promedio_tasaciones"] == 80_000_000)
revisar("automático. lo que escribe Diego manda, también un cero", V.calcular({**_au, "deuda_agua": 0, "tasacion_propiteq": 90_000_000})["costos_sin_puja"] == 0
        and V.calcular({**_au, "tasacion_propiteq": 90_000_000})["promedio_tasaciones"] == 90_000_000)

# 8. La página calcula al instante con calcV(). Debe dar exactamente lo mismo que calcular() en miles de filas al azar.
nodo = shutil.which("node")
if not nodo:
    print("AVISO sin node en esta máquina, se salta la comparación de calcV con calcular")
else:
    js = html[html.index("const COSTOS_V="):html.index("/* Lo escrito en una cajita")] + html[html.index("function numV("):html.index("/* Formato mientras se escribe")]
    azar = random.Random(11122026)
    def monto(p_vacio=0.3, tope=200_000_000):
        return None if azar.random() < p_vacio else azar.choice([0, azar.randint(1, tope), azar.randint(1, 999) * 1000])
    casos = []
    for _ in range(3000):
        fila = {k: monto() for k in V.COSTOS}
        fila.update(puja_maxima=monto(0.5), precio_venta=monto(0.2, 400_000_000), margen_objetivo=monto(0.4, 100_000_000),
                    tasacion_propiteq=monto(0.5, 300_000_000), auto={k: {"valor": monto(0.3, 90_000_000)} for k in V.DEUDAS + ["tasacion_propiteq"] if azar.random() < 0.4})
        casos.append({"fila": fila, "inciti": monto(0.4, 300_000_000)})
    prog = js + "\nconst C=JSON.parse(require('fs').readFileSync(0,'utf8'));console.log(JSON.stringify({calc:C.casos.map(c=>calcV(Object.assign({},c.fila,{inciti:c.inciti==null?null:{clp:c.inciti}}))),num:C.textos.map(numV)}));"
    textos = ["$1.234.567", "1234567", "", " 500.000 ", "$0", "20.000.000"]
    sal = subprocess.run([nodo, "-e", prog], input=json.dumps({"casos": casos, "textos": textos}), capture_output=True, text=True, timeout=60)
    if sal.returncode != 0:
        revisar("calcV de la página corre en node", False, sal.stderr[:300])
    else:
        r_js = json.loads(sal.stdout)
        distintos = [i for i, c in enumerate(casos) if V.calcular(c["fila"], c["inciti"]) != r_js["calc"][i]]
        revisar("calcV de la página da lo mismo que calcular() en 3.000 filas al azar", not distintos,
                distintos[:3] and (casos[distintos[0]], V.calcular(casos[distintos[0]]["fila"], casos[distintos[0]]["inciti"]), r_js["calc"][distintos[0]]))
        revisar("numV de la página lee los montos igual que entero()", r_js["num"] == [V.entero(t) for t in textos], r_js["num"])

pv = html[html.index("async function ventaEditar("):html.index("function pintarV(")]
revisar("página. el formato $ y puntos se pone mientras se escribe", "if(t.dataset.venta){formatoVivo(t);return;}" in html and "t.value=fmtCLP(n)" in html)
revisar("página. al editar se recalcula y se dibuja antes de esperar a Supabase",
        pv.index("Object.assign(f,calcV(f))") < pv.index("pintarV(x,sig)") < pv.index("await api('/api/venta/editar'"))
revisar("página. remodelación y tramitaciones con su valor base", "const POR_DEFECTO_V={costo_tramitacion:500000,costo_remodelacion:1000000};" in html)
revisar("página. más ancho para el mínimo, la Tasación Inciti y los montos grandes", "const ANCHO_V={minimo:'8%',inciti:'7%'" in html and "precio_venta:'5.6%'" in html)
revisar("página. la comuna va bajo el rol", "function comunaV(f){return f.comuna?`<span class=\"extra-v gris\">Comuna ${E(f.comuna)}</span>`:'';}" in html
        and "comunaV(f)" in html[html.index("function extraV("):html.index("function celdaV(")])
revisar("página. aviso de que la página de aseo de San Bernardo no sirve", "'san bernardo':'Ojo, la página de aseo de San Bernardo no sirve" in html
        and "ASEO_MALO[normC(f.comuna)]" in html)

# 3. Portales de pago de agua, luz y gas por comuna (db/portales_pago.json).
P = P2 = json.loads((RAIZ / "db" / "portales_pago.json").read_text(encoding="utf-8"))
revisar("portales. están las 52 comunas de la Región Metropolitana", len(P["comunas"]) == 52)
usadas = {e for c in P["comunas"].values() for s in ("agua", "luz", "gas") for e in c[s]}
revisar("portales. toda empresa nombrada tiene su página", usadas <= set(P["empresas"]) and all(v["url"].startswith("https://") for v in P["empresas"].values()))
pm = V.portales("Maipú")
revisar("portales. Maipú tiene SMAPA y Enel (corregido el 13 de Diciembre, antes Enel y CGE)", [e["empresa"] for e in pm["agua"]] == ["SMAPA"]
        and [e["empresa"] for e in pm["luz"]] == ["Enel"] and pm["gas"][0]["url"] == "https://www.metrogas.cl/pagar-mi-cuenta")
revisar("portales. la comuna se reconoce aunque venga escrita distinto", V.portales("TIL TIL") == V.portales("Tiltil") and V.portales("SAN JOAQUIN") is not None)
revisar("portales. comuna desconocida o vacía no inventa nada", V.portales("Valparaíso") is None and V.portales(None) is None)
revisar("portales. lo no confirmado queda en blanco", V.portales("Alhué")["agua"] == [] and V.portales("Alhué")["luz"] == [])
pt = html[html.index("function portalV("):html.index("function extraV(")]
revisar("página. agua, luz y gas muestran el portal de la comuna", "const SERV_V={deuda_agua:'agua',deuda_luz:'luz',deuda_gas:'gas'};" in html
        and "if(SERV_V[k])return portalV(f,k);" in html and "Sin portal, revisar" in pt and "según sector, mira la boleta" in pt)


# 14. Pedidos de Diego del 13 de Diciembre. Buscador de N° de cliente de Enel, Servipag, Ventas al instante y revisión de empresas
# con la lista que le pasaron (luz de Maipú y del sector oriente con Enel, CGE en el sur, Puente Alto con CGE y EEPA).
emp = lambda comuna, serv: [e["empresa"] for e in V.portales(comuna)[serv]]
revisar("revisión. Enel solo en Maipú, Santiago, Ñuñoa, San Joaquín, Providencia, San Miguel, La Cisterna y el sector oriente",
        all(emp(c, "luz") == ["Enel"] for c in ("Maipú", "Santiago", "Ñuñoa", "San Joaquín", "Providencia", "San Miguel", "La Cisterna",
                                                 "Las Condes", "Vitacura", "Lo Barnechea", "La Reina", "Peñalolén")))
revisar("revisión. CGE en San Bernardo, El Bosque y Buin, y Puente Alto con CGE y EEPA", all(emp(c, "luz") == ["CGE"] for c in ("San Bernardo", "El Bosque", "Buin"))
        and emp("Puente Alto", "luz") == ["CGE", "EEPA"])
revisar("revisión. Aguas Andinas también en Lampa y Colina según el sector", "Aguas Andinas" in emp("Lampa", "agua") and "Aguas Andinas" in emp("Colina", "agua"))
revisar("revisión. las páginas de pago verificadas en el Chrome de Diego quedan marcadas", all(P2["empresas"][e]["verificada"] for e in
        ("Aguas Andinas", "Aguas Cordillera", "SMAPA", "Enel", "CGE", "EEPA", "Metrogas")))
revisar("página. buscador de N° de cliente junto a cada enlace de Enel", "const EXTRA_EMP={Enel:['N° de cliente','https://www.enel.cl/es/clientes/servicios-en-linea/buscador-numero-cliente-mod.html'" in html
        and "EXTRA_EMP[e.empresa]" in html[html.index("function portalV("):html.index("function extraV(")])
revisar("página. Servipag bajo Deudas de la propiedad", "const SERVIPAG='https://portal.servipag.com/';" in html
        and "t==='Deudas de la propiedad'?`<a class=\"g-link\" href=\"${SERVIPAG}\"" in html)
cv2 = html[html.index("function cargarVenta("):html.index("VENTA_P=p;return p;}")]
revisar("página. la tabla de venta se pide al abrir la agenda", "\ncargarVenta(true).then(cargarSemanas);" in html)
revisar("página. al entrar a Ventas se muestra lo que ya se trajo y se recarga por detrás",
        "if(VENTA.filas){cargarVenta(true).then(" in html and "else{await cargarVenta(true);renderCentro();}" in html)
revisar("página. solo vale la última recarga y no pisa un cambio que se está guardando", "n===VENTA.seq&&!VENTA.pend" in cv2 and "if(fondo&&VENTA_P)return VENTA_P;" in cv2
        and "VENTA.pend++;" in html and "finally{VENTA.pend--;}" in html)

# 15. Pedidos de Diego del 13 de Diciembre en la noche. Copiar calle y número, y Enel se paga en Servipag.
revisar("Enel. el enlace de pago lleva a Servipag", V.portales("Santiago")["luz"][0]["url"] == "https://portal.servipag.com/")
revisar("página. el enlace dice que va a Servipag", "${e.url===SERVIPAG?' en Servipag':''}" in html)
revisar("página. botón de copiar junto a la dirección", "${botonCopiarV(f.direccion)}</div>" in html and "if(a==='copiarDir')" in html
        and "navigator.clipboard.writeText(t)" in html and "document.execCommand('copy')" in html)
if nodo:
    DIRS = {"calle Alonso de Ercilla 7961, departamento 57": "Alonso de Ercilla 7961",
            "Avenida Pajaritos 3195, oficina 602": "Pajaritos 3195", "Av. Lo Ovalle 1143, departamento 705": "Lo Ovalle 1143",
            "Pasaje Playa Mansa 575": "Playa Mansa 575", "Calle Osvaldo Valderrama 2806": "Osvaldo Valderrama 2806",
            "Antonio Escobar Williams 635": "Antonio Escobar Williams 635", "calle Las Bellotas 01720": "Las Bellotas 01720",
            "calle El Nogal 8430, Departamento 303 del Block 3": "El Nogal 8430",
            "Camino Longitudinal Ruta Cinco Sur 2001, unidad 16": "Longitudinal Ruta Cinco Sur 2001",
            "sitio número uno, resultante de la subdivisión del predio": "", "calle Santa Rosa": "", "": ""}
    jsd = html[html.index("function dirCorta("):html.index("function botonCopiarV(")]
    sal = subprocess.run([nodo, "-e", jsd + "\nconst C=JSON.parse(require('fs').readFileSync(0,'utf8'));console.log(JSON.stringify(C.map(dirCorta)));"],
                         input=json.dumps(list(DIRS)), capture_output=True, text=True, timeout=30)
    r_d = json.loads(sal.stdout) if sal.returncode == 0 else None
    revisar("página. copia solo calle y número (sin calle, avenida, pasaje ni departamento)", r_d == list(DIRS.values()), r_d or sal.stderr[:200])

# 16. Sets semanales (Diego, 1 de Enero de 2027).
revisar("semana. el nombre lleva el año, el mes de su lunes y el número", V.nombre_semana("2027-01-04") == "Año 2027 - Enero - Semana 1 (lunes 4 al domingo 10 de Enero)"
        and V.nombre_semana("2026-12-28") == "Año 2026 - Diciembre - Semana 4 (lunes 28 de Diciembre al domingo 3 de Enero)")
revisar("semana. el domingo pertenece al lunes anterior", V.lunes("2027-01-10") == "2027-01-04" and V.lunes("2027-01-04") == "2027-01-04")
con6 = crear(Path(tmp.name) / "venta6.db")
for _f in ("2026-10-13", "2026-10-14"): cargar_edicion(con6, _f, "x", RAIZ / "banco_pruebas" / _f)
_dos = [r for r in con6.execute("SELECT DISTINCT c.clave, c.tribunal, c.rol, c.anio FROM causas c JOIN bienes b ON b.causa_id=c.id JOIN remates r ON r.bien_id=b.id JOIN avisos a ON a.id=r.aviso_id "
                                "JOIN ediciones e ON e.id=a.edicion_id WHERE e.fecha='2026-10-14' AND c.clave IN (SELECT c2.clave FROM causas c2 JOIN bienes b2 ON b2.causa_id=c2.id "
                                "JOIN remates r2 ON r2.bien_id=b2.id JOIN avisos a2 ON a2.id=r2.aviso_id JOIN ediciones e2 ON e2.id=a2.edicion_id WHERE e2.fecha='2026-10-13') ORDER BY c.clave")]
_rep, _uno = _dos[0], causa_clave
_t = lambda k: con6.execute("SELECT rol||'-'||anio||'|'||tribunal FROM causas WHERE clave=?", (k,)).fetchone()[0]
CAB = "edicion,causa,direccion,comuna,rol_avaluo,valor_clp,texto,n_propiedades\n"
sb6 = SupabaseDeMentira(); sb6.principal = CAB + f"2026-10-13,{_t(_rep[0])},x,Maipú,1-2,90000000,,1\n2026-10-14,{_t(_rep[0])},x,Maipú,1-2,90000000,,1\n2026-10-15,{_t(_uno)},x,,,,,1\n"
r6 = V.importar_semanas(CONF, con6, "2026-10-15", sb6)
_k6 = [s["bien_clave"] for s in sb6.sem]
revisar("semana. un aviso repetido entra una sola vez, y una edición que la agenda no tiene espera", r6["error"] is None and len(_k6) == len(set(_k6)) and all(s["edicion"] == "2026-10-13" for s in sb6.sem)
        and all(k.startswith(_rep[0]) for k in _k6) and r6["nuevas"] == len(_k6) > 0, (r6, sb6.sem))
revisar("semana. la propiedad nace fuera de Mis propiedades y del historial", V.listar(CONF, con6, sb6)["filas"] == [] and V.historial(CONF, con6, sb6)["filas"] == [])
revisar("semana. importar de nuevo no agrega nada", V.importar_semanas(CONF, con6, "2026-10-15", sb6)["nuevas"] == 0)
_s6 = V.semanas(CONF, sb6); _l6 = V.listar_semana(CONF, con6, _s6[0]["semana"], sb6)["filas"]
revisar("semana. el menú y la tabla traen el set con sus cálculos", _s6[0]["semana"] == "2026-10-12" and len(_l6) == _s6[0]["n"] and "puja_sugerida" in _l6[0] and _l6[0]["veces"] == 1)
revisar("semana. sin el archivo de tasaciones se usa la que quedó guardada en la fila", _l6[0]["promedio_tasaciones"] == 90_000_000 and _l6[0]["venta_usada"] == 75_000_000, _l6[0]["promedio_tasaciones"])
V.editar(CONF, _k6[0], "deuda_agua", "5000", sb6); V.elegir(CONF, _k6[0], sb6)
revisar("semana. pasar a Mis propiedades conserva lo escrito y sigue en su semana", V.listar(CONF, con6, sb6)["filas"][0]["deuda_agua"] == 5000 and len(V.listar_semana(CONF, con6, "2026-10-12", sb6)["filas"]) == len(_l6))
# Nuevo llamado. Se simula que el 14 de Octubre la base detectó que el remate anterior ya había pasado.
_b6 = con6.execute("SELECT b.id, MIN(r.id), MAX(r.id) FROM bienes b JOIN remates r ON r.bien_id=b.id WHERE b.clave=? GROUP BY b.id", (_k6[0],)).fetchone()
con6.execute("INSERT INTO cambios(bien_id, remate_anterior, remate_nuevo, campo, detectado_en) VALUES (?,?,?,'nuevo_llamado','x')", _b6); con6.commit()
sb6.sem[0].update(edicion="2026-10-06", semana="2026-10-05", fecha_remate=None)
r7 = V.importar_semanas(CONF, con6, "2026-10-15", sb6)
_m = [s for s in sb6.sem if s["bien_clave"] == _k6[0]]
revisar("semana. un nuevo llamado vuelve a aparecer en su semana y cuenta las veces", r7["nuevas"] == 1 and [(s["semana"], s["llamado"]) for s in _m] == [("2026-10-05", 1), ("2026-10-12", 2)]
        and V.veces_rematada(con6, _k6[0]) == 2, (r7, _m))
revisar("semana. volver a importar no pisa lo que escribió Diego", sb6.filas[_k6[0]]["deuda_agua"] == 5000 and sb6.filas[_k6[0]]["activa"] is True)
# La nube no tiene la historia. Con las fechas de remate decide lo mismo.
revisar("semana. sin la historia de la base, el remate anterior vencido basta", V._es_otro_llamado(con6, "no existe", "2026-10-01", "2026-10-13", "2026-10-09", "2026-11-03"))
revisar("semana. si el remate anterior aún no pasa, es el mismo aviso repetido", not V._es_otro_llamado(con6, _k6[0], "2026-10-06", "2026-10-13", "2026-10-20", "2026-10-20"))
import os
import servidor.diario as SD
_log = []; SD_log, SD.log = SD.log, _log.append
_antes = {k: os.environ.pop(k, None) for k in ("SUPABASE_URL", "SUPABASE_KEY", "MERCURIO_SUPABASE_URL", "MERCURIO_SUPABASE_KEY")}
SD.armar_semana(con6, "2026-10-14")
revisar("nube. sin el secreto se salta el set y la corrida sigue", "Sin MERCURIO_SUPABASE_KEY" in _log[-1], _log)
os.environ.update(SUPABASE_URL="https://a", SUPABASE_KEY="k", MERCURIO_SUPABASE_URL="https://b", MERCURIO_SUPABASE_KEY="k")
_pedir, V.pedir = V.pedir, lambda *a, **k: (_ for _ in ()).throw(RuntimeError("caída"))
SD.armar_semana(con6, "2026-10-14"); revisar("nube. si Supabase falla la corrida sigue", "La corrida sigue" in _log[-1], _log)
sb7 = SupabaseDeMentira(); sb7.principal = sb6.principal; V.pedir = sb7
SD.armar_semana(con6, "2026-10-15"); revisar("nube. arma el set con la edición del día", len(sb7.sem) > 0 and "nuevas" in _log[-1], _log)
V.pedir = _pedir; SD.log = SD_log
for _k, _v in _antes.items():
    os.environ.pop(_k, None)
    if _v is not None: os.environ[_k] = _v
sb6.principal = None
revisar("semana. sin el archivo del Mercurio avisa y no se cae", "Todavía no se puede leer" in V.importar_semanas(CONF, con6, "2026-10-15", sb6)["error"])
V.guardar_uf(CONF, 41_700.5, sb6); V.guardar_uf(CONF, 12, sb6)
revisar("semana. la UF se guarda solo si es razonable", sb6.param == {"uf": 41_700.5})
con6.close()
if nodo:
    _js = html[html.index("function grupoV("):html.index("function cabeceraHTML(")]
    _p = "const VENTA={sem:'2027-01-04'};const minimoPesosV=f=>f.min;" + _js + "console.log(JSON.stringify(ordenarV(JSON.parse(require('fs').readFileSync(0,'utf8'))).map(f=>f.n)));"
    _f = [{"n": "no da, cerca", "promedio_tasaciones": 1, "puja_usada": 50, "min": 55, "retorno_pct": 60}, {"n": "da 20", "promedio_tasaciones": 1, "puja_usada": 80, "min": 60, "retorno_pct": 20},
          {"n": "sin tasación", "promedio_tasaciones": None, "precio_venta": None, "puja_usada": None, "min": 10}, {"n": "da 30", "promedio_tasaciones": 1, "puja_usada": 61, "min": 60, "retorno_pct": 30},
          {"n": "no da, lejos", "promedio_tasaciones": 1, "puja_usada": 10, "min": 55, "retorno_pct": 90}]
    _o = subprocess.run([nodo, "-e", _p], input=json.dumps(_f), capture_output=True, text=True, timeout=30)
    revisar("página. orden del set. primero las que dan el margen por % de retorno, después las que no y al final sin tasación",
            _o.returncode == 0 and json.loads(_o.stdout) == ["da 30", "da 20", "no da, cerca", "no da, lejos", "sin tasación"], _o.stdout + _o.stderr[:200])
revisar("página. el mandamiento avisa y no descarta", "mandamiento" not in html[html.index("function grupoV("):html.index("function cabeceraHTML(")] and "Supera tu puja. Ojo si el banco puja" in html)

revisar("la prueba nunca salió a internet", SALIDAS == [], SALIDAS)
print("\nRESULTADO.", "TODO OK" if not FALLAS else f"{len(FALLAS)} fallas")
sys.exit(1 if FALLAS else 0)
