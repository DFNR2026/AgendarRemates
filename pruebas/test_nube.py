"""Mitad del PC del lector diario (interfaz/nube.py, 20 de Octubre). Sin internet, sin Supabase de verdad y sin Haiku.
Correr desde D:\\Agendar_Remates con. python -m pruebas.test_nube
Trabaja en una carpeta temporal con una copia de interfaz_prueba_antes_18oct.db (ediciones hasta el 17 de Octubre).
Referencia fijada antes. La edición del 18 de Octubre bajada de la "nube" debe quedar aviso por aviso igual a la que Diego
cargó con Haiku el 20 de Octubre en interfaz_prueba.db (bitácora del 18, punto 64).
"""
import io, json, shutil, sqlite3, sys, tempfile, zipfile
from pathlib import Path
RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
from interfaz import nube as N

FALLAS = []
def revisar(nombre, condicion, detalle=""):
    print(("OK    " if condicion else "FALLA ") + nombre, detalle)
    if not condicion: FALLAS.append(nombre)

antes_ia = sorted(p.name for p in (RAIZ / "ia_respuestas").rglob("*.json"))
antes_cap = sorted(p.name for p in (RAIZ / "capturas").iterdir())
REAL_DEL_PROYECTO = RAIZ / "agendar_remates.db"
real_antes = REAL_DEL_PROYECTO.stat().st_mtime if REAL_DEL_PROYECTO.exists() else None


def zip_de(carpeta: Path, base: Path, solo=None) -> bytes:
    b = io.BytesIO()
    with zipfile.ZipFile(b, "w") as z:
        for p in sorted(carpeta.rglob("*")):
            if p.is_file() and (solo is None or p.name in solo):
                z.write(p, p.relative_to(base).as_posix())
    return b.getvalue()


class Supa:
    def __init__(self, a): self.a = a; self.bajadas = []; self.leidas = []
    def existe(self, r): return r in self.a
    def leer_texto(self, r): self.leidas.append(r); return self.a[r].decode("utf-8")
    def bajar(self, r, local): self.bajadas.append(r); Path(local).write_bytes(self.a[r])
    def listar(self, pref): return [k[len(pref):] for k in self.a if k.startswith(pref)]


tmp = Path(tempfile.mkdtemp())
# El candado se prueba contra una base "real" de mentira en la carpeta temporal. Así, aunque el candado se rompa, la prueba
# nunca abre agendar_remates.db (corrección del 20 de Octubre, una mutación del candado alcanzó a abrirla, sin cargar nada).
BASE_REAL = tmp / "agendar_remates_de_mentira.db"
base = tmp / "prueba.db"
shutil.copy(RAIZ / "interfaz_prueba_antes_18oct.db", base)
uno_ia = sorted((RAIZ / "ia_respuestas" / "vale_vista").glob("*.json"))[0].name
S = Supa({
    "marcas/2026-10-18.json": json.dumps({"fecha": "2026-10-18", "estado": "listo"}).encode(),
    "marcas/2026-10-19.json": json.dumps({"fecha": "2026-10-19", "estado": "fallida",
                                          "motivo": "El diario todavía no tiene publicada la edición de esta fecha."}).encode(),
    "marcas/2026-09-01.json": json.dumps({"fecha": "2026-09-01", "estado": "listo"}).encode(),
    "capturas/2026-10-18.zip": zip_de(RAIZ / "capturas" / "2026-10-18", RAIZ),
    "estado/ia_respuestas.zip": zip_de(RAIZ / "ia_respuestas", RAIZ, {uno_ia}),
})
CONF = {"url": "x", "clave": "x", "aprobada": False}

r = N.actualizar(base, "2026-10-19", S, raiz=tmp, base_real=BASE_REAL, conf=CONF)
revisar("carga el 18 de Octubre que faltaba", r["ok"] and r["cargadas"] == ["2026-10-18"], str(r))
revisar("la edición fallida del 19 no se carga y se avisa con su motivo", any("no pudo leer la edición del lunes 19 de Octubre" in p
        and "no tiene publicada" in p for p in r["problemas"]), str(r["problemas"]))
revisar("la marca de más de 30 días atrás no se mira", "capturas/2026-09-01.zip" not in S.bajadas)
revisar("la captura bajada queda en capturas/2026-10-18", (tmp / "capturas" / "2026-10-18" / "navegacion.json").exists())
revisar("las respuestas de la nube se juntan en ia_respuestas", (tmp / "ia_respuestas" / "vale_vista" / uno_ia).exists())

c = sqlite3.connect(base); ref = sqlite3.connect(RAIZ / "interfaz_prueba.db")
Q = ("SELECT a.orden, r.sub_orden, r.vv_estado, r.vv_desde, r.vv_hasta, r.vv_regla, r.direccion, r.comuna, r.fecha_remate "
     "FROM remates r JOIN avisos a ON a.id = r.aviso_id JOIN ediciones e ON e.id = a.edicion_id WHERE e.fecha = '2026-10-18' ORDER BY 1, 2")
# CORRECCIÓN del 22 de Diciembre (auditoría). El aviso 128 del 18 de Octubre traía pegados dos remates de juez partidor ("EN TERCER
# LLAMADO SE REMAtará"), los dos descartados. Ahora el segundo es el aviso 129 y los siguientes corren un lugar. Para comparar con la
# referencia se saca el 129 y se devuelve la numeración anterior. Todo lo demás debe seguir idéntico.
def _lee(con, consulta):
    filas = con.execute(consulta).fetchall()
    return filas if con is not c else [(x[0] - 1,) + tuple(x[1:]) if x[0] > 129 else x for x in filas if x[0] != 129]
nuevo, viejo = _lee(c, Q), ref.execute(Q).fetchall()
revisar("el aviso 129 del 18 de Octubre es el remate de juez partidor que iba pegado al 128, y sigue descartado",
        c.execute("SELECT a.filtro_motivos, a.texto LIKE 'EN TERCER LLAMADO%' FROM avisos a JOIN ediciones e ON e.id = a.edicion_id "
                  "WHERE e.fecha = '2026-10-18' AND a.orden = 129").fetchone() == ("juez partidor", 1))
# CORRECCIÓN del 4 de Noviembre. La referencia es la carga del 20 de Octubre, anterior a las respuestas del abogado. Se le aplican
# solo esos cambios. Pregunta 5, el martes y jueves del 21° Civil ya no queda en ámbar (mismas fechas). Pregunta 11, sin la alerta
# ASUMIDO. Del lado nuevo se saca la recomendación del martes, que no existía. Todo lo demás debe seguir idéntico.
# Mismo 4 de Noviembre, más tarde. Diego dio por resueltas las preguntas 2 y 4. Un remate que en la referencia estaba en ámbar
# solo por la pregunta 2, 4 o 5 ahora queda en verde con las mismas fechas.
_RESUELTAS = {f"Fecha del vale vista provisoria. Depende de la pregunta {n} al abogado." for n in (2, 4, 5)}
_solo_resueltas = {(o, s) for o, s, t in ref.execute("SELECT a.orden, al.sub_orden, al.texto FROM alertas al JOIN avisos a ON a.id = al.aviso_id "
                   "JOIN ediciones e ON e.id = a.edicion_id WHERE e.fecha = '2026-10-18'") if t in _RESUELTAS}
viejo = [x[:2] + ("calculado",) + x[3:] if x[2] == "revisar" and ((x[0], x[1]) in _solo_resueltas or (x[0], 0) in _solo_resueltas) else x for x in viejo]
# CORRECCIÓN del 6 de Noviembre. Regla de la secretaria del 24° Civil (decisión de Diego). En la referencia, un remate del 24° cuyo
# aviso no dice cuándo se entrega el vale vista (sin_dato) ahora va en el mismo remate y en verde, con la alerta de la secretaria en
# vez de la de regla no encontrada. Lo mismo con la modalidad sin dato. Todo lo demás debe seguir idéntico.
from motor import reglas_tribunal as RT
from motor.vale_vista import NO_ENCONTRADA
_r24 = {(o, s): (f + (" " + h if h else "")) for o, s, f, h in ref.execute(
    "SELECT a.orden, r.sub_orden, r.fecha_remate, r.hora_remate FROM remates r JOIN avisos a ON a.id = r.aviso_id JOIN ediciones e ON e.id = a.edicion_id "
    "WHERE e.fecha = '2026-10-18' AND a.tribunal IN (?, ?) AND r.vv_regla = 'sin_dato' AND r.fecha_remate IS NOT NULL", (RT.TRIB_24, RT.TRIB_14))}
# 11 de Noviembre (noche). También el 14° Civil (avisos 61 y 62 del 18 de Octubre), con la regla del encargado de mesón.
viejo = [x[:2] + ("calculado", _r24[x[:2]], _r24[x[:2]], "en_el_remate") + x[6:] if x[:2] in _r24 else x for x in viejo]
_o24 = {o for o, s in _r24}
_ABOGADO_VIEJO = lambda t: "ASUMIDO" in t or t in _RESUELTAS
_ABOGADO_NUEVO = lambda t: t.startswith("El abogado recomienda llevar el vale vista un martes.")
# CORRECCIÓN del 10 de Noviembre. El texto de regla no encontrada cambió (aprobado por Diego). La referencia tiene el texto viejo y
# se traduce al nuevo antes de comparar. Nada más cambia.
_VV_VIEJO = "La IA no encontró la regla del vale vista. Revísala en el aviso."
_tr = lambda x: x[:2] + (NO_ENCONTRADA,) if x[2] == _VV_VIEJO else x
_SEC_VIEJO = lambda o, t: o in _o24 and t in (NO_ENCONTRADA, _VV_VIEJO, RT.MOD_SIN_DATO)
_VV_TRIB = (RT.VV_SECRETARIA, RT.textos_vv(RT.TRIB_14)[0])
_SEC_NUEVO = lambda o, t: o in _o24 and t in _VV_TRIB + (RT.MOD_SECRETARIA, RT.textos_modalidad(RT.TRIB_14)[0])
# CORRECCIÓN del 10 de Noviembre, tarde. Fecha del remate (aprobado por Diego). Dos avisos del 18 de Octubre que en la referencia no
# tenían fecha ahora la tienen. Aviso 75 (18° Civil, "El 27 de octubre de 2026, a las 09,00 horas, mediante videoconferencia ... se
# rematará", la fecha va antes del verbo). Aviso 143 (juez árbitro, descartado, "con fecha 20 octubre a las 15:30 hrs." sin año).
# En la referencia se pone solo esa fecha y sus alertas se revisan aparte, una por una. Todo lo demás debe seguir idéntico.
# Mismo 10 de Noviembre, noche. Verbo "Remátese" (aviso 82, C-18936-2024, "Remátese 11 de noviembre de 2026, a las 13:30 horas"). Con la
# fecha, su vale vista del día anterior ya se puede calcular y deja de estar en rojo por falta de fecha.
_FECHA_NUEVA = {(75, 1): "2026-10-27", (143, 1): "2026-10-20", (82, 1): "2026-11-11"}
viejo = [x[:8] + (_FECHA_NUEVA[x[:2]],) if x[:2] in _FECHA_NUEVA and x[8] is None else x for x in viejo]
_VV_NUEVO = {(82, 1): ("calculado", "2026-10-19", "2026-11-10 13:00")}
viejo = [x[:2] + _VV_NUEVO[x[:2]] + x[5:] if x[:2] in _VV_NUEVO and x[2:5] == ("revisar", None, None) else x for x in viejo]
_oF = {o for o, s in _FECHA_NUEVA}
# CORRECCIÓN del 11 de Noviembre (grupo 3, aprobado por Diego). Revisiones menos estrictas del vale vista y lectura por código de frases
# fijas. Catorce propiedades del 18 de Octubre que en la referencia estaban en rojo ahora tienen fecha, cada una leída y comprobada contra su
# frase el 11 de Noviembre (bitácora del 11). Pierden solo su alerta roja de falla de la IA, y el 91 (martes y jueves del 21° Civil)
# gana la recomendación del martes. Además el 75 (18° Civil) calcula su vale vista con la fecha leída el 10 de Noviembre.
_VV_GRUPO3 = {(27, 1): ("calculado", "2026-11-04 08:30", "2026-11-04 12:30", "dias_habiles_antes"),
              (32, 1): ("calculado", "2026-11-03 08:30", "2026-11-03 12:30", "dias_habiles_antes"),
              (45, 1): ("calculado", "2026-11-03 09:00", "2026-11-03 14:00", "dias_habiles_antes"),
              (59, 1): ("calculado", "2026-11-04 08:00", "2026-11-04 14:00", "lunes_o_miercoles_anterior"),
              (63, 1): ("calculado", "2026-10-30 12:00", "2026-10-30 13:00", "viernes_anterior"),
              (74, 1): ("calculado", "2026-10-19", "2026-11-02 12:00", "dia_anterior"),
              (75, 1): ("calculado", "2026-10-19", "2026-10-22", "dias_habiles_antes"),
              (77, 1): ("calculado", "2026-10-19", "2026-11-09", "dias_habiles_antes"),
              (79, 1): ("calculado", "2026-10-19", "2026-11-02", "dias_habiles_antes"),
              (81, 1): ("calculado", "2026-10-19", "2026-11-12", "dias_habiles_antes"),
              (91, 1): ("calculado", "2026-11-05 10:00", "2026-11-05 12:00", "martes_o_jueves_anterior"),
              (97, 1): ("calculado", "2026-10-29 10:00", "2026-10-29 12:30", "jueves_anterior"),
              (98, 1): ("calculado", "2026-11-05 10:00", "2026-11-05 12:30", "jueves_anterior"),
              (124, 1): ("calculado", "2026-10-19", "2026-11-02 13:30", "horas_antes")}
# CORRECCIÓN del 23 de Diciembre (auditoría). El aviso 69 (C-3016-2025, 16° Civil) dice "hasta el día lunes 02 de noviembre a las 12:00 horas".
# La lectura del 18 no pasó las revisiones y ahora se usa la guardada del 17 de Octubre, que tiene el mismo texto con otros espacios.
_VV_GRUPO3[(69, 1)] = ("calculado", "2026-10-19", "2026-11-02 12:00", "fecha_fija")
viejo = [x[:2] + _VV_GRUPO3[x[:2]] + x[6:] if x[:2] in _VV_GRUPO3 and x[2:5] == ("revisar", None, None) else x for x in viejo]
_oG = {o for o, s in _VV_GRUPO3}
_FALLA_IA = lambda o, t: o in _oG and t.startswith("Falla de la IA.")
# 11 de Noviembre (noche). Hora sin minutos. Los avisos 128 y 130 (jueces partidores descartados, "rematará 15 horas" y "13 horas") ahora
# leen su hora y pierden la alerta de hora no encontrada. Comprobado contra el texto.
_HORA_NUEVA = lambda o, t: o in (128, 130) and t == "No se encontró la hora del remate junto a la fecha."
# 22 de Diciembre (auditoría). El 49 ("Mínimo subasta: UF. 2.775,3511") ahora lee su mínimo y el 57 avisa que no dice el número del juzgado.
# El 128 pierde la alerta de Google Meet, que era del remate que llevaba pegado (ahora 129).
_DIC_VIEJO = lambda o, t: (o == 49 and t == "No se encontró el mínimo del remate.") or (o == 128 and t == "Remate en línea por Google Meet, no por Zoom.")
_DIC_NUEVO = lambda o, t: o == 57 and t.startswith("El aviso no dice el número del Juzgado Civil de Santiago.")
revisar("147 remates del 18 de Octubre (148 con el que iba pegado)", len(nuevo) == 147, str(len(nuevo)))
revisar("vale vista, dirección y fecha iguales aviso por aviso a la carga con Haiku del 20 de Octubre", nuevo == viejo,
        str([x for x in zip(nuevo, viejo) if x[0] != x[1]][:2]))
QA = ("SELECT a.orden, al.tipo, al.texto FROM alertas al JOIN avisos a ON a.id = al.aviso_id JOIN ediciones e ON e.id = a.edicion_id "
      "WHERE e.fecha = '2026-10-18' ORDER BY 1, 2, 3")
revisar("alertas del 18 iguales a la carga con Haiku (salvo las respuestas del abogado y la regla del 24° Civil)",
        [x for x in _lee(c, QA) if not _DIC_NUEVO(x[0], x[2]) and not _ABOGADO_NUEVO(x[2]) and not _SEC_NUEVO(x[0], x[2]) and x[0] not in _oF]
        == sorted(_tr(x) for x in ref.execute(QA).fetchall() if not _DIC_VIEJO(x[0], x[2]) and not _ABOGADO_VIEJO(x[2]) and not _SEC_VIEJO(x[0], x[2]) and x[0] not in _oF and not _FALLA_IA(x[0], x[2]) and not _HORA_NUEVA(x[0], x[2])))
revisar("grupo 3. las 14 propiedades que ganan fecha tenían una alerta roja de falla de la IA y ya no la tienen",
        all(any(_FALLA_IA(o, x[2]) for x in ref.execute(QA) if x[0] == o) for o in _oG) and not any(_FALLA_IA(x[0], x[2]) for x in _lee(c, QA)))   # sorted porque el texto nuevo ordena distinto
_alF = lambda con: {o: sorted((t, x) for oo, t, x in _lee(con, QA) if oo == o) for o in sorted(_oF)}
_SIN_FECHA = ("revisar_lectura", "No se encontró la fecha del remate.")
# 11 de Noviembre (noche). El 75 escribe "a las 09,00 horas" y ahora la hora con coma se lee, así que ya no queda la alerta de hora.
_CAMBIO_F = {75: None,
             143: ("error_escritura", "El aviso no dice el año del remate (20 octubre). Se tomó 2026 porque es la primera vez que ese día ocurre desde la edición del diario."),
             82: None}
_ROJO_SIN_FECHA = lambda x: x[0] == "revisar_lectura" and x[1].startswith("Límite del programa. El programa no encontró la fecha del remate.")
revisar("avisos 75, 82 y 143 del 18. solo cambian la alerta de fecha no encontrada (por la de su lectura nueva) y, en el 82, el rojo del vale vista por falta de fecha",
        _alF(c) == {o: sorted([x for x in v if x != _SIN_FECHA and not (o == 82 and _ROJO_SIN_FECHA(x)) and not _FALLA_IA(o, x[1])] + ([_CAMBIO_F[o]] if _CAMBIO_F[o] else [])) for o, v in _alF(ref).items()}
        and all(_SIN_FECHA in v for v in _alF(ref).values()) and any(_ROJO_SIN_FECHA(x) for x in _alF(ref)[82]), str(_alF(c))[:600])
revisar("24° Civil. cada alerta de regla no encontrada del 24° se cambió por la de la secretaria", len(_r24) > 0 and
        sum(1 for x in ref.execute(QA) if _SEC_VIEJO(x[0], x[2]) and x[2] == _VV_VIEJO) == sum(1 for x in _lee(c, QA) if _SEC_NUEVO(x[0], x[2]) and x[2] in _VV_TRIB),
        str(sorted(_r24)))
revisar("las alertas que se sacaron de la referencia son solo de las preguntas 2, 4, 5 y 11, y hay una recomendación por cada pregunta 5",
        sum(1 for x in ref.execute(QA) if x[2] == "Fecha del vale vista provisoria. Depende de la pregunta 5 al abogado.") + 1      # + el 91 del grupo 3
        == sum(1 for x in _lee(c, QA) if _ABOGADO_NUEVO(x[2])))
# CORRECCIÓN del 21 de Octubre. Antes se comparaba el total de cambios de las dos bases, y eso dependía de lo cargado antes del 18
# en interfaz_prueba.db (que se rehízo con el descarte de tribunales no civiles y pasó de 8 a 7). Ahora se comparan solo los
# cambios que nacen con la edición del 18 de Octubre, que es lo que esta prueba carga.
QC = ("SELECT k.campo, k.valor_anterior, k.valor_nuevo FROM cambios k JOIN remates r ON r.id = k.remate_nuevo JOIN avisos a ON a.id = r.aviso_id "
      "JOIN ediciones e ON e.id = a.edicion_id WHERE e.fecha = '2026-10-18' ORDER BY 1, 2, 3")
revisar("cambios que nacen con el 18 de Octubre iguales a la carga con Haiku", c.execute(QC).fetchall() == ref.execute(QC).fetchall(),
        f"{c.execute(QC).fetchall()} {ref.execute(QC).fetchall()}")
ref.close()

S.leidas.clear()
r = N.actualizar(base, "2026-10-19", S, raiz=tmp, base_real=BASE_REAL, conf=CONF)
revisar("segunda vez no carga nada de nuevo", r["ok"] and r["cargadas"] == [] and r["retomadas"] == [], str(r))
# 14 de Diciembre (Diego). La marca de una edición ya cargada y sana no se pide (cada una tardaba 0,6 segundos). Solo la del 19,
# que la nube no pudo leer y no está en el PC, se vuelve a pedir para avisarlo.
revisar("tiempo. no pide la marca de la edición ya cargada, solo la que falta", S.leidas == ["marcas/2026-10-19.json"], str(S.leidas))

# Retomar. Una edición local incompleta cuya marca ya dice listo se termina con lo guardado. Se usa el 15 de Octubre, que en la
# base original está completo (estado ok). El 17 no sirve, porque de verdad le faltan lecturas de Haiku (3 de 123).
c.execute("UPDATE ediciones SET estado = 'con_alarmas', alarmas = 'Vale vista. 1 de 99 avisos quedaron sin leer por la IA. "
          "Se puede retomar sin volver a leer el Mercurio.' WHERE fecha = '2026-10-15'"); c.commit()
S.a["marcas/2026-10-15.json"] = json.dumps({"fecha": "2026-10-15", "estado": "listo"}).encode()
S.leidas.clear()
r = N.actualizar(base, "2026-10-19", S, raiz=tmp, base_real=BASE_REAL, conf=CONF)
revisar("tiempo. la marca de una edición cargada con alarma sí se pide, para retomarla", "marcas/2026-10-15.json" in S.leidas, str(S.leidas))
al = c.execute("SELECT alarmas FROM ediciones WHERE fecha = '2026-10-15'").fetchone()[0]
revisar("edición incompleta con marca listo se retoma y queda sin la alarma del vale vista", r["retomadas"] == ["2026-10-15"]
        and not (al or "").startswith("Vale vista."), str(r) + " " + str(al))
c.close()

# Errores y candados
class Caida(Supa):
    def listar(self, pref): raise OSError("[Errno 11001] getaddrinfo failed")
r = N.actualizar(base, "2026-10-19", Caida({}), raiz=tmp, base_real=BASE_REAL, conf=CONF)
revisar("sin internet no se cae y lo dice en palabras simples", not r["ok"] and "internet" in (r["error"] or ""), str(r))
# F3-03 (4 de Noviembre). Los errores de Actualizar también quedan anotados (con pythonw el stderr es logs/servidor.log),
# el general y el de una edición, y la página recibe el mismo texto de siempre.
class FallaBajar(Supa):
    def bajar(self, r, local): raise PermissionError(13, "Acceso denegado", str(local))
def con_registro(f):
    viejo, sys.stderr = sys.stderr, io.StringIO()
    try:
        return f(), sys.stderr.getvalue()
    finally:
        sys.stderr = viejo
r, reg = con_registro(lambda: N.actualizar(base, "2026-10-19", Caida({}), raiz=tmp, base_real=BASE_REAL, conf=CONF))
revisar("F3-03. el error general de Actualizar queda anotado y la página recibe el mismo texto",
        "error en Actualizar" in reg and "getaddrinfo" in reg and not r["ok"] and "internet" in (r["error"] or ""), reg[-200:])
_vacia = tmp / "vacia_f3_03.db"
r, reg = con_registro(lambda: N.actualizar(_vacia, "2026-10-19", FallaBajar({"marcas/2026-10-18.json": json.dumps({"fecha": "2026-10-18", "estado": "listo"}).encode()}),
                                           raiz=tmp / "raiz_f3_03", base_real=BASE_REAL, conf=CONF))
revisar("F3-03. el error de una edición queda anotado con el día en palabras y la edición sigue avisada en la página",
        "error en Actualizar, edición del domingo 18 de Octubre" in reg and "PermissionError" in reg
        and any("no se pudo cargar" in x and "PermissionError" in x for x in r["problemas"]), reg[-300:] + str(r["problemas"]))
r = N.actualizar(base, "2026-10-19", None, raiz=tmp, base_real=BASE_REAL, conf={})
revisar("sin la clave de Supabase en config.py lo dice", not r["ok"] and "config.py" in (r["error"] or ""), str(r))
r = N.actualizar(BASE_REAL, "2026-10-19", S, raiz=tmp, base_real=BASE_REAL, conf=CONF)
revisar("candado de la base real. sin aprobación no carga y lo explica", r["bloqueo"] and not r["cargadas"], str(r))
revisar("la base real de mentira ni siquiera se creó", not BASE_REAL.exists())

shutil.rmtree(tmp, ignore_errors=True)
revisar("candado. ia_respuestas del proyecto sin cambios (no llamó a Haiku)",
        antes_ia == sorted(p.name for p in (RAIZ / "ia_respuestas").rglob("*.json")))
revisar("capturas del proyecto sin cambios", antes_cap == sorted(p.name for p in (RAIZ / "capturas").iterdir()))
revisar("agendar_remates.db del proyecto no se tocó", (REAL_DEL_PROYECTO.stat().st_mtime if REAL_DEL_PROYECTO.exists() else None) == real_antes)
# F2-08 (1 de Noviembre). Una captura a medias (solo navegacion.json, como tras un corte de luz al extraer) se vuelve a bajar,
# un zip dañado en la nube no bloquea a la edición siguiente y solo un error de red dice "internet". Antes la captura a medias
# bloqueaba todas las actualizaciones con "No se pudo conectar con Supabase. Revisa que el PC tenga internet."
t8 = Path(tempfile.mkdtemp())
b8 = t8 / "p8.db"; shutil.copy(RAIZ / "interfaz_prueba_antes_18oct.db", b8)
(t8 / "capturas" / "2026-10-18").mkdir(parents=True)
shutil.copy(RAIZ / "capturas" / "2026-10-18" / "navegacion.json", t8 / "capturas" / "2026-10-18" / "navegacion.json")
C8 = {"url": "x", "clave": "x", "aprobada": False}
S8 = Supa({"marcas/2026-10-18.json": b'{"estado": "listo"}', "capturas/2026-10-18.zip": zip_de(RAIZ / "capturas" / "2026-10-18", RAIZ)})
r8 = N.actualizar(b8, "2026-10-18", S8, raiz=t8, base_real=t8 / "x.db", conf=C8)
revisar("F2-08. la captura a medias se vuelve a bajar y la edición entra", r8["ok"] and r8["cargadas"] == ["2026-10-18"]
        and S8.bajadas == ["capturas/2026-10-18.zip"] and N.captura_completa(t8 / "capturas" / "2026-10-18", "2026-10-18"), str(r8))
b9 = t8 / "p9.db"; shutil.copy(RAIZ / "interfaz_prueba_antes_18oct.db", b9)
t9 = t8 / "raiz9"; t9.mkdir()
S9 = Supa({"marcas/2026-10-18.json": b'{"estado": "listo"}', "marcas/2026-10-21.json": b'{"estado": "listo"}',
           "capturas/2026-10-18.zip": b"esto no es un zip", "capturas/2026-10-21.zip": zip_de(RAIZ / "capturas" / "2026-10-21", RAIZ)})
r9 = N.actualizar(b9, "2026-10-21", S9, raiz=t9, base_real=t8 / "x.db", conf=C8)
revisar("F2-08. un zip dañado avisa esa edición sin culpar a internet y la siguiente entra igual",
        r9["ok"] and r9["cargadas"] == ["2026-10-21"] and len(r9["problemas"]) == 1 and "incompleta o dañada" in r9["problemas"][0]
        and "internet" not in r9["problemas"][0] and not (t9 / "capturas" / "2026-10-18").exists(), str(r9))
import urllib.error
revisar("F2-08. un error de red sí dice internet y un archivo que falta no",
        "internet" in N.texto_error(urllib.error.URLError("sin red")) and "internet" not in N.texto_error(FileNotFoundError(2, "No such file")))
# 22 de Diciembre (auditoría). Una edición que quedó con 0 avisos se vuelve a cargar cuando la nube ya la leyó bien (17 de Diciembre).
bv = t8 / "pv.db"; shutil.copy(RAIZ / "interfaz_prueba_antes_18oct.db", bv); tv = t8 / "raizv"
(tv / "capturas" / "2026-10-18").mkdir(parents=True)
_nv = json.loads((RAIZ / "capturas" / "2026-10-18" / "navegacion.json").read_text(encoding="utf-8")); _nv.update(rollos=[], paginas_con_remates=[])
(tv / "capturas" / "2026-10-18" / "navegacion.json").write_text(json.dumps(_nv), encoding="utf-8")
SV_ = Supa({"marcas/2026-10-18.json": b'{"estado": "sin_remates", "paginas": 0}', "capturas/2026-10-18.zip": b"x"})
rv1 = N.actualizar(bv, "2026-10-18", SV_, raiz=tv, base_real=t8 / "x.db", conf=C8)
_nav = lambda: (lambda k: (k.execute("SELECT COUNT(*) FROM avisos a JOIN ediciones e ON e.id = a.edicion_id WHERE e.fecha = '2026-10-18'").fetchone()[0],
                           k.execute("SELECT COUNT(*) FROM ediciones WHERE fecha = '2026-10-18'").fetchone()[0]))(sqlite3.connect(bv))
revisar("vacía. la edición sin remates queda en la base con 0 avisos", rv1["cargadas"] == ["2026-10-18"] and _nav() == (0, 1), str((rv1, _nav())))
rv2 = N.actualizar(bv, "2026-10-18", SV_, raiz=tv, base_real=t8 / "x.db", conf=C8)
revisar("vacía. mientras la nube siga sin avisos no se recarga", rv2["cargadas"] == [] and _nav() == (0, 1), str(rv2))
# 1 de Enero de 2027. La nube confirma que ese día no hubo remates. La franja ámbar se apaga sola, una sola recarga y sin avisos en rojo.
from motor.sincronizacion import estado_sincronizacion as _es
_fr = lambda: (lambda e: (e["franja_negra"], e["franja_ambar"]))(_es(sqlite3.connect(bv), "2026-10-18"))
revisar("sin remates. antes de confirmar sale la franja ámbar", any("18 de Octubre" in x for x in _fr()[1]), str(_fr()))
_nc = dict(_nv, leida_en="2026-10-19T08:36:00", alarmas=[], pistas_remates=[], paginas_leidas=sum(int(str(v).split("n=")[-1]) for v in _nv["cuerpos"].values() if str(v).startswith("2026/10/18")))
_bz = io.BytesIO()
with zipfile.ZipFile(_bz, "w") as _z:
    _z.writestr("capturas/2026-10-18/navegacion.json", json.dumps(_nc))
SV_.a.update({"marcas/2026-10-18.json": b'{"estado": "listo", "avisos": 0, "sin_remates_confirmado": true}', "capturas/2026-10-18.zip": _bz.getvalue()})
rc1 = N.actualizar(bv, "2026-10-18", SV_, raiz=tv, base_real=t8 / "x.db", conf=C8)
rc2 = N.actualizar(bv, "2026-10-18", SV_, raiz=tv, base_real=t8 / "x.db", conf=C8)
revisar("sin remates confirmado. se recarga una vez, sin problemas", rc1["cargadas"] == ["2026-10-18"] and rc1["problemas"] == [] and rc2["cargadas"] == [] and _nav() == (0, 1), str((rc1, rc2)))
revisar("sin remates confirmado. ninguna franja por ese día", not any("18 de Octubre" in x for x in _fr()[1]) and not any(x.startswith("Falta") and "18 de Octubre" in x for x in _fr()[0]), str(_fr()))
SV_.a.update({"marcas/2026-10-18.json": b'{"estado": "listo", "avisos": 145}', "capturas/2026-10-18.zip": zip_de(RAIZ / "capturas" / "2026-10-18", RAIZ)})
rv3 = N.actualizar(bv, "2026-10-18", SV_, raiz=tv, base_real=t8 / "x.db", conf=C8)
revisar("vacía. cuando la nube ya la leyó se baja la captura nueva y entran sus avisos", rv3["cargadas"] == ["2026-10-18"] and _nav() == (145, 1), str((rv3, _nav())))
shutil.rmtree(t8, ignore_errors=True)
print("\nRESULTADO.", "TODO OK" if not FALLAS else f"{len(FALLAS)} fallas")
sys.exit(1 if FALLAS else 0)
