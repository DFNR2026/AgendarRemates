"""Feriados calculados por ley (db\\feriados_calculo\\calcular_feriados.py, 17 de Octubre). Sin internet.
1. Las reglas reproducen la lista OFICIAL de 2026 (feriados.cl) fecha por fecha.
2. El traslado al lunes calza con casos reales de años anteriores.
3. db\\feriados_2027.csv es exactamente lo que da el cálculo y, desde el 21 de Diciembre de 2026, es la lista oficial (17 feriados).
Correr desde D:\\Agendar_Remates con. python -m pruebas.test_feriados
"""
import csv, datetime as dt, sys
from pathlib import Path
RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "db" / "feriados_calculo"))
from calcular_feriados import feriados, a_lunes, pascua, CASOS_LUNES

FALLAS = []
def revisar(nombre, cond, detalle=""):
    print(("OK    " if cond else "FALLA ") + nombre, detalle)
    if not cond: FALLAS.append(nombre)

leer = lambda a: [(r["fecha"], r["nombre"], r["fuente"]) for r in csv.DictReader(open(RAIZ / "db" / f"feriados_{a}.csv", encoding="utf-8"))]
of26 = [(f, n) for f, n, _ in leer(2026)]
calc26 = [(d.isoformat(), n) for d, n in feriados(2026)]
revisar("las reglas reproducen los 16 feriados oficiales de 2026", of26 == calc26, str(set(of26) ^ set(calc26)))
revisar("traslado al lunes igual a los casos reales", all(a_lunes(dt.date.fromisoformat(k)).isoformat() == v for k, v in CASOS_LUNES.items()))
revisar("Pascua 2024 a 2027", [pascua(a).isoformat() for a in (2024, 2025, 2026, 2027)] == ["2024-03-31", "2025-04-20", "2026-04-05", "2027-03-28"])
f27 = leer(2027)
revisar("feriados_2027.csv es exactamente el cálculo", [(f, n) for f, n, _ in f27] == [(d.isoformat(), n) for d, n in feriados(2027)])
# 21 de Diciembre de 2026 (Diego). La lista oficial de 2027 trae 17 feriados (El Desconcierto y Meganoticias). El cálculo dejaba fuera el
# viernes 17 de septiembre (Ley 20.983, el 18 y el 19 caen sábado y domingo). Fechas copiadas de esa lista.
OF27 = ["2027-01-01", "2027-03-26", "2027-03-27", "2027-05-01", "2027-05-21", "2027-06-21", "2027-06-28", "2027-07-16", "2027-08-15",
        "2027-09-17", "2027-09-18", "2027-09-19", "2027-10-11", "2027-10-31", "2027-11-01", "2027-12-08", "2027-12-25"]
revisar("feriados_2027.csv es la lista oficial de 17 feriados", [x[0] for x in f27] == OF27, str(set(x[0] for x in f27) ^ set(OF27)))
revisar("feriados_2027.csv ya no está marcado como PROVISORIO", not any(x[2].startswith("PROVISORIO") for x in f27) and len(f27) == 17)
revisar("el cálculo da el viernes 17 de septiembre de 2027 y no inventa uno en 2026", dt.date(2027, 9, 17) in [d for d, _ in feriados(2027)]
        and dt.date(2026, 9, 17) not in [d for d, _ in feriados(2026)])
# La alarma de la base avisa los feriados provisorios (y sigue avisando los que faltan)
import tempfile
sys.path.insert(0, str(RAIZ))
from db.crear_base import crear, aviso_feriados
with tempfile.TemporaryDirectory() as tmp:
    con = crear(Path(tmp) / "f.db")
    revisar("con la lista oficial de 2027 ya no hay aviso de provisorios", aviso_feriados(con, dt.date(2026, 12, 21)) == "", aviso_feriados(con, dt.date(2026, 12, 21)))
    # Desde aquí se prueba la regla del aviso con 2027 marcado a mano como provisorio, en la base de prueba.
    con.execute("UPDATE feriados SET fuente = 'PROVISORIO prueba' WHERE fecha LIKE '2027%'")
    # CORRECCIÓN del 5 de Noviembre (pedido de Diego). Antes el aviso de 2027 provisorio salía desde octubre de 2026 y
    # estorbaba. Ahora sale desde el 20 de diciembre del año anterior hasta que se cargue la lista oficial.
    al = aviso_feriados(con, dt.date(2026, 10, 17))
    revisar("en octubre de 2026 todavía no avisa que 2027 es provisorio", al == "", al)
    al = aviso_feriados(con, dt.date(2026, 12, 19))
    revisar("el 19 de diciembre de 2026 todavía no avisa", al == "", al)
    al = aviso_feriados(con, dt.date(2026, 12, 20))
    revisar("desde el 20 de diciembre de 2026 avisa que 2027 es provisorio", al == "Los feriados de 2027 son provisorios (calculados por ley). Reemplázalos por la lista oficial cuando se publique", al)
    al = aviso_feriados(con, dt.date(2027, 3, 2))
    revisar("en marzo de 2027 sigue avisando mientras no esté la lista oficial", al.startswith("Los feriados de 2027 son provisorios"), al)
    al = aviso_feriados(con, dt.date(2027, 12, 5))
    revisar("en diciembre de 2027 avisa que falta 2028 y que 2027 es provisorio", al.startswith("Faltan los feriados de 2028. Los feriados de 2027 son provisorios"), al)
    con.close()
print("\nRESULTADO.", "TODO OK" if not FALLAS else f"{len(FALLAS)} fallas")
sys.exit(1 if FALLAS else 0)
