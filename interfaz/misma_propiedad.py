"""Aviso "posible misma propiedad" (Diego, 28 de Diciembre). Se calcula al mostrar la ficha. No une ni separa nada en la base.

Dos casos, medidos en la base real con 64 ediciones y 1.188 propiedades.
- Partida. La misma propiedad quedó en dos fichas y la agenda sigue solo una. 11 causas. Mismo rol y año, y además la misma dirección, o la
  misma inscripción cuando cada aviso trae una sola propiedad, o el mismo mínimo con la misma fecha y hora.
  Dos remates de un mismo aviso son propiedades distintas y nunca se avisan. Dos avisos distintos de un mismo día con igual mínimo suelen ser
  propiedades distintas (C-11447-2025, 6 departamentos). Si dos fichas salieron alguna vez en la misma edición, solo cuenta la dirección o la
  inscripción.
- Fundida. Una ficha junta avisos con inscripciones que no se parecen en nada. 1 caso (C-2860-2025, departamentos 610 y 1713).
"""
from motor.numeros_texto import palabras_a_cifras
from motor.republicaciones import fecha_legible, huella

INICIO = "Posible misma propiedad. "
INICIO_OTRA = "Posible otra propiedad en la misma ficha. "
_Q = ("SELECT r.bien_id, a.id, e.fecha, a.tribunal, r.fecha_remate, r.hora_remate, r.minimo_monto, r.direccion, "
      "(SELECT GROUP_CONCAT(c.valor, '|') FROM citas c WHERE c.aviso_id = a.id AND c.campo = 'inscripcion'), "
      "(SELECT COUNT(*) FROM remates x WHERE x.aviso_id = a.id) "
      "FROM remates r JOIN avisos a ON a.id = r.aviso_id JOIN ediciones e ON e.id = a.edicion_id "
      "WHERE a.filtro_estado <> 'descartado' AND r.bien_id IS NOT NULL ")
_BIEN, _AVISO, _ED, _TRIB, _FECHA, _HORA, _MIN, _DIR, _INS, _N = range(10)


def _inscripciones(p):
    """'fojas 82686 n 116606 2010' da 'fojas 82686 n 116606'. Sin el año, que los avisos traen mal escrito (C-6648-2025)."""
    return {" ".join(v.split()[:4]) for v in (p[_INS] or "").split("|") if v}


def _direccion(p):
    return huella(palabras_a_cifras(p[_DIR])) if p[_DIR] else None


def _se_parecen(p, q, juntas):
    if _direccion(p) and _direccion(p) == _direccion(q):
        return True
    if p[_N] == q[_N] == 1 and _inscripciones(p) & _inscripciones(q):
        return True
    return bool(not juntas and p[_MIN] and p[_FECHA] and (p[_MIN], p[_FECHA], p[_HORA]) == (q[_MIN], q[_FECHA], q[_HORA]))


def alertas_misma_propiedad(con, bien_id, aviso_id, rol, anio) -> list:
    """Textos para la ficha de ese aviso. Lista vacía casi siempre."""
    if not (bien_id and rol and anio):
        return []
    grupos = {}
    for p in con.execute(_Q + "AND a.rol = ? AND a.anio = ? ORDER BY e.fecha, r.id", (rol, anio)):
        grupos.setdefault(p[_BIEN], []).append(p)
    mias, out = grupos.pop(bien_id, []), []
    avisos = {p[_AVISO] for p in mias}
    for otro, ps in grupos.items():
        juntas = bool({p[_ED] for p in mias} & {q[_ED] for q in ps})
        if avisos & {q[_AVISO] for q in ps} or not any(_se_parecen(p, q, juntas) for p in mias for q in ps):
            continue
        u = ps[-1]
        agendada = con.execute("SELECT 1 FROM agenda WHERE bien_id = ?", (otro,)).fetchone()
        out.append(f"{INICIO}El mismo rol tiene otra ficha, del aviso del {fecha_legible(u[_ED])}, en {u[_TRIB] or 'un tribunal que no se pudo leer'}, "
                   + (f"con remate el {fecha_legible(u[_FECHA])}" if u[_FECHA] else "sin fecha de remate") + (f", {u[_DIR]}" if u[_DIR] else "") + ". "
                   + ("Esa es la que tienes en el calendario. " if agendada else "")
                   + "Si es la misma, un cambio publicado en una no aparece en la otra. Compara los dos avisos.")
    este = next((p for p in mias if p[_AVISO] == aviso_id), None)
    if este and _inscripciones(este):
        for q in reversed(mias):
            if q[_ED] != este[_ED] and _inscripciones(q) and not _inscripciones(q) & _inscripciones(este) and _direccion(q) != _direccion(este):
                out.append(f"{INICIO_OTRA}El aviso del {fecha_legible(q[_ED])} trae otra inscripción" + (f" y otra dirección, {q[_DIR]}" if q[_DIR] else "")
                           + ". Los cambios que muestra el programa entre esos avisos pueden ser de dos propiedades distintas.")
                break
    return out
