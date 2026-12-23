"""Extracción por código de los datos de formato fijo de un aviso (parte 3.6).
Cada valor sale con la frase exacta del aviso de donde se sacó (cita). Si el código no está seguro, deja el valor
vacío y agrega una alerta. Nunca adivina.

Etapa 1. Fecha y hora del remate.
"""
import datetime as dt
import re

_NOMBRE_MES = ["Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio", "Julio", "Agosto", "Septiembre", "Octubre", "Noviembre", "Diciembre"]


def fecha_palabras(f: str) -> str:
    """'2026-05-26' da '26 de Mayo de 2026'. Los meses nunca en número en lo que ve Diego (pedido del 15 de Octubre)."""
    a, m, d = f[:10].split("-")
    return f"{int(d)} de {_NOMBRE_MES[int(m) - 1]} de {a}"


MESES = {"enero": 1, "febrero": 2, "marzo": 3, "abril": 4, "mayo": 5, "junio": 6, "julio": 7, "agosto": 8,
         "septiembre": 9, "setiembre": 9, "octubre": 10, "noviembre": 11, "diciembre": 12}
_MES = "|".join(MESES)
_DIA_SEM = r"(?:lunes|martes|mi[eé]rcoles|jueves|viernes|s[aá]bado|domingo)\s+"
# "6 de noviembre de 2026", "3 noviembre 2026", "05 de noviembre del año 2026", "29 de Octubre 2026"
# 10 de Noviembre. El día puede venir pegado a la palabra anterior ("rematará19 noviembre 2026", C-23164-2024 del 10° Civil, 24 al 27
# de Octubre). Por eso antes del día solo se exige que no haya otro dígito, y no un corte de palabra. Medido en 2.138 avisos, cambian 4.
# 10 de Noviembre. El día puede traer el signo de ordinal ("próximo 1° de Diciembre de 2026", C-316-2024 del 11° Civil, 9 y 10 de Noviembre).
# 11 de Noviembre. También el año escrito con punto ("14 de octubre del 2.026", aviso del 10 de Octubre). Solo la forma 2.0xx.
FECHA_TEXTO = re.compile(rf"(?<!\d)(\d{{1,2}})[°º]?\s+(?:de\s+)?({_MES})\s*,?\s+(?:de\s+|del\s+)?(?:a[ñn]o\s+(?:de\s+)?)?(\d{{4}}|2\.0\d\d)\b", re.I)
# 10 de Noviembre (decisión de Diego). Fecha sin año ("el día 19 de noviembre a las 13:00 horas", C-6843-2024 del 10° Civil y C-8664-2025
# del 9° Civil) o con el año mal impreso ("25 de noviembre de 20026", C-10957-2025 del 12° Civil). Solo se usan si el aviso no trae
# ninguna fecha completa de remate. El año se toma de la primera vez que ese día ocurre desde la edición, así un remate de enero
# publicado en diciembre queda en enero del año siguiente. Siempre con alerta de error de escritura.
FECHA_SIN_ANIO = re.compile(rf"(?<!\d)(\d{{1,2}})[°º]?\s+(?:de\s+)?({_MES})\b(?!\s*,?\s+(?:de\s+|del\s+)?(?:a[ñn]o\s+(?:de\s+)?)?(?:\d{{4}}|2\.0\d\d))", re.I)
FECHA_ANIO_MALO = re.compile(rf"(?<!\d)(\d{{1,2}})[°º]?\s+(?:de\s+)?({_MES})\s*,?\s+(?:de\s+|del\s+)?(?:a[ñn]o\s+(?:de\s+)?)?(\d{{5,6}})\b", re.I)
# "11/11/2026", "27/10/ 2026"
FECHA_NUM = re.compile(r"\b(\d{1,2})/(\d{1,2})/\s?(\d{4})\b")
# "a las 13:15 horas", "13:45 hrs.", "a las 11.30 horas", "a las 11:00,", "A Las 15:05 Horas", "10:30 HRS"
# 11 de Noviembre. También la hora escrita con coma ("a las 10,00 horas", 27° Civil del 5 y 6 de Noviembre, "09,00 horas" del 18° Civil).
HORA = re.compile(r"(?:\ba(?:\s+las)?\s+)?\b(\d{1,2})[:.,]\s?(\d{2})(?:\b|(?=hrs?\b|horas\b))(?:\s*(?:horas|hrs?)\b\.?)?", re.I)
HORA_SIN_MINUTOS = re.compile(r"(?:\ba\s+las\s+)?(?<![\d:.,])\b(\d{1,2})\s*(?:horas|hrs?)\b\.?", re.I)
# Palabras que anuncian el remate
# 11 de Noviembre. Se agrega el infinitivo "rematar" ("se dispuso rematar el día 1 de diciembre de 2026", C-17087-2016 del 2° Civil).
# Sin él la fecha se tomaba del "remate" siguiente, que era la de la tasación. En todas las capturas cambian 6 textos y nada más.
# 10 de Noviembre. Se agrega "rematase" y "remátese" ("Rit N° C-10-2025, rematase el día 20 de Noviembre de 2026", Juzgado de Letras de Peñaflor).
VERBO = re.compile(r"\b(?:se\s+)?(?:rematar(?:[áa]n?)?|rem[aá]t[ae]se|remata|subastar[áa]n?|se\s+subasta|remate|subasta|llamado\s+con\s+fecha)(?![a-záéíóúñ_])", re.I)


def _fechas(texto):
    """Todas las fechas del aviso, en orden. (inicio, fin, AAAA-MM-DD, cita)."""
    out = []
    for m in FECHA_TEXTO.finditer(texto):
        try:
            d = dt.date(int(m.group(3).replace(".", "")), MESES[m.group(2).lower()], int(m.group(1)))
        except ValueError:
            continue
        out.append((m.start(), m.end(), d.isoformat(), m.group(0)))
    for m in FECHA_NUM.finditer(texto):
        try:
            d = dt.date(int(m.group(3)), int(m.group(2)), int(m.group(1)))
        except ValueError:
            continue
        out.append((m.start(), m.end(), d.isoformat(), m.group(0)))
    return sorted(out)


def _fechas_sin_anio(texto, fecha_edicion):
    """Fechas sin año o con el año mal impreso, con el año puesto por la regla de Diego. (inicio, fin, AAAA-MM-DD, cita, año impreso o None)."""
    ed = dt.date.fromisoformat(fecha_edicion)
    out = []
    for patron in (FECHA_SIN_ANIO, FECHA_ANIO_MALO):
        for m in patron.finditer(texto):
            for anio in (ed.year, ed.year + 1):
                try:
                    d = dt.date(anio, MESES[m.group(2).lower()], int(m.group(1)))
                except ValueError:
                    continue
                if d >= ed:
                    out.append((m.start(), m.end(), d.isoformat(), m.group(0), m.group(3) if patron is FECHA_ANIO_MALO else None))
                    break
    return sorted(out)


def _hora_tras(texto, desde, hasta):
    """Primera hora válida en texto[desde:hasta] que venga con 'a las' delante o 'horas/hrs' detrás."""
    for m in HORA.finditer(texto, desde, hasta):
        h, mi = int(m.group(1)), int(m.group(2))
        tiene_marca = m.group(0).lower().startswith("a") or re.search(r"(?:horas|hrs?)\.?$", m.group(0), re.I)
        if 0 <= h <= 23 and 0 <= mi <= 59 and tiene_marca:
            return f"{h:02d}:{mi:02d}", m.group(0).strip()
    # 11 de Noviembre. Si no hay hora con minutos, vale la hora sin minutos con "horas" o "hrs" detrás ("2026, 12 horas" del 23° Civil y
    # del 21 de Octubre aviso 51, "a las 12 hrs." del 9° y del 21° Civil). No vale si sigue un plazo ("13 horas de antelación").
    for m in HORA_SIN_MINUTOS.finditer(texto, desde, hasta):
        h = int(m.group(1))
        if 0 <= h <= 23 and not re.match(r"\s*(?:de\s+(?:anticipaci|antelaci)|antes)", texto[m.end():m.end() + 25], re.I):
            return f"{h:02d}:00", m.group(0).strip()
    return None, None


def fecha_y_hora(texto: str, fecha_edicion: str | None = None) -> dict:
    """Devuelve {'fecha_remate': {valor, cita}, 'hora_remate': {valor, cita}, 'alertas': [(tipo, texto)]}."""
    alertas = []
    fechas = _fechas(texto)
    # Fecha del remate. La primera fecha que aparece dentro de los 250 caracteres que siguen a un verbo de remate.
    candidatas = []
    for v in VERBO.finditer(texto):
        for ini, fin, valor, cita in fechas:
            if v.start() <= ini <= v.end() + 250:
                candidatas.append((ini, fin, valor, cita))
                break
    # También vale una fecha seguida de cerca (40 caracteres) por el verbo ("12/11/2026, 12:00 horas, se rematará", aviso 61 del 14-10).
    for v in VERBO.finditer(texto):
        for ini, fin, valor, cita in fechas:
            if fin <= v.start() <= fin + 40:
                candidatas.append((ini, fin, valor, cita))
    elegida = min(candidatas) if candidatas else None
    # Red de seguridad. Si hay fechas DISTINTAS que siguen de cerca (100 caracteres) a un verbo de remate,
    # el trozo puede traer dos avisos pegados. No se entrega fecha.
    cercanas = set()
    # Decisión de Diego del 18 de Octubre (opción C). Una fecha anterior a la edición (resolución, acta de la Corte o bases ya
    # dictadas) no puede ser la de otro remate vigente pegado, así que no cuenta. En las 10 ediciones capturadas la regla saltó
    # 10 veces. 2 eran pegados de verdad (Buin con Viña del Mar, ya separados por el cortador) y 8 falsas alarmas, 7 con fecha pasada.
    for v in VERBO.finditer(texto):
        for ini, fin, valor, cita in fechas:
            if v.end() <= ini <= v.end() + 100:
                # F2-02 (1 de Noviembre). Una fecha que viene después de "entregado" o "entregar" es la entrega del vale vista,
                # no otro remate ("del mínimo del remate, el que deberá ser entregado ... el miércoles 09/12/2026", C-5618-2025,
                # 25 al 28 de Octubre, y "deberá ser entregado ... el día 26 de octubre", C-4265-2021 del 06-10). En 24 ediciones
                # eran los 5 falsos pegados. En los 6 pegados reales esa palabra no está entre el verbo y la fecha.
                # 22 de Diciembre (auditoría). Tampoco cuenta la que sigue a "con indicación del tomador" (23° Civil, C-17726-2024, "deberán
                # acompañar vale vista ... del remate, con indicación del tomador, en dependencias del Tribunal el día 30 de noviembre").
                if not (fecha_edicion and valor < fecha_edicion) and not re.search(r"entreg|del\s+tomador", texto[v.end():ini], re.I):
                    cercanas.add(valor)
                break
    resultado = {"fecha_remate": {"valor": None, "cita": None}, "hora_remate": {"valor": None, "cita": None}, "alertas": alertas}
    if len(cercanas) > 1:
        # fechas con el mes en palabras (marcha blanca del 17 de Octubre, salían como 2026-10-27)
        alertas.append(("revisar_lectura", f"El trozo trae más de una fecha de remate ({', '.join(fecha_palabras(x) for x in sorted(cercanas))}). Puede tener dos avisos pegados."))
        return resultado
    if not elegida:
        # 10 de Noviembre. Segunda pasada, solo si la primera no encontró nada. Hay avisos que dan la fecha y recién después
        # nombran el remate ("ha fijado audiencia para el día 24 de noviembre de 2026, a las 13:00 horas, con el objeto de
        # subastar", C-35144-2017 del 20° Civil, y "Con fecha martes 26 de enero del año 2027, a las 13:00 horas, se llevará a
        # efecto la subasta", C-10624-2025 del 1° Civil). Vale una fecha seguida por el verbo hasta 80 caracteres después. Una
        # fecha anterior a la edición no cuenta (es una resolución o un trámite ya hecho).
        lejos = [(ini, fin, valor, cita) for v in VERBO.finditer(texto) for ini, fin, valor, cita in fechas
                 if fin <= v.start() <= fin + 80 and not (fecha_edicion and valor < fecha_edicion)]
        elegida = min(lejos) if lejos else None
    if not elegida and fecha_edicion:
        # Tercera pasada (decisión de Diego del 10 de Noviembre). Fecha sin año o con el año mal impreso, con las mismas distancias
        # al verbo. Una fecha que viene después de "entregar" es la del vale vista y no cuenta (igual que F2-02).
        sin = [(ini, fin, valor, cita, malo) for v in VERBO.finditer(texto) for ini, fin, valor, cita, malo in _fechas_sin_anio(texto, fecha_edicion)
               if (v.start() <= ini <= v.end() + 250 and not re.search(r"entreg", texto[v.end():ini], re.I)) or fin <= v.start() <= fin + 80]
        if sin:
            ini, fin, valor, cita, malo = min(sin)
            elegida = (ini, fin, valor, cita)
            en_curso = re.match(r"\s*,?\s*(?:de|del)\s+(?:presente\s+)?(?:a[ñn]o\s+en\s+curso|presente\s+a[ñn]o)", texto[fin:fin + 40], re.I)
            porque = "porque es la primera vez que ese día ocurre desde la edición del diario"
            if not en_curso:      # 22 de Diciembre (auditoría). "15 de diciembre del año en curso" sí dice el año
                alertas.append(("error_escritura", f"El aviso imprime mal el año del remate ({cita}). Se tomó {valor[:4]} {porque}." if malo else
                                f"El aviso no dice el año del remate ({cita}). Se tomó {valor[:4]} {porque}."))
    if not elegida:
        alertas.append(("revisar_lectura", "No se encontró la fecha del remate."))
        return resultado
    ini, fin, valor, cita = elegida
    if fecha_edicion and valor < fecha_edicion:
        # 11 de Noviembre (decisión de Diego). Resguardo. Una fecha anterior a la edición no se toma en silencio si el aviso trae otra
        # fecha futura con su hora, que no sea de la entrega del vale vista. Se toma la futura y queda una alerta roja que nombra la
        # descartada. Nació de C-17087-2016 del 2° Civil, donde se tomaba la fecha del informe de tasación. En todas las capturas
        # salta 0 veces con el verbo rematar ya agregado. Una fecha del aviso mal impresa y sin otra fecha futura sigue como antes.
        otras = [(i, f, v, c) for i, f, v, c in fechas if v >= fecha_edicion and _hora_tras(texto, f, f + 80)[0]
                 and not re.search(r"entreg|present", texto[max(0, i - 120):i], re.I)]
        if otras:
            alertas.append(("revisar_lectura", f"El aviso trae una fecha anterior a la edición ({fecha_palabras(valor)}) donde se esperaba la del remate. "
                            f"Se tomó la fecha futura con hora ({fecha_palabras(otras[0][2])}). Revisa el aviso."))
            ini, fin, valor, cita = otras[0]
    resultado["fecha_remate"] = {"valor": valor, "cita": cita}
    if ini > 0 and texto[ini - 1].isalpha():
        # 10 de Noviembre. Diego quiere ver todo error de escritura del aviso, aunque sea menor.
        alertas.append(("detalle_menor", f"El aviso imprime el día del remate pegado a la palabra anterior ({texto[max(0, ini - 8):fin].strip()})."))
    # 22 de Diciembre (auditoría). Diego quiere ver toda contradicción del aviso. "jueves 16 de noviembre del año 2026" (C-15089-2012) es lunes.
    dia = re.search(r"\b(lunes|martes|mi[eé]rcoles|jueves|viernes|s[aá]bado|domingo)\s*,?\s*(?:d[ií]a\s+)?$", texto[max(0, ini - 25):ini], re.I)
    if dia:
        nombres = ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"]
        real = nombres[dt.date.fromisoformat(valor).weekday()]
        dicho = dia.group(1).lower().replace("miercoles", "miércoles").replace("sabado", "sábado")
        if dicho != real:
            alertas.append(("contradiccion", f"El aviso dice que el remate es el {dicho} {fecha_palabras(valor)}, pero ese día es {real}. Confirma la fecha en el tribunal."))
    if fecha_edicion and valor < fecha_edicion:
        alertas.append(("error_escritura", f"La fecha del remate ({fecha_palabras(valor)}) es anterior a la edición del diario ({fecha_palabras(fecha_edicion)})."))
    h, hc = _hora_tras(texto, fin, fin + 80)
    if h is None:
        h, hc = _hora_tras(texto, max(0, ini - 80), ini)
    if h is None:
        alertas.append(("revisar_lectura", "No se encontró la hora del remate junto a la fecha."))
    resultado["hora_remate"] = {"valor": h, "cita": hc}
    return resultado


# --- Etapa 2. Mínimo y costas -----------------------------------------------------------------------------
MINIMO = re.compile(r"m[ií]nimo", re.I)
# Una mención de "mínimo" que pertenece a la garantía o a las alzas no es el mínimo del remate
_NO_ES_MINIMO = re.compile(r"(?:%[^%]{0,15}|sobre\s+el\s+|conforme\s+al\s+|equivalente\s+al\s+)$", re.I)
_PESOS = r"\$\s?(\d{1,3}(?:\s?\.\s?\d{3})+|\d+)"      # también "$ 140.000 .813" (22 de Diciembre, C-2285-2020)
# 22 de Diciembre (auditoría). También "1.701, 851272" (espacio después de la coma) y "1599.29948" (punto en vez de coma, con más de
# tres dígitos detrás, que nunca es un separador de miles). Antes se leían 851.272 UF y 29.948 UF sin ninguna alerta.
_NUM_UF = r"(\d{1,4}\.\d{4,}(?!\d)|\d{1,3}(?:\.\d{3})+(?!\d)(?:\s?,\s?\d+)?|\d+(?:\s?,\s?\d+)?)"
_PUNTO_DECIMAL = re.compile(r"\d{1,4}\.\d{4,}")
MONTO = re.compile(
    rf"(\$\s?)?{_NUM_UF}\s*\.?-?\s*(?:UF\b|U\.\s?F\b\.?|unidad(?:es)?\s+(?:de\s+)?fomento)"     # 355,969402 unidades de fomento / 1.100 UF / "$1.771,0860.- Unidades de Fomento" (signo $ por error)
    rf"|\bU\.?F\.?\s*{_NUM_UF}"                                                    # UF 2.824.- y "U.F. 784,4309" (22 de Diciembre)
    rf"|{_PESOS}", re.I)                                                          # $ 17.364.913
_ETIQUETA = re.compile(r"\b(oficina|lote|departamento|depto|casa|local|bodega|estacionamiento|parcela|sitio)\s*(?:N[°º]?\s*)?(\d{1,2}\.\d{3}(?!\d)|\d+[A-Za-z]?)\b", re.I)   # "Departamento N° 1.714" (22 de Diciembre)


def _a_numero(m):
    """(monto, moneda, signo_pesos_en_uf). Grupos. 1 signo $ antes de UF, 2 número UF, 3 número tras 'UF', 4 pesos."""
    if m.group(4):
        return float(re.sub(r"[.\s]", "", m.group(4))), "CLP", False
    txt = re.sub(r"\s", "", m.group(2) or m.group(3))
    if _PUNTO_DECIMAL.fullmatch(txt):
        return float(txt), "UF", bool(m.group(1))
    return float(re.sub(r"\s", "", txt).replace(".", "").replace(",", ".")), "UF", bool(m.group(1))


def _costas(texto, desde):
    """Costas que siguen al mínimo. Montos en pesos entre el último 'más' y la palabra 'costas' (hasta 250 caracteres),
    más una segunda parte 'y $ X ... costas' pegada a la primera (costas procesales y personales)."""
    fin_busqueda = desde + 250
    c = re.search(r"costas", texto[desde:fin_busqueda], re.I)
    if not c:
        return None, None
    pos_costas = desde + c.start()
    mas = [x for x in re.finditer(r"\bm[aá]s\b", texto[desde:pos_costas], re.I)]
    if not mas:
        return None, None
    ini = desde + mas[-1].start()
    fin = pos_costas + len("costas")
    montos = [float(re.sub(r"[.\s]", "", x.group(1))) for x in re.finditer(_PESOS, texto[ini:pos_costas])]
    if not montos:
        # la palabra costas va antes del monto ("más las costas procesales y personales que corresponden a la suma de $ 1.315.000")
        # 22 de Diciembre (auditoría). También "más las costas calculadas en el proceso de $ 760.100" (C-10624-2025 del 1° Civil)
        alreves = re.match(rf"[^.$]{{0,90}}?\s(?:de|a|por)\s+{_PESOS}", texto[fin:fin + 130], re.I)
        if alreves:
            montos = [float(re.sub(r"[.\s]", "", alreves.group(1)))]
            fin = fin + alreves.end()
            return sum(montos), texto[ini:fin]
    seg = re.match(rf"[^$]{{0,40}}?\by\s+{_PESOS}[^$]{{0,40}}?costas", texto[fin:fin + 120], re.I)
    if seg:
        montos.append(float(re.sub(r"[.\s]", "", seg.group(1))))
        fin = fin + seg.end()
    if not montos:
        return None, None
    return sum(montos), texto[ini:fin]


_MAS_SIN_COSTAS = re.compile(rf"[^.%$]{{0,120}}?\bm[aá]s\s+(?:la\s+(?:suma|cantidad)\s+de\s+)?{_PESOS}", re.I)


def _monto_legible(monto, moneda):
    """$ 77.387.528 o 1.771,086 UF, como se escribe en Chile."""
    if moneda == "CLP":
        return "$ " + f"{monto:,.0f}".replace(",", ".")
    entero, _, dec = f"{monto:.6f}".rstrip("0").rstrip(".").partition(".")
    return f"{int(entero):,}".replace(",", ".") + ("," + dec if dec else "") + " UF"


def minimo_y_costas(texto: str) -> dict:
    """Devuelve {'minimo': {monto, moneda, costas_clp, cita, cita_costas} o {'lista': [...]}, 'alertas': [...]}."""
    alertas, hallados = [], []
    for a in MINIMO.finditer(texto):
        if _NO_ES_MINIMO.search(texto[max(0, a.start() - 30):a.start()]):
            continue
        m = MONTO.search(texto, a.end(), a.end() + 200)
        if not m:
            continue
        # el monto no debe pertenecer a otra mención de "mínimo" o a la garantía que esté entre medio
        entre = texto[a.end():m.start()]
        if re.search(r"%|garant[ií]a|cauci[oó]n", entre, re.I):
            continue
        monto, moneda, signo_raro = _a_numero(m)
        if signo_raro:
            alertas.append(("error_escritura", f"El aviso pone el signo $ a un monto en Unidades de Fomento ({m.group(0).strip()})."))
        # El inmueble de este mínimo. Primero el nombrado entre "mínimo" y el monto ("Mínimo para el Lote 1 es $"),
        # si no, el PRIMERO nombrado después del mínimo anterior (o desde el comienzo del aviso). Parte 3.7b, 17 de Octubre.
        # Antes se tomaba el último nombrado en los 300 caracteres anteriores, y fallaba cuando un lote trae varias piezas.
        # 14-10 aviso 30 ("Lote 4. Conformado por el Estacionamiento N° 6 ..., cuyo mínimo") daba "estacionamiento 6" y
        # 06-10 aviso 73 ("1) Departamento N° 41 ..., bodega N° 41 ... y estacionamiento N° 22") daba "estacionamiento 22".
        if moneda == "UF" and _PUNTO_DECIMAL.fullmatch(m.group(2) or m.group(3)):
            alertas.append(("error_escritura", f"El aviso escribe las Unidades de Fomento con punto en vez de coma ({m.group(0).strip()}). "
                            f"Se leyó como {_monto_legible(monto, 'UF')}."))
        etiqueta = _ETIQUETA.search(texto, a.start(), m.start())
        if not etiqueta:
            etiqueta = _ETIQUETA.search(texto, hallados[-1]["fin"] if hallados else 0, a.start())
        hallados.append({"monto": monto, "moneda": moneda, "cita": texto[a.start():m.end()], "fin": m.end(),
                         "inmueble": f"{etiqueta.group(1).lower()} {etiqueta.group(2).replace('.', '')}" if etiqueta else None})
    vacio = {"monto": None, "moneda": None, "costas_clp": None, "cita": None}
    if not hallados:
        alertas.append(("revisar_lectura", "No se encontró el mínimo del remate."))
        return {"minimo": vacio, "alertas": alertas}
    # Un solo monto repetido es un solo remate. Varios montos, o el mismo monto para inmuebles distintos, son varios.
    if len({(h["monto"], h["moneda"]) for h in hallados}) == 1:
        distintos = hallados[:1]
    else:
        distintos = []
        for h in hallados:
            if (h["monto"], h["moneda"], h["inmueble"]) not in [(d["monto"], d["moneda"], d["inmueble"]) for d in distintos]:
                distintos.append(h)
    if len(distintos) == 1:
        h = distintos[0]
        costas, cita_c = _costas(texto, h["fin"])
        r = {"monto": h["monto"], "moneda": h["moneda"], "costas_clp": costas, "cita": h["cita"]}
        if cita_c:
            r["cita_costas"] = cita_c
        elif h["moneda"] == "UF":
            # "Mínimo 1.500 unidades de fomento, más $ 314.900" sin la palabra costas. DECISIÓN de Diego del 23 de Diciembre. Son costas
            # aunque el aviso no lo diga, y van enteras en el vale vista como cualquier otra. La alerta queda para que él lo vea.
            extra = _MAS_SIN_COSTAS.match(texto[h["fin"]:h["fin"] + 200])
            if extra:
                pesos = float(re.sub(r"[.\s]", "", extra.group(1)))
                frase = extra.group(0)
                r["costas_clp"], r["cita_costas"] = pesos, frase[[z.start() for z in re.finditer(r"\bm[aá]s\b", frase, re.I)][-1]:]
                alertas.append(("condicion_especial", f"El aviso suma {_monto_legible(pesos, 'CLP')} al mínimo en UF sin llamarlo costas. "
                                "El programa lo cuenta como costas y va incluido en el vale vista."))
        return {"minimo": r, "alertas": alertas}
    # Varios mínimos distintos. Solo es una lista de remates si cada uno nombra su lote, oficina o depto.
    if all(d["inmueble"] for d in distintos) and len({d["inmueble"] for d in distintos}) == len(distintos):
        lista = []
        for d in distintos:
            costas, cita_c = _costas(texto, d["fin"])
            el = {"monto": d["monto"], "moneda": d["moneda"], "costas_clp": costas, "cita": d["cita"], "inmueble": d["inmueble"]}
            lista.append(el)
        return {"minimo": {"lista": lista}, "alertas": alertas}
    alertas.append(("revisar_lectura", "El aviso trae varios montos mínimos y el código no pudo asignar cada uno a su inmueble: "
                    + ", ".join(_monto_legible(d["monto"], d["moneda"]) for d in distintos)))
    return {"minimo": vacio, "alertas": alertas}


# --- Etapa 3. Garantía --------------------------------------------------------------------------------------
_GARANTIA = re.compile(r"garant[ií]a|cauci[oó]n|vale\s+(?:a\s+la\s+)?vista|consignar", re.I)
_PORC = re.compile(r"(?:un\s+)?(\d{1,2}(?:,\d+)?)\s?%", re.I)
_PORC_SIN_SIGNO = re.compile(r"(?:\bal|\bel|\bpor\s+el|\bequivalente\s+al)\s+(\d{1,2})\s+del?\s+(?:(?:precio|valor|monto)\s+)?(m[ií]nimo|tasaci[oó]n)", re.I)
_MONTO_FIJO = re.compile(rf"(?:garant[ií]a|cauci[oó]n)[^.$%]{{0,40}}?{_PESOS}|ascendente\s+a\s+{_PESOS}", re.I)

_COMISION = re.compile(r"comisi[oó]n\s+(?:del?\s+|:\s*)?$", re.I)


# 23 de Diciembre (auditoría). Avisos que no aceptan vale vista (C-4937-2019 de Melipilla, C-1069-2023 de Casablanca). El plazo que muestra
# la agenda puede ser el del comprobante, y el depósito vence antes. No cambia ninguna fecha.
_SOLO_DEPOSITO = re.compile(r"(?:garant[íi]a|cauci[óo]n)(?:(?!saldo|adjudicatari|\bprecio\b).){0,260}?(?:exclusivamente|[úu]nicamente|solamente|\bs[óo]lo)\s+"
                            r"(?:mediante|por|a\s+trav[ée]s\s+del?|con|v[íi]a)\s+(?:un\s+|el\s+)?(?:dep[óo]sito|cup[óo]n)", re.I | re.S)
SOLO_DEPOSITO = ("El aviso pide la garantía SOLO por depósito o cupón de pago, no con vale vista. La fecha de entrega que muestra la agenda "
                 "puede ser la del comprobante. Lee en el aviso el plazo del depósito.")


def garantia(texto: str) -> dict:
    """Devuelve {'garantia': {porcentaje, base, base_origen, monto, moneda, cita}, 'alertas': [...]}.
    base_origen. 'texto' si el aviso dice de qué es el porcentaje. 'asumido' si no lo dice (decisión de Diego,
    se asume el mínimo y el HUD lo muestra como ASUMIDO)."""
    alertas = []
    anclas = [a.start() for a in _GARANTIA.finditer(texto)]
    porcentajes = []
    for p in _PORC.finditer(texto):
        # el porcentaje debe estar cerca de una palabra de garantía (hasta 300 caracteres después o 80 antes).
        # 300 por el aviso de Iquique ("garantía suficiente de cualquiera de estas dos formas... 10% del mínimo")
        # 22 de Diciembre (auditoría). "garantía 7.600.000.- comisión 2% más IVA" es la comisión del martillero, no la garantía.
        if _COMISION.search(texto[max(0, p.start() - 25):p.start()]):
            continue
        if any(a - 80 <= p.start() <= a + 300 for a in anclas):
            porcentajes.append(p)
    g = {"porcentaje": None, "base": "sin_dato", "base_origen": None, "monto": None, "moneda": None, "cita": None}
    # Porcentaje impreso sin el signo % ("garantía equivalente al 20 del mínimo", 06-10 rol 8679-2024 del 21° Civil).
    # Solo si no hay ningún porcentaje con signo cerca de la garantía. Aprobado por Diego el 18 de Octubre.
    sin_signo = None
    if not porcentajes:
        for q in _PORC_SIN_SIGNO.finditer(texto):
            if any(a - 80 <= q.start() <= a + 300 for a in anclas):
                sin_signo = q
                break
    if sin_signo:
        g["porcentaje"] = int(sin_signo.group(1))
        g["base"] = "tasacion" if sin_signo.group(2).lower().startswith("tasaci") else "minimo"
        g["base_origen"] = "texto"
        g["cita"] = sin_signo.group(0)
        alertas.append(("error_escritura", f"El aviso escribe la garantía sin el signo % (\u201c{sin_signo.group(0)}\u201d). Se leyó como {g['porcentaje']}%."))
    if porcentajes:
        p = porcentajes[0]
        g["porcentaje"] = float(p.group(1).replace(",", "."))
        if g["porcentaje"].is_integer():
            g["porcentaje"] = int(g["porcentaje"])
        despues = texto[p.end():p.end() + 45]
        fin = p.end()
        b = re.match(r"\s*(?:del?\s+|al\s+)?(?:(?:precio|valor|monto)\s+)?(?:de\s+(?:la\s+)?)?(m[ií]nimo|tasaci[oó]n)", despues, re.I)
        if b:
            g["base"] = "tasacion" if b.group(1).lower().startswith("tasaci") else "minimo"
            g["base_origen"] = "texto"
            fin = p.end() + b.end()
        else:
            # Pregunta 11 respondida por el abogado el 4 de Noviembre. La garantía es "siempre del mínimo que aparece en la
            # publicación del diario". Antes salía la alerta "10% DEL MÍNIMO ASUMIDO. EL AVISO NO LO DICE." y la etiqueta ASUMIDO.
            g["base"], g["base_origen"] = "minimo", "asumido"
        g["cita"] = texto[p.start():fin]
        otros = {float(x.group(1).replace(",", ".")) for x in porcentajes[1:]} - {float(g["porcentaje"])}
        if otros:
            alertas.append(("revisar_lectura", f"El aviso menciona otro porcentaje cerca de la garantía ({', '.join(f'{o:g}%' for o in sorted(otros))})."))
    mf = _MONTO_FIJO.search(texto)
    if mf and not re.search(r"m[ií]nimo", texto[mf.start():mf.end()], re.I):
        g["monto"] = float(re.sub(r"[.\s]", "", mf.group(1) or mf.group(2)))
        g["moneda"] = "CLP"
        if g["cita"] is None:
            g["cita"] = mf.group(0)
    if g["porcentaje"] is None and g["monto"] is None:
        g["base"] = "sin_dato"
        alertas.append(("dato_faltante", "El código no encontró el porcentaje ni el monto de la garantía. Revisa el aviso o las bases."))
    if g["porcentaje"] is not None and g["porcentaje"] != 10:
        alertas.append(("condicion_especial", f"Garantía del {g['porcentaje']}%, no del 10%."))
    if g["base"] == "tasacion":
        alertas.append(("condicion_especial", "Garantía sobre la TASACIÓN, no sobre el mínimo."))
    return {"garantia": g, "alertas": alertas}


# --- Etapa 4. Modalidad -------------------------------------------------------------------------------------
_ZOOM = re.compile(r"\bzoom\b|video[\s-]?conferencia|telem[áa]tic[ao]|en\s+forma\s+virtual", re.I)
_OTRA_PLATAFORMA = re.compile(r"\b(?:google\s+)?meet\b|vendaya", re.I)
# Frases de remate presencial que usan los avisos
_PRESENCIAL = re.compile(
    r"(?:de|en)\s+(?:manera|forma)\s+presencial|\bpresencialmente\b|remate\s+presencial|modalidad\s+presencial|presencia\s+f[ií]sica"
    r"|(?:remat\w*|subast\w*|realizar[áa]|efectuar[áa]|llevar[áa]\s+a\s+cabo)\W+(?:\w+\W+){0,16}?"
    r"(?:en\s+)?(?:las\s+)?(?:dependencias|recinto)(?:\s+f[ií]sicas)?\s+(?:del?\s+)?(?:\w+\s+){0,2}?(?:tribunal|juzgado)", re.I)
# Si cerca de la frase se habla de la entrega o devolución del vale vista, no se refiere al remate
_NO_ES_REMATE = re.compile(r"vale\s+(?:a\s+la\s+)?vista|entreg|secretar|turno|devoluci|devuelt|restitu|retir|acompa[ñn]|garant|\bacta\b|suscrib|firma", re.I)
# Mixta dicha en una sola frase. "vía plataforma Zoom o en forma presencial", "vía www.vendaya.cl y presencialmente"
_MIXTA = re.compile(r"(?:zoom|video[\s-]?conferencia|meet|vendaya)[^.]{0,30}?\b(?:o|y)\s+(?:en\s+forma\s+|de\s+manera\s+)?presencial(?:mente)?"
                    r"|presencial(?:mente)?[^.]{0,30}?\b(?:o|y)\s+(?:v[ií]a\s+)?(?:zoom|video[\s-]?conferencia)", re.I)


# Comparación hipotética, no es la modalidad. "en los mismos términos que si esta se hiciere de forma presencial" (20° Civil,
# remate por Zoom, 17-10 rol 20089-2024 y 435-2024). Aprobado por Diego el 18 de Octubre.
_HIPOTESIS = re.compile(r"\b(?:que|como)\s+si\s+(?:\w+\s+){0,3}$", re.I)


def _presencial(texto):
    for m in _PRESENCIAL.finditer(texto):
        alrededor = texto[max(0, m.start() - 120):m.start()] + texto[m.end():m.end() + 30]
        if _HIPOTESIS.search(texto[max(0, m.start() - 60):m.start()]):
            continue
        if not _NO_ES_REMATE.search(alrededor) and not _NO_ES_REMATE.search(m.group(0)):
            return m
    return None


def modalidad(texto: str) -> dict:
    """Devuelve {'modalidad': {valor, cita}, 'plataforma': str|None, 'alertas': [...]}.
    valor. zoom, presencial, mixta, en_linea o sin_dato."""
    alertas = []
    z, o, p = _ZOOM.search(texto), _OTRA_PLATAFORMA.search(texto), _presencial(texto)
    mx = _MIXTA.search(texto)
    plataforma = None
    if o:
        plataforma = "Google Meet" if "meet" in o.group(0).lower() else "vendaya.cl"
    elif z and "zoom" in texto.lower():
        plataforma = "Zoom"
    virtual = z or o
    if mx or (virtual and p):
        valor, cita = "mixta", (mx or p).group(0)
        alertas.append(("condicion_especial", "El aviso nombra remate presencial y también en línea. Revisa cuál aplica."))
    elif o:
        valor, cita = "en_linea", o.group(0)
        alertas.append(("condicion_especial", f"Remate en línea por {plataforma}, no por Zoom."))
    elif z:
        valor, cita = "zoom", z.group(0)
    elif p:
        valor, cita = "presencial", p.group(0)
    else:
        valor, cita = "sin_dato", None
        alertas.append(("revisar_lectura", "El aviso no dice si el remate es por Zoom o presencial."))
    return {"modalidad": {"valor": valor, "cita": cita}, "plataforma": plataforma, "alertas": alertas}


# --- Etapa 5. Tribunal en forma única -----------------------------------------------------------------------
_UNIDADES = {"primer": 1, "primero": 1, "segundo": 2, "tercer": 3, "tercero": 3, "cuarto": 4, "quinto": 5, "sexto": 6,
             "septimo": 7, "séptimo": 7, "octavo": 8, "noveno": 9}
_DECENAS = {"decimo": 10, "décimo": 10, "vigesimo": 20, "vigésimo": 20, "trigesimo": 30, "trigésimo": 30}
_ESPECIALES = {"undecimo": 11, "undécimo": 11, "duodecimo": 12, "duodécimo": 12, "decimotercer": 13, "decimotercero": 13}
_PAL_ORD = "|".join(sorted(list(_UNIDADES) + list(_DECENAS) + list(_ESPECIALES), key=len, reverse=True))
# 22 de Diciembre (auditoría). Algunas páginas entregan el signo ° como un 3 suelto ("REMATE 22 3 JUZGADO CIVIL DE Santiago, Huérfanos
# N 3 1409"). Antes se leía 3° Juzgado Civil sin ninguna alerta (5 causas, 10 avisos). El 3 solo cuenta como signo si hay otro número antes.
_ORDINAL = rf"(?:(\d{{1,2}})\s*(?:°|º|er|ER|o\b|(?<=\d\s)3(?=\s+(?:juz|trib)))?|((?:{_PAL_ORD})(?:\s+(?:{_PAL_ORD}))?)(?:\s*\(\s*\d{{1,2}}\s*°?\s*\))?)"
_TIPO = (r"((?:de\s+)?civil|(?:de\s+)?letras\s+(?:en\s+lo\s+)?civil|(?:de\s+letras\s+)?(?:de\s+)?cobranza\s+laboral(?:\s+y\s+previsional)?"
         r"|de\s+letras(?:\s+del\s+trabajo)?|letras|de\s+familia|familia|de\s+polic[ií]a\s+local|polic[ií]a\s+local)")
# Palabras que no son ciudad ("7° JUZGADO CIVIL, EN calle Huérfanos 1409")
_NO_CIUDAD = {"en", "ubicado", "ubicada", "con", "causa", "autos", "rol", "huerfanos", "huérfanos", "calle", "avenida", "juicio", "expediente", "domiciliado"}
# Arreglo traído del Mercurio (18 de Octubre). La ciudad acepta un "de", "del" o "de la" seguido de mayúscula ("Viña del Mar",
# rol 1177-2025 del 16-10 y del 17-10).
# Arreglo traído del Mercurio (18 de Octubre). También "15° TRIBUNAL CIVIL DE Santiago" (rol 14842-2019 del 15-10 y del 16-10),
# que es el mismo juzgado civil. Se escribe igual que los demás ("15° Juzgado Civil de Santiago").
# Arreglo traído del Mercurio (18 de Octubre). La segunda palabra de la ciudad no puede ser Causa, Caratulado, Rol, Juicio,
# Autos ni Expediente ("6° JUZGADO CIVIL DE Santiago Causa" del 16-10 y del 17-10). Igual que en el Mercurio, también "ubicada" y
# con límite de palabra (medido, no cambia ningún aviso de las 10 ediciones capturadas).
_TRIBUNAL = re.compile(rf"(?:{_ORDINAL}\s*)?(?:juz(?:gado)?\.?|tribunal)\s+{_TIPO}\s*,?\s*(?:de\s+|del\s+)?([A-ZÁÉÍÓÚÑa-záéíóúñ]+(?:\s+(?!(?i:(?:huerfanos|huérfanos|ubicad[oa]|causa|caratulad\w*|rol|juicio|autos|expediente)\b))(?-i:[A-ZÁÉÍÓÚÑ][a-záéíóúñA-ZÁÉÍÓÚÑ]+))?(?:\s+(?-i:[Dd]el?|[Dd]e\s+[Ll]a)\s+(?-i:[A-ZÁÉÍÓÚÑ][a-záéíóúñ]+))?)", re.I)
_MINUSC = {"de", "del", "y"}


def _ordinal_a_numero(dig, pal):
    if dig:
        return int(dig)
    partes = pal.lower().split()
    if len(partes) == 1 and partes[0] in _ESPECIALES:
        return _ESPECIALES[partes[0]]
    total = 0
    for p in partes:
        total += _DECENAS.get(p, 0) + _UNIDADES.get(p, 0) + _ESPECIALES.get(p, 0)
    return total or None


def _titulo(txt):
    return " ".join(w if w in _MINUSC else w[:1].upper() + w[1:] for w in txt.lower().split())


def tribunal(texto: str) -> dict:
    """Devuelve {'tribunal': {valor, cita}, 'alertas': [...]}. Forma única. '7° Juzgado Civil de Santiago',
    'Juzgado de Letras de Colina', 'Juzgado de Cobranza Laboral y Previsional de Santiago'."""
    alertas = []
    # 22 de Diciembre (auditoría). El tribunal debe EMPEZAR en los primeros 400 caracteres. Antes se cortaba el texto ahí mismo y un
    # nombre partido por el corte quedaba "28° Juzgado Civil de Santiag" (C-12813-2026).
    m = _TRIBUNAL.search(texto[:520])
    if not m or m.start() >= 400:
        alertas.append(("revisar_lectura", "No se encontró el tribunal al comienzo del aviso."))
        return {"tribunal": {"valor": None, "cita": None}, "alertas": alertas}
    num = _ordinal_a_numero(m.group(1), m.group(2)) if (m.group(1) or m.group(2)) else None
    tipo = re.sub(r"\s+", " ", m.group(3).lower())
    tipo = re.sub(r"^de\s+", "", tipo)
    if "civil" in tipo:
        tipo = "civil"                                            # "de Letras en lo Civil" y "de Letras Civil" son juzgados civiles
    elif "cobranza" in tipo:
        tipo = re.sub(r"^letras\s+(?:de\s+)?", "", tipo)          # "de Letras de Cobranza Laboral" es de Cobranza Laboral
    ciudad = m.group(4)
    if ciudad.split()[0].lower() in _NO_CIUDAD:
        ciudad = "Santiago" if re.search(r"hu[ée]rfanos", texto[m.end():m.end() + 150], re.I) else None
    if not ciudad:
        alertas.append(("revisar_lectura", "No se encontró la ciudad del tribunal."))
        return {"tribunal": {"valor": None, "cita": m.group(0)}, "alertas": alertas}
    ciudad = _titulo(ciudad)
    if tipo in ("letras", "de letras") and num and ciudad == "Santiago":
        tipo = "civil"                                            # en Santiago los juzgados de letras numerados son los civiles
    tipo = {"civil": "Civil"}.get(tipo, "de " + _titulo(tipo))
    valor = (f"{num}° " if num else "") + f"Juzgado {tipo} de {ciudad}"
    if num and re.match(r"\d{1,2}\s3\s", m.group(0)):
        alertas.append(("error_escritura", f"El aviso imprime mal el número del tribunal (\u201c{m.group(0)}\u201d). Se leyó {valor}. Confírmalo en el aviso."))
    if tipo == "Civil" and ciudad == "Santiago" and not num:
        # C-2690-2024, C-21126-2024 y C-12684-2025. En Santiago hay 30 juzgados civiles, así que sin número no se sabe a cuál ir.
        alertas.append(("dato_faltante", "El aviso no dice el número del Juzgado Civil de Santiago. Averígualo antes de sacar el vale vista."))
    return {"tribunal": {"valor": valor, "cita": m.group(0)}, "alertas": alertas}


# --- Etapa 6. Inscripción en el Conservador (parte 3.7b, 17 de Octubre) ------------------------------------------
# Decisión de Diego del 17 de Octubre. La inscripción se lee SOLO para saber qué propiedad es cuál (no para filtrar).
# Es el "RUT" de la propiedad. Separa los 26 remates del rol C-5656-2013 del 01-09 (26 de 26 distintas).
# "Inscripción a Fojas 7.694, Número 6.390 del Registro de Propiedad del año 2009 del Conservador de Bienes Raíces de La Serena"
# "inscrito a fojas 57.106 N81.820", "a fojas 5.431 vuelta N° 6.193", "a fojas 44773 bajo el N° 66273", "fojas 44321, número 64342"
# Formas vistas en las 7 ediciones capturadas (17 de Octubre). "5914v N° 6254", "3242V N° 5292", "No. 38.549", "No 4.989",
# "fojas 14. 515 N° 13.762", "fojas. 2412 número 3376", "fojas Fs. 76060 N° 106266".
_NUM_INS = r"(\d{1,3}(?:\.\s?\d{3})+|\d+)"
_FOJAS = re.compile(rf"\bfojas?\.?\s+(?:fs\.?\s*)?{_NUM_INS}\s*(?:vuelta|vta\.?|v(?![a-záéíóúñ]))?\s*,?\s*(?:y\s+)?(?:bajo\s+(?:el\s+)?)?"
                    rf"(?:n[uú]mero|nro\.?|n\s*[°º]|no\.?(?=\s*\d)|N(?=\d))\s*{_NUM_INS}", re.I)
# "del año 2009", "de 2011", "del 2021", "Propiedad 2018", "Santiago, 2005", "año 2.007"
_ANIO_INS = re.compile(r"(?:\ba[ñn]o|\bdel?|\bpropiedad|,)\s+((?:19|20)\d\d|[12]\.\d{3})(?!\d)", re.I)
_CBR = re.compile(r"Conservador\s+(?:de\s+)?Bienes\s+Ra[íi]ces\s+(?:de\s+|del\s+)?([A-ZÁÉÍÓÚÑ][a-záéíóúñ]+(?:\s+(?:de\s+|del\s+)?[A-ZÁÉÍÓÚÑ][a-záéíóúñ]+)?)")
_HIPOTECA = re.compile(r"hipotecas?|grav[áa]menes|prohibiciones", re.I)


def inscripcion(texto: str, fecha_edicion: str | None = None) -> dict:
    """Devuelve {'inscripcion': [{fojas, numero, anio, conservador, cita}], 'clave': str|None, 'alertas': []}.
    Solo cuenta las inscripciones de dominio. Se salta las del Registro de Hipotecas o de Prohibiciones. El año y el
    conservador se buscan en los 220 caracteres que siguen (a veces van después del conservador, 01-09 aviso 50).
    clave junta todas las inscripciones del aviso (un depto y su bodega pueden tener dos, 09-10 aviso 83)."""
    lista = []
    for m in _FOJAS.finditer(texto):
        resto = texto[m.end():m.end() + 220]
        # el dato termina donde empieza la frase siguiente (punto y mayúscula). Si vienen varias inscripciones seguidas,
        # comparten el año y el conservador que van al final ("fojas 79793, n° 112451, fojas 79794 n° 112452 ... todas del
        # registro de propiedad del año 2020", 06-10 aviso 53).
        corte = re.search(r"M[íi]nimo|\.\s+[A-ZÁÉÍÓÚ]", resto)
        resto = resto[:corte.start()] if corte else resto
        if _HIPOTECA.search(texto[max(0, m.start() - 60):m.start()] + resto[:90]) and not re.search(r"propiedad|dominio", resto[:90], re.I):
            continue
        a, c = _ANIO_INS.search(resto), _CBR.search(resto)
        fin = max([m.end()] + [m.end() + x.end() for x in (a, c) if x])
        el = {"fojas": re.sub(r"[.\s]", "", m.group(1)), "numero": re.sub(r"[.\s]", "", m.group(2)), "anio": a.group(1).replace(".", "") if a else None,
              "conservador": c.group(1) if c else None, "cita": texto[m.start():fin]}
        if (el["fojas"], el["numero"]) not in [(x["fojas"], x["numero"]) for x in lista]:
            lista.append(el)
    clave = " + ".join(f"fojas {x['fojas']} n {x['numero']}" + (f" {x['anio']}" if x["anio"] else "") for x in sorted(lista, key=lambda x: (x["fojas"], x["numero"]))) or None
    alertas = []
    for x in lista:
        # 09-10 aviso 119 (y su republicación del 10 y del 11) imprime "Registro Propiedad año 2033"
        if fecha_edicion and x["anio"] and x["anio"] > fecha_edicion[:4]:
            alertas.append(("error_escritura", f"La inscripción del inmueble dice año {x['anio']}, posterior a la edición del diario. Posible error de escritura del aviso."))
    return {"inscripcion": lista, "clave": clave, "alertas": alertas}


# --- Etapa 7. Carátula de la causa (parte 3.7c, 17 de Octubre) ------------------------------------------------
# Decisión de Diego. Basta la carátula tal como la imprime el aviso, sin separar demandante y demandado. La lee el código.
# Formas vistas en el banco del 14-10. "caratulado ‘Banco de Chile con Aguilera’", "expediente “Securitizadora Security S.A.
# con Tilleria“", "Caratulado. Banco de Crédito e Inversiones/Pérez. El Secretario", "causa Banco Itaú Chile S.A./ Rubilar,
# juicio ejecutivo", "Rit C-3908-2025, Ruc 25-4-0645112-K, ’Barrera con López’".
_COMILLA_A, _COMILLA_C = "‘’'“”\"«", "’'”\"»‘“"
_SEP = r"(?:\s[Cc][Oo][Nn]\s|/|\s[Cc]ontra\s)"
_CAR_COMILLAS = re.compile(rf"[{_COMILLA_A}]\s*([^{_COMILLA_A}»\n]{{2,150}}?{_SEP}[^{_COMILLA_A}»\n]{{1,150}}?)\s*[{_COMILLA_C}]")
_CAR_ANTES = re.compile(r"caratulad\w*|juicio|autos|expediente|causa|\brol\b|\brit\b|\bruc\b|antecedentes|virtual", re.I)
_CAR_SIN = re.compile(rf"[Cc][Aa][Rr][Aa][Tt][Uu][Ll][Aa][Dd]\w*\s*:?\s*([A-Z0-9ÁÉÍÓÚÑ][^{_COMILLA_A};\n]{{2,150}}?{_SEP}[^{_COMILLA_A};\n]{{1,150}}?)"
                      # Arreglo 2 del ajuste (14-10 avisos 6, 28, 39 y 46). El final se busca sin comerse antes el punto o la coma.
                      r"(?=\s*(?:[’'”\"]|,\s*(?:Rol|rol|Juicio|juicio|v[ií]a|Ejecutivo|ejecutivo)\b|\.\s+[A-ZÁÉÍÓÚ]|\.?\s*$))")
# Arreglo 2 (14-10 aviso 49). La primera parte acepta el punto de "S.A." ("causa Banco Itaú Chile S.A./ Rubilar, juicio").
_CAR_CAUSA = re.compile(rf"\bcausa\s+(?!rol\b|n[°º]|sobre\b|hipotecari)([A-ZÁÉÍÓÚÑ][^,;\n]{{2,100}}?{_SEP}[^,;\n]{{1,80}}?),\s+juicio", re.I)
_SUFIJOS = {"s", "a", "sa", "spa", "ltda", "limitada", "cia", "con", "y"}


def clave_caratula(t: str | None) -> str:
    """Para comparar carátulas. Sin tildes ni mayúsculas, sin puntuación, sin 'con' ni sufijos legales (S.A., SpA, Ltda,
    Limitada). Dos impresiones sin diferencias relevantes dan la misma clave (decisión de Diego)."""
    import unicodedata
    t = "".join(c for c in unicodedata.normalize("NFKD", t or "") if not unicodedata.combining(c)).lower()
    return " ".join(w for w in re.findall(r"[a-z0-9ñ]+", t) if w not in _SUFIJOS)


def caratula(texto: str) -> dict:
    """Devuelve {'caratula': {valor, cita}, 'alertas': [...]}. Si hay dos carátulas distintas de verdad, no elige y deja
    duda de lectura. Si no encuentra ninguna, deja el dato faltante."""
    hallados = []
    for m in _CAR_COMILLAS.finditer(texto):
        v = m.group(1).strip()
        # Arreglo 1 del ajuste (14-10 avisos 30, 31, 32 y 39). Entre la comilla de cierre de "‘Audiencia de remates’" y la de
        # apertura de "‘Mis Remates’" quedaba "dispuesto para tal efecto. Una vez que el postor...". Una carátula empieza con
        # mayúscula o número, no trae un punto seguido de mayúscula y no es larga.
        # (salvo "S.A. Con Quiroga", 14-10 aviso 52, donde lo que sigue al punto es el "Con" que separa las partes)
        # El punto cuenta como fin de frase solo si sigue a una palabra de 5 letras o más, así "Cía. Ltda" no corta (06-10
        # aviso 68). Aplicado con la aprobación de Diego del 17 de Octubre, después de la validación.
        if not re.match(r"[A-Z0-9ÁÉÍÓÚÑ]", v) or re.search(r"(?:^|\s)[^\s.]{5,}\.\s+(?![Cc][Oo][Nn]\s)[A-ZÁÉÍÓÚ]", v) or len(v) > 130:
            continue
        if _CAR_ANTES.search(texto[max(0, m.start() - 80):m.start()]):
            hallados.append((m.start(1), v))
    for patron in (_CAR_SIN, _CAR_CAUSA):
        for m in patron.finditer(texto):
            hallados.append((m.start(1), m.group(1).strip().rstrip(",")))
    distintos = []
    for ini, v in sorted(hallados):
        k = clave_caratula(v)
        if not k:
            continue
        if not any(k == d[2] or k in d[2] or d[2] in k for d in distintos):
            distintos.append((ini, v, k))
    if not distintos:
        return {"caratula": {"valor": None, "cita": None},
                "alertas": [("dato_faltante", "El programa no encontró la carátula de la causa. Revísala en el aviso.")]}
    if len(distintos) > 1:
        return {"caratula": {"valor": None, "cita": None},
                "alertas": [("revisar_lectura", "El aviso trae dos carátulas distintas (" + " y ".join(f"'{d[1]}'" for d in distintos[:3])
                             + "). Puede tener otro aviso pegado. Revísalo en la página.")]}
    v = distintos[0][1]
    return {"caratula": {"valor": v, "cita": v}, "alertas": []}


# --- Todo junto ----------------------------------------------------------------------------------------------
def extraer(texto: str, fecha_edicion: str | None = None) -> dict:
    """Corre las cinco extracciones. Si el trozo trae dos avisos pegados (dos fechas de remate distintas),
    NO entrega ningún dato. Solo la alerta, para que Diego lea el aviso en su página."""
    fh, mc, ga, mo, tr = fecha_y_hora(texto, fecha_edicion), minimo_y_costas(texto), garantia(texto), modalidad(texto), tribunal(texto)
    # 22 de Diciembre (auditoría). "Mínimo de las posturas ascendente a $45.531.315" (C-14187-2024 del 19° Civil) se tomaba también como
    # garantía de monto fijo y la ficha pedía un vale vista por el mínimo entero. Si los dos montos son iguales y hay porcentaje, vale el porcentaje.
    g_, m_ = ga["garantia"], mc["minimo"]
    if g_["monto"] is not None and g_["porcentaje"] is not None and m_.get("moneda") == "CLP" and g_["monto"] == m_.get("monto"):
        g_["monto"] = g_["moneda"] = None
    ins = inscripcion(texto, fecha_edicion)
    ca = caratula(texto)
    alertas = fh["alertas"] + mc["alertas"] + ga["alertas"] + mo["alertas"] + tr["alertas"] + ins["alertas"] + ca["alertas"]
    if _SOLO_DEPOSITO.search(texto):
        alertas.append(("condicion_especial", SOLO_DEPOSITO))
    pegado = any("dos avisos pegados" in t for _, t in fh["alertas"])
    if pegado:
        return {"pegado": True, "fecha_remate": {"valor": None, "cita": None}, "hora_remate": {"valor": None, "cita": None},
                "minimo": {"monto": None, "moneda": None, "costas_clp": None, "cita": None},
                "garantia": {"porcentaje": None, "base": "sin_dato", "base_origen": None, "monto": None, "moneda": None, "cita": None},
                "modalidad": {"valor": "sin_dato", "cita": None}, "plataforma": None, "tribunal": {"valor": None, "cita": None},
                "inscripcion": {"lista": [], "clave": None}, "caratula": {"valor": None, "cita": None},
                "alertas": [a for a in fh["alertas"] if "dos avisos pegados" in a[1]]}
    return {"pegado": False, "fecha_remate": fh["fecha_remate"], "hora_remate": fh["hora_remate"], "minimo": mc["minimo"],
            "garantia": ga["garantia"], "modalidad": mo["modalidad"], "plataforma": mo["plataforma"], "tribunal": tr["tribunal"],
            "inscripcion": {"lista": ins["inscripcion"], "clave": ins["clave"]}, "caratula": ca["caratula"], "alertas": alertas}
