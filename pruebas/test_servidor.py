"""Lectura diaria en la nube (servidor/diario.py, 20 de Octubre). Sin internet, sin Supabase de verdad y sin Haiku.
Correr desde D:\\Agendar_Remates con. python -m pruebas.test_servidor
Trabaja sobre una copia en una carpeta temporal (capturas y ia_respuestas de mentira), así que no toca las del proyecto.
Lo esperado de cada caso se fijó antes de correr la prueba, a partir del diseño de la bitácora del 20 (puntos 3 a 5).
"""
import io, json, re, shutil, sys, tempfile, zipfile
from datetime import datetime
from pathlib import Path
RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
from servidor import diario as D

FALLAS = []
def revisar(nombre, condicion, detalle=""):
    print(("OK    " if condicion else "FALLA ") + nombre, detalle)
    if not condicion: FALLAS.append(nombre)

antes_ia = sorted(p.name for p in (RAIZ / "ia_respuestas").rglob("*.json"))
antes_cap = sorted(p.name for p in (RAIZ / "capturas").iterdir())


class Supa:
    """Supabase de mentira, en memoria."""
    def __init__(self, archivos=None):
        self.a = dict(archivos or {})
    def existe(self, r): return r in self.a
    def leer_texto(self, r): return self.a[r].decode("utf-8")
    def bajar(self, r, local): Path(local).write_bytes(self.a[r])
    def subir(self, local, r, tipo="x"): self.a[r] = Path(local).read_bytes()
    def subir_texto(self, t, r): self.a[r] = t.encode("utf-8")
    def marca(self, r): return json.loads(self.a[r]) if r in self.a else None


tmp = Path(tempfile.mkdtemp())
D.RAIZ, D.CAPTURAS, D.CARPETA_IA = tmp, tmp / "capturas", tmp / "ia_respuestas"
(tmp / "ia_respuestas" / "vale_vista").mkdir(parents=True)
(tmp / "ia_respuestas" / "vale_vista" / "uno.json").write_text("{}", encoding="utf-8")
F = "2026-10-18"
AHORA = datetime(2026, 10, 18, 6, 50)


def lector(cuerpos, paginas=1, alarmas=()):
    """Lector de mentira. Escribe navegacion.json como el de verdad."""
    def leer(fecha):
        c = D.CAPTURAS / fecha
        shutil.rmtree(c, ignore_errors=True); c.mkdir(parents=True)
        (c / "F08_x.txt").write_text("texto", encoding="utf-8")
        nav = {"fecha": fecha, "cuerpos": cuerpos, "paginas_con_remates": [{"pagina": "F8"}] * paginas,
               "alarmas": list(alarmas)}
        (c / "navegacion.json").write_text(json.dumps(nav), encoding="utf-8")
        leer.llamado = True
        return 0
    leer.llamado = False
    return leer

DEL_DIA = {"F": "2026/10/18 n=16"}
OTRO_DIA = {"F": "2026/10/17 n=16"}


SERIE = [0]
def carga(sin_ia=0, nuevas=0):
    def cargar(fecha):
        for k in range(nuevas):
            (D.CARPETA_IA / "direccion").mkdir(exist_ok=True)
            (D.CARPETA_IA / "direccion" / f"n{SERIE[0]}.json").write_text("{}", encoding="utf-8")
            SERIE[0] += 1
        return {"avisos": 144, "remates": 147, "vale_vista": {"leidos": 127 - sin_ia, "sin_ia": sin_ia, "colores": {}},
                "direccion": {"leidos": 127, "sin_ia": 0, "colores": {}}}
    return cargar

def nada(fecha):
    raise AssertionError("no debía cargar")

# 1. Con marca no se hace nada
S = Supa({f"marcas/{F}.json": b"{}"}); L = lector(DEL_DIA)
revisar("con marca no lee el diario", D.correr(S, F, "real", False, AHORA, L, nada) == 0 and not L.llamado)

# 2 y 3. Edición todavía no publicada
S = Supa()
r = D.correr(S, F, "real", False, AHORA, lector(OTRO_DIA), nada)
revisar("edición no publicada y no es el último. sale con 2 y sin marca", r == 2 and S.marca(f"marcas/{F}.json") is None)
revisar("contador de intentos en 1", S.a[f"intentos/{F}.txt"] == b"1")
r = D.correr(S, F, "real", True, AHORA, lector(OTRO_DIA), nada)
m = S.marca(f"marcas/{F}.json") or {}
revisar("edición no publicada en el último intento. marca fallida con el motivo", r == 0 and m.get("estado") == "fallida"
        and "no tiene publicada" in (m.get("motivo") or ""), str(m))
revisar("contador de intentos en 2 y la marca lo dice", S.a[f"intentos/{F}.txt"] == b"2" and m.get("intentos") == 2)
revisar("fallida no sube captura", f"capturas/{F}.zip" not in S.a)
r = D.correr(Supa(), F, "real", False, AHORA, lector({}), nada)
revisar("sin ningún cuerpo tampoco cuenta como leída", r == 2)

# 4. Diario leído sin la sección de remates
S = Supa()
revisar("sin remates y no es el último. sale con 2", D.correr(S, F, "real", False, AHORA, lector(DEL_DIA, 0), nada) == 2
        and S.marca(f"marcas/{F}.json") is None)
D.correr(S, F, "real", True, AHORA, lector(DEL_DIA, 0), nada)
revisar("sin remates en el último intento. marca sin_remates y sube la captura",
        (S.marca(f"marcas/{F}.json") or {}).get("estado") == "sin_remates" and f"capturas/{F}.zip" in S.a)

# 1 de Enero de 2027. El diario no trajo clasificados ese día. Releída un día después y completa, queda listo y no se reintenta más.
def _sin(leida, **k):
    def leer(fecha):
        d_ = D.CAPTURAS / fecha; d_.mkdir(parents=True, exist_ok=True)
        nav = {"leida_en": leida, "cuerpos": {"A": fecha.replace("-", "/") + " n=8"}, "paginas_leidas": 8, "paginas_con_remates": [], "rollos": [],
               "pistas_remates": [], "alarmas": ["Ninguna página de la edición trae la cornisa 1616"]} | k
        (d_ / "navegacion.json").write_text(json.dumps(nav), encoding="utf-8")
        return 0
    return leer
def _marca_sin(leer):
    S_ = Supa(); D.correr(S_, F, "real", True, AHORA, leer, nada)
    return S_.marca(f"marcas/{F}.json") or {}
_luego = "2099-01-01T08:36:00"
_m = _marca_sin(_sin(_luego))
revisar("sin remates confirmado un día después. marca listo con 0 avisos", _m.get("estado") == "listo" and _m.get("sin_remates_confirmado") is True and _m.get("avisos") == 0, str(_m))
for _n, _l in (("el mismo día", _sin(F + "T08:36:00")), ("con una página sin leer", _sin(_luego, paginas_leidas=7)),
               ("con huellas de la sección", _sin(_luego, pistas_remates=["A3"])), ("con una captura vieja sin ese dato", _sin(_luego, pistas_remates=None))):
    revisar(f"sin remates {_n}. NO se confirma y se reintenta", _marca_sin(_l).get("estado") == "sin_remates", str(_marca_sin(_l)))

# 5. Todo bien
S = Supa()
r = D.correr(S, F, "real", False, AHORA, lector(DEL_DIA, 8), carga(nuevas=2))
m = S.marca(f"marcas/{F}.json") or {}
revisar("lectura completa. marca listo con el resumen", r == 0 and m.get("estado") == "listo" and m.get("avisos") == 144
        and m.get("respuestas_nuevas") == 2 and m.get("paginas") == 8, str(m))
z = zipfile.ZipFile(io.BytesIO(S.a[f"capturas/{F}.zip"]))
revisar("la captura sube con su ruta capturas/AAAA-MM-DD", sorted(z.namelist()) == [f"capturas/{F}/F08_x.txt", f"capturas/{F}/navegacion.json"], str(z.namelist()))
zi = zipfile.ZipFile(io.BytesIO(S.a["estado/ia_respuestas.zip"]))
revisar("las respuestas suben todas, las viejas y las nuevas", sorted(zi.namelist()) == ["ia_respuestas/direccion/n0.json",
        "ia_respuestas/direccion/n1.json", "ia_respuestas/vale_vista/uno.json"], str(zi.namelist()))

# 6. Las respuestas de Supabase se juntan con las de git antes de leer
shutil.rmtree(D.CARPETA_IA / "direccion")
S2 = Supa({"estado/ia_respuestas.zip": S.a["estado/ia_respuestas.zip"]})
D.correr(S2, "2026-10-19", "real", False, AHORA, lector({"F": "2026/10/19 n=16"}, 8), carga())
revisar("baja las respuestas de Supabase antes de leer", (D.CARPETA_IA / "direccion" / "n1.json").exists())
revisar("sin respuestas nuevas no vuelve a subir el zip", S2.a["estado/ia_respuestas.zip"] == S.a["estado/ia_respuestas.zip"])

# 7. Haiku no respondió todo
S = Supa()
r = D.correr(S, F, "real", False, AHORA, lector(DEL_DIA, 8), carga(sin_ia=3, nuevas=1))
revisar("Haiku incompleto y no es el último. sale con 2, guarda lo ganado y sin marca",
        r == 2 and "estado/ia_respuestas.zip" in S.a and S.marca(f"marcas/{F}.json") is None)
D.correr(S, F, "real", True, AHORA, lector(DEL_DIA, 8), carga(sin_ia=3))
m = S.marca(f"marcas/{F}.json") or {}
revisar("Haiku incompleto en el último intento. marca incompleta con el motivo", m.get("estado") == "incompleta"
        and "3 lecturas" in (m.get("motivo") or ""), str(m))

# 8. Páginas que no se pudieron leer
S = Supa()
revisar("páginas fallidas y no es el último. sale con 2",
        D.correr(S, F, "real", False, AHORA, lector(DEL_DIA, 8, ["No se pudo leer F9 (x). error"]), nada) == 2)
D.correr(S, F, "real", True, AHORA, lector(DEL_DIA, 8, ["No se pudo leer F9 (x). error"]), carga())
revisar("páginas fallidas en el último intento. marca incompleta", (S.marca(f"marcas/{F}.json") or {}).get("estado") == "incompleta")

# 9. Modo ensayo
S = Supa({f"marcas/{F}.json": b"{}"})
D.correr(S, F, "ensayo", False, AHORA, lector(DEL_DIA, 8), carga())
revisar("ensayo no mira la marca real y guarda en pruebas/ensayo", (S.marca(f"pruebas/ensayo/marcas/{F}.json") or {}).get("estado") == "listo"
        and S.a[f"marcas/{F}.json"] == b"{}" and f"pruebas/ensayo/capturas/{F}.zip" in S.a)

# 10. Lector con error
S = Supa()
revisar("lector con error y no es el último. sale con 2", D.correr(S, F, "real", False, AHORA, lambda f: 1, nada) == 2)

# 11. Último intento por la hora
revisar("8:29 no es el último intento", not D.es_final(datetime(2026, 10, 18, 8, 29), ""))
revisar("8:30 sí es el último intento", D.es_final(datetime(2026, 10, 18, 8, 30), ""))
revisar("a mano siempre es el último", D.es_final(datetime(2026, 10, 18, 6, 0), "1"))

# 12. La captura de verdad del 18 de Octubre pasa la revisión
D.CAPTURAS = RAIZ / "capturas"
rv = D.revisar_captura(F)
revisar("captura real del 18 de Octubre. sin problemas y 8 páginas de remates", rv["problema"] is None and rv["paginas"] == 8, str(rv))
D.CAPTURAS = tmp / "capturas"

# 13. Horarios del flujo. Los 7 intentos de 6:30 a 8:35 en verano (UTC-3) y en invierno (UTC-4)
yml = (RAIZ / ".github" / "workflows" / "diario.yml").read_text(encoding="utf-8")
utc = set()
for minutos, horas in re.findall(r'cron: "([\d,]+) ([\d,]+) \* \* \*"', yml):
    utc |= {(int(h), int(m)) for h in horas.split(",") for m in minutos.split(",")}
QUIERO = [(6, 30), (6, 50), (7, 10), (7, 30), (7, 50), (8, 10), (8, 35)]
for nombre, desfase in (("verano", 3), ("invierno", 4)):
    chile = {((h - desfase) % 24, m) for h, m in utc}
    revisar(f"horario de GitHub cubre los 7 intentos en {nombre}", all(x in chile for x in QUIERO), str(sorted(chile)))
revisar("ventana del flujo de 6:25 a 8:40", '-lt 0625' in yml and '-gt 0840' in yml)
# 21 de Diciembre. INTENTO_FINAL del flujo. En GitHub "a && b || c" da c cuando b es texto vacío (falso). Con && '' || '1' cada
# corrida automática era último intento. Se imita la regla de GitHub y se prueba con es_final.
_m = re.search(r"INTENTO_FINAL: \$\{\{ \(github\.event_name == 'schedule' \|\| inputs\.origen == 'automatico'\) && '([^']*)' \|\| '([^']*)' \}\}", yml)
_gh = lambda cond, b, c: (b if (cond and b) else c)        # regla de GitHub, el texto vacío es falso
_auto, _man = (_gh(True, _m.group(1), _m.group(2)), _gh(False, _m.group(1), _m.group(2))) if _m else (None, None)
revisar("flujo. una corrida automática a las 6:31 NO es último intento", _m is not None and D.es_final(datetime(2026, 12, 17, 6, 31), _auto) is False, (_auto, _man))
revisar("flujo. una corrida automática a las 8:35 sí es último intento", _m is not None and D.es_final(datetime(2026, 12, 17, 8, 35), _auto) is True)
revisar("flujo. una corrida a mano siempre es último intento", _m is not None and D.es_final(datetime(2026, 12, 17, 6, 31), _man) is True)

# 14. F2-05 (30 de Octubre). Una marca fallida no bloquea y el último intento recupera días atrasados.
S = Supa({f"marcas/{F}.json": json.dumps({"estado": "fallida"}).encode()}); L = lector(DEL_DIA, 8)
r = D.correr(S, F, "real", False, AHORA, L, carga())
revisar("F2-05. con marca fallida vuelve a leer y deja la marca listo", r == 0 and L.llamado
        and (S.marca(f"marcas/{F}.json") or {}).get("estado") == "listo")
S = Supa({f"marcas/{F}.json": json.dumps({"estado": "incompleta"}).encode()}); L = lector(DEL_DIA, 8)
revisar("F2-05. con marca incompleta o listo sigue sin hacer nada", D.correr(S, F, "real", False, AHORA, L, nada) == 0 and not L.llamado)
_mk = lambda f, e: (f"marcas/{f}.json", json.dumps({"estado": e}).encode())
S = Supa(dict([_mk("2026-10-17", "listo"), _mk("2026-10-16", "fallida"), _mk("2026-10-14", "sin_remates"),
               _mk("2026-10-13", "incompleta"), _mk("2026-10-12", "listo"), _mk("2026-10-11", "listo"), _mk("2026-10-09", "listo")]))
revisar("F2-05. días pendientes del más nuevo al más viejo, sin marca o fallida, y al final los sin_remates, solo 7 días atrás",
        D.pendientes(S, F) == ["2026-10-16", "2026-10-15", "2026-10-14"], str(D.pendientes(S, F)))
_leidos = []
def _lector_atrasado(fecha):
    _leidos.append(fecha)
    return lector({"F": fecha.replace("-", "/") + " n=16"}, 8)(fecha)
S.a.update(dict([_mk("2026-10-11", "fallida")]))
hechos = D.recuperar(S, F, datetime(2026, 10, 18, 8, 35), _lector_atrasado, carga(), maximo=2)
revisar("F2-05. recupera solo los 2 más nuevos y les deja marca listo", hechos == ["2026-10-16", "2026-10-15"] and _leidos == hechos
        and all((S.marca(f"marcas/{f}.json") or {}).get("estado") == "listo" for f in hechos), str(hechos))
revisar("F2-05. el siguiente último intento sigue con el que faltaba", D.pendientes(S, F) == ["2026-10-11", "2026-10-14"], str(D.pendientes(S, F)))
_llamadas = []
_correr, _recuperar = D.correr, D.recuperar
D.correr = lambda *a, **k: 0
D.recuperar = lambda E, f, ahora, *a, **k: _llamadas.append(f)
import os as _os, sys as _sys
_sys.modules["servidor.estado"] = Supa()
for _final, _modo, _fecha, _espera in [("1", "real", "", 1), ("0", "real", "", 0), ("1", "ensayo", "", 0), ("1", "real", "2026-10-15", 0)]:
    _llamadas.clear()
    _os.environ.update(INTENTO_FINAL=_final, MODO=_modo, FECHA=_fecha)
    D.main()
    revisar(f"F2-05. main recupera días solo en el último intento real sin fecha a mano (final {_final}, {_modo}, fecha '{_fecha}')",
            len(_llamadas) == _espera, str(_llamadas))
D.correr, D.recuperar = _correr, _recuperar
for _k in ("INTENTO_FINAL", "MODO", "FECHA"): _os.environ.pop(_k, None)
del _sys.modules["servidor.estado"]
revisar("F2-05. el flujo no toma una marca fallida como hecha y deja seguir al último intento",
        """grep -qE '"estado": "(fallida|sin_remates)"' marca.json""" in yml and "run: python -m servidor.diario" in yml and '-ge 0830' in yml)

# 15. 22 de Diciembre (auditoría). Edición publicada a medias. El lector avisa y ahora cuenta como problema.
_AL = ["B11 dice que siguen avisos en C9, pero esa página no existe en la edición"]
S = Supa()
def _se_cae(f): raise KeyError("B4")
def _con_error(S, final):
    try: D.correr(S, F, "real", final, AHORA, lector(DEL_DIA, 8), _se_cae)
    except KeyError: return True
_S27 = Supa()
revisar("28-12. si el programa se cae y no es el último, no deja marca", _con_error(_S27, False) and _S27.marca(f"marcas/{F}.json") is None)
revisar("28-12. en el último deja la captura y la marca fallida con el error", _con_error(_S27, True) and (_S27.marca(f"marcas/{F}.json") or {}).get("estado") == "fallida"
        and "KeyError" in _S27.marca(f"marcas/{F}.json")["motivo"] and any("capturas/" in k for k in _S27.a), str(list(_S27.a)))
revisar("a medias y no es el último. sale con 2 y sin marca", D.correr(S, F, "real", False, AHORA, lector(DEL_DIA, 8, _AL), nada) == 2 and S.marca(f"marcas/{F}.json") is None)
D.correr(S, F, "real", True, AHORA, lector(DEL_DIA, 8, _AL), carga())
revisar("a medias en el último intento. marca incompleta con el motivo", (S.marca(f"marcas/{F}.json") or {}).get("estado") == "incompleta"
        and "C9" in S.marca(f"marcas/{F}.json")["motivo"])
def _lector_real(quitar):
    def leer(fecha):
        c = D.CAPTURAS / fecha; shutil.rmtree(c, ignore_errors=True)
        shutil.copytree(RAIZ / "banco_pruebas" / "2026-10-14", c)
        n = json.loads((c / "navegacion.json").read_text(encoding="utf-8"))
        if quitar: n["rollos"] = [x[:-1] for x in n["rollos"]]
        (c / "navegacion.json").write_text(json.dumps(n, ensure_ascii=False), encoding="utf-8")
        return 0
    return leer
revisar("a medias sin alarma del lector (14 de Octubre real sin su última página). se reintenta", D.correr(Supa(), "2026-10-14", "real", False, AHORA, _lector_real(True), nada) == 2)
revisar("la misma edición completa queda lista", D.correr(Supa(), "2026-10-14", "real", False, AHORA, _lector_real(False), carga()) == 0)
# Una marca sin_remates tampoco bloquea para siempre (17 de Diciembre).
S = Supa(dict([_mk(F, "sin_remates")])); L = lector(DEL_DIA, 8)
revisar("con marca sin_remates vuelve a leer y deja la marca listo", D.correr(S, F, "real", True, AHORA, L, carga()) == 0 and L.llamado
        and S.marca(f"marcas/{F}.json")["estado"] == "listo")
shutil.rmtree(tmp, ignore_errors=True)

# 16. 22 de Diciembre (auditoría). servidor/estado.py contra un servidor HTTP de este PC. Antes no tenía ninguna prueba, porque las demás
# usan un Supabase de mentira con las mismas funciones.
import threading as _th, urllib.error as _ue
from http.server import BaseHTTPRequestHandler as _BH, HTTPServer as _HS
_cofre, _vistos = {}, []
class _Falso(_BH):
    def log_message(self, *a): pass
    def _r(self, c, b=b"{}"):
        self.send_response(c); self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)
    def do_GET(self):
        k = self.path.split("/object/agendar/")[1]
        if k.startswith("roto"): return self._r(500)
        if k.startswith("sinpermiso"): return self._r(401)
        self._r(200, _cofre[k]) if k in _cofre else self._r(400)
    def do_POST(self):
        b = self.rfile.read(int(self.headers["Content-Length"])); _vistos.append((self.path, self.headers.get("x-upsert"), b))
        if "/object/list/" in self.path:
            q = json.loads(b); n = [k[len(q["prefix"]):] for k in sorted(_cofre) if k.startswith(q["prefix"])][:q["limit"]]
            return self._r(200, json.dumps([{"name": x, "id": "1"} for x in n] + [{"name": "carpeta", "id": None}]).encode())
        k = self.path.split("/object/agendar/")[1]
        if k in _cofre and self.headers.get("x-upsert") != "true": return self._r(409)
        _cofre[k] = b; self._r(200)
_h = _HS(("127.0.0.1", 0), _Falso); _th.Thread(target=_h.serve_forever, daemon=True).start()
from servidor import estado as _E
_antes_env = {k: _os.environ.get(k) for k in ("SUPABASE_URL", "SUPABASE_KEY")}
_os.environ.update(SUPABASE_URL=f"http://127.0.0.1:{_h.server_address[1]}/", SUPABASE_KEY="clave_de_mentira")
_cwd = _os.getcwd(); _os.chdir(tempfile.mkdtemp())
_E.subir_texto("uno", "marcas/a.json"); _E.subir_texto("dos ñ", "marcas/a.json")
revisar("estado. subir dos veces reemplaza y leer devuelve lo último", _E.leer_texto("marcas/a.json") == "dos ñ")
revisar("estado. existe dice sí y no", _E.existe("marcas/a.json") and not _E.existe("marcas/no.json"))
for _k in range(40): _cofre[f"marcas/2026-11-{_k:02d}.json"] = b"{}"
revisar("estado. listar trae todas las marcas sin el prefijo y sin carpetas", len(_E.listar("marcas/")) == 41 and "carpeta" not in _E.listar("marcas/"))
for _k in ("roto", "sinpermiso"):
    try: _E.existe(_k); _ok = False
    except _ue.HTTPError: _ok = True
    revisar(f"estado. un error de Supabase no se toma como 'no existe' ({_k})", _ok)
_os.chdir(_cwd); _h.shutdown()
for _k, _v in _antes_env.items(): _os.environ.pop(_k, None) if _v is None else _os.environ.__setitem__(_k, _v)
revisar("candado. ia_respuestas del proyecto sin cambios (no llamó a Haiku)",
        antes_ia == sorted(p.name for p in (RAIZ / "ia_respuestas").rglob("*.json")))
revisar("capturas del proyecto sin cambios", antes_cap == sorted(p.name for p in (RAIZ / "capturas").iterdir()))
print("\nRESULTADO.", "TODO OK" if not FALLAS else f"{len(FALLAS)} fallas")
sys.exit(1 if FALLAS else 0)
