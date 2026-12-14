"""Genera db/portales_pago.json y PORTALES_PAGO.md (11 de Diciembre de 2026, revisado el 13 de Diciembre con la lista de Diego). Portales de pago de agua, luz y gas por comuna de la RM.
Las empresas no se dividen por comuna sino por zona de concesión, por eso una comuna puede tener dos según el sector."""
import json, sys, unicodedata, re
from pathlib import Path

def norm(t):
    t = unicodedata.normalize("NFKD", t); t = "".join(c for c in t if not unicodedata.combining(c)).lower()
    return re.sub(r"\s+", " ", re.sub(r"[°º.,;:()]", " ", t)).strip()

def g(q):
    from urllib.parse import quote_plus
    return "https://www.google.com/search?q=" + quote_plus(q)

E = {   # empresa: (url, verificada, nota). Verificada = abierta en el Chrome de Diego el 13 de Diciembre y es la página de pago.
    "Aguas Andinas": ("https://www.aguasandinas.cl/web/aguasandinas/pagar-mi-cuenta", True,
                      "Verificada. Busca la cuenta por número de cuenta o por dirección."),
    "Aguas Cordillera": ("https://www.aguascordillera.cl/web/aguasandinas/pagar-mi-cuenta", True,
                         "Verificada. Es del mismo grupo que Aguas Andinas y usa la misma página de pago."),
    "SMAPA": ("https://sgc.maipu.cl/sucursal-virtual", True,
              "Verificada. Sucursal virtual de SMAPA (Municipalidad de Maipú), consulta por número de cuenta o dirección."),
    "Sacyr Agua Metropolitana": (g("pagar cuenta Sacyr Agua Metropolitana"), False,
                                 "Ex Sacyr Agua Chacabuco y Sacyr Agua Santiago, fusionadas en 2025. Sin página de pago confirmada, el enlace busca en Google."),
    "Sacyr Agua Lampa": (g("pagar cuenta Sacyr Agua Lampa"), False, "Sin página de pago confirmada, el enlace busca en Google."),
    # 13 de Diciembre en la noche. Diego vio que la página de pago de Enel lo manda a iniciar sesión, así que Enel va a Servipag.
    "Enel": ("https://portal.servipag.com/", True,
             "Se paga en Servipag (verificada). La página de Enel pide iniciar sesión."),
    "CGE": ("https://sucursalvirtual.cge.cl/web/guest/pago-en-linea", True, "Verificada. Pago en línea con el número de cliente."),
    "EEPA": ("https://eepa.cl/", True, "Empresa Eléctrica Puente Alto. Verificada, el pago en línea con número de cliente está en la portada."),
    "Metrogas": ("https://www.metrogas.cl/pagar-mi-cuenta", True,
                 "Verificada. Única distribuidora de gas natural por red en la RM. El gas de balón no deja deuda en la propiedad."),
}

# Comunas de la RM (52)
RM = ["Alhué", "Buin", "Calera de Tango", "Cerrillos", "Cerro Navia", "Colina", "Conchalí", "Curacaví", "El Bosque", "El Monte",
      "Estación Central", "Huechuraba", "Independencia", "Isla de Maipo", "La Cisterna", "La Florida", "La Granja", "La Pintana",
      "La Reina", "Lampa", "Las Condes", "Lo Barnechea", "Lo Espejo", "Lo Prado", "Macul", "Maipú", "María Pinto", "Melipilla",
      "Ñuñoa", "Padre Hurtado", "Paine", "Pedro Aguirre Cerda", "Peñaflor", "Peñalolén", "Pirque", "Providencia", "Pudahuel",
      "Puente Alto", "Quilicura", "Quinta Normal", "Recoleta", "Renca", "San Bernardo", "San Joaquín", "San José de Maipo",
      "San Miguel", "San Pedro", "San Ramón", "Santiago", "Talagante", "Tiltil", "Vitacura"]
assert len(RM) == 52

# LUZ. Enel, 33 comunas (comunicado de Enel del 5 de mayo de 2026). CGE, 19 comunas (El Desconcierto, mayo de 2025) más El Bosque,
# La Pintana y El Monte (reportes de CGE de agosto de 2024) e Isla de Maipo (CGE, línea Fátima-Isla de Maipo, Diario Financiero).
ENEL = {"Cerrillos", "Cerro Navia", "Conchalí", "Estación Central", "Independencia", "La Cisterna", "La Florida", "La Granja",
        "La Reina", "Las Condes", "Lo Espejo", "Lo Prado", "Macul", "Maipú", "Ñuñoa", "Pedro Aguirre Cerda", "Peñalolén",
        "Pudahuel", "Quinta Normal", "Recoleta", "Renca", "San Joaquín", "San Miguel", "San Ramón", "Vitacura", "Santiago",
        "Providencia", "Huechuraba", "Quilicura", "Lo Barnechea", "Colina", "Lampa", "Tiltil"}
# 13 de Diciembre. Se quitó CGE de Cerro Navia, Las Condes, Maipú, Providencia, Pudahuel, Quilicura y Vitacura. La tabla tarifaria de
# CNN Chile (primer semestre de 2026) las da solo con Enel y la lista de Diego pone Maipú y el sector oriente en Enel.
CGE = {"Buin", "Calera de Tango", "Melipilla", "Padre Hurtado", "Paine", "Peñaflor", "Pirque", "Puente Alto", "San Bernardo",
       "San José de Maipo", "San Pedro", "Talagante", "El Bosque", "La Pintana", "El Monte", "Isla de Maipo"}
EEPA = {"Puente Alto"}   # tabla de CNN Chile, Puente Alto con CGED y EEPA
assert len(ENEL) == 33

# AGUA. Aguas Andinas, sistema Gran Santiago (con Pirque y Til Til) y localidades de San José de Maipo, Melipilla, Buin, Paine,
# Curacaví, Talagante, Padre Hurtado, Peñaflor, Calera de Tango, El Monte e Isla de Maipo (decreto tarifario, BCN y Diario Oficial
# de 2025). Aguas Cordillera en Las Condes, Vitacura y Lo Barnechea (Emol, 1 de Diciembre de 2026). SMAPA en Maipú, Cerrillos y
# Estación Central (Municipalidad de Maipú). Sacyr Agua en Colina (Diario Oficial, 2025) y Lampa.
GRAN_SANTIAGO = {"Santiago", "Independencia", "Recoleta", "Conchalí", "Huechuraba", "Renca", "Quilicura", "Cerro Navia", "Lo Prado",
                 "Quinta Normal", "Pudahuel", "Estación Central", "Cerrillos", "Pedro Aguirre Cerda", "Lo Espejo", "San Miguel",
                 "San Joaquín", "La Cisterna", "El Bosque", "La Granja", "San Ramón", "La Pintana", "San Bernardo", "Puente Alto",
                 "La Florida", "Macul", "Ñuñoa", "Peñalolén", "La Reina", "Providencia", "Las Condes", "Vitacura", "Lo Barnechea"}
LOCALIDADES = {"Pirque", "Tiltil", "San José de Maipo", "Melipilla", "Buin", "Paine", "Curacaví", "Talagante", "Padre Hurtado",
               "Peñaflor", "Calera de Tango", "El Monte", "Isla de Maipo"}
AGUA = {c: ["Aguas Andinas"] for c in GRAN_SANTIAGO | LOCALIDADES}
for c in ("Las Condes", "Vitacura"):
    AGUA[c] = ["Aguas Cordillera", "Aguas Andinas"]
AGUA["Lo Barnechea"] = ["Aguas Cordillera", "Aguas Andinas", "Sacyr Agua Metropolitana"]   # Sacyr en Valle Escondido, Los Álamos y Pan de Azúcar
for c in ("Maipú",):
    AGUA[c] = ["SMAPA"]
for c in ("Cerrillos", "Estación Central"):
    AGUA[c] = ["SMAPA", "Aguas Andinas"]
# 13 de Diciembre. La lista de Diego dice que Aguas Andinas cubre toda el área metropolitana salvo zonas puntuales de Lampa, Colina,
# Batuco y Til Til. Se deja Sacyr primero (concesión verificada) y Aguas Andinas como segunda opción según el sector.
AGUA["Colina"] = ["Sacyr Agua Metropolitana", "Aguas Andinas"]
AGUA["Lampa"] = ["Sacyr Agua Lampa", "Aguas Andinas"]

NOTAS = {
    "Pudahuel": "Agua, en algunos sectores puede ser Aguas Santiago Poniente (no confirmado).",
    "Colina": "Agua, depende del sector. En Chicureo y sectores nuevos hay otras sanitarias (Aguas Manquehue, Sacyr). Revisar la boleta.",
    "Lo Barnechea": "Agua, depende del sector. Sacyr en Valle Escondido, Los Álamos y Pan de Azúcar, y Aguas Manquehue en otros (no confirmado).",
    "Lampa": "Agua, depende del sector. Batuco y otras zonas pueden tener otra sanitaria o agua potable rural.",
    "Tiltil": "Agua, hay zonas puntuales fuera de Aguas Andinas (lista de Diego).",
    "Puente Alto": "Agua, algunas zonas de precordillera no son de Aguas Andinas (lista de Diego). Luz, CGE o EEPA según el sector.",
    "San José de Maipo": "Agua, algunas zonas de precordillera no son de Aguas Andinas (lista de Diego).",
    "Alhué": "Agua y luz sin confirmar. Hay cooperativas de agua potable rural.",
    "María Pinto": "Agua y luz sin confirmar. Hay comités de agua potable rural.",
    "San Pedro": "Agua sin confirmar, zona rural.",
    "Curacaví": "Luz sin confirmar.",
    "Melipilla": "Agua, fuera de la ciudad hay comités de agua potable rural.",
    "Cerrillos": "Agua, SMAPA tiene oficina en la comuna. Depende del sector.",
    "Estación Central": "Agua, SMAPA tiene oficina en la comuna. Depende del sector.",
}

def agrupado():
    out = []
    for serv, titulo in (("luz", "Deuda luz"), ("agua", "Deuda agua")):
        out.append(f"### {titulo}"); out.append("")
        emp = {}
        for c in RM:
            d = salida[norm(c)]
            for e in d[serv]:
                emp.setdefault(e, []).append(c)
            if not d[serv]:
                emp.setdefault("(en blanco, sin confirmar)", []).append(c)
        for e, cs in emp.items():
            solo = [c for c in cs if len(salida[norm(c)][serv]) <= 1]
            comp = [c for c in cs if len(salida[norm(c)][serv]) > 1]
            linea = f"- {e} ({len(cs)}). " + (", ".join(solo) if solo else "ninguna sola")
            if comp:
                linea += ". Compartida según sector en " + ", ".join(comp)
            out.append(linea + ".")
        out.append("")
    return out


salida, filas_md = {}, []
for c in RM:
    luz = (["Enel"] if c in ENEL else []) + (["CGE"] if c in CGE else []) + (["EEPA"] if c in EEPA else [])
    agua = AGUA.get(c, [])
    d = {"comuna": c, "agua": agua, "luz": luz, "gas": ["Metrogas"], "nota": NOTAS.get(c)}
    salida[norm(c)] = d
    filas_md.append(f"| {c} | {', '.join(agua) or '(en blanco)'} | {', '.join(luz) or '(en blanco)'} | Metrogas | {NOTAS.get(c) or ''} |")

datos = {"_info": "Portales de pago por comuna de la Región Metropolitana, 11 de Diciembre de 2026. Generado por Claude con búsquedas "
                  "en la web. Una comuna puede tener dos empresas según el sector, en ese caso hay que mirar la boleta. "
                  "Lo que está en blanco no se pudo confirmar y lo revisa Diego.",
         "empresas": {k: {"url": v[0], "verificada": v[1], "nota": v[2]} for k, v in E.items()},
         "comunas": salida}
dest = Path(sys.argv[1])
(dest / "portales_pago.json").write_text(json.dumps(datos, ensure_ascii=False, indent=1), encoding="utf-8")
md = ["# Portales de pago por comuna (Región Metropolitana)", "",
      "Generado el 11 de Diciembre de 2026 con búsquedas en la web y revisado el 13 de Diciembre con la lista que le pasaron a Diego, para la columna de deudas de Ventas. Los datos viven en "
      "db/portales_pago.json, que es lo que lee la agenda. Una comuna puede tener dos empresas según el sector, y en ese caso manda "
      "la boleta. Lo que dice (en blanco) no se pudo confirmar y queda para que Diego lo revise.", "",
      "## Empresas y su página de pago", "", "| Empresa | Página | Verificada | Nota |", "|---|---|---|---|"]
for k, v in E.items():
    md.append(f"| {k} | {v[0]} | {'Sí' if v[1] else 'No'} | {v[2]} |")
md += ["", "## Por comuna", "", "| Comuna | Agua | Luz | Gas | Nota |", "|---|---|---|---|---|"] + filas_md + ["",
       "## Lista para revisar, agrupada", "",
       "Cada línea dice qué empresa muestra el programa y en qué comunas. Una comuna que aparece en dos líneas muestra las dos "
       "empresas con el aviso según sector, mira la boleta.", ""] + agrupado() + ["",
       "## Fuentes", "",
       "- Enel, comunas de concesión, comunicado de prensa del 5 de mayo de 2026 (enel.cl).",
       "- Distribuidora eléctrica por comuna, tabla tarifaria del primer semestre de 2026 publicada por CNN Chile (Enel, CGED y EEPA).",
       "- Lista de compañías por comuna que le pasaron a Diego el 13 de Diciembre de 2026.",
       "- Páginas de pago de Aguas Andinas, Aguas Cordillera, SMAPA, CGE, EEPA, Enel, Servipag y el buscador de número de cliente de Enel, abiertas en el Chrome de Diego el 13 de Diciembre de 2026.",
       "- Sacyr Agua en Colina, Lampa y Lo Barnechea, Emol de febrero de 2020 e iagua. Fusión en Sacyr Agua Metropolitana, Diario Oficial del 20 de Diciembre de 2025.",
       "- CGE, 19 comunas, El Desconcierto del 7 de mayo de 2025. El Bosque, La Pintana y El Monte, reportes de CGE de agosto de 2024 (mediabanco.com, 24horas.cl). Isla de Maipo, Diario Financiero.",
       "- Aguas Andinas, localidades atendidas, decreto tarifario (bcn.cl) y Diario Oficial del 22 de agosto de 2025.",
       "- Aguas Cordillera, Emol del 1 de Diciembre de 2026. SMAPA, Chócale de agosto de 2025 y Municipalidad de Maipú.",
       "- Sacyr Agua en Colina, Diario Oficial de 2025. Metrogas, página de pago revisada el 11 de Diciembre de 2026.", ""]
(dest / "PORTALES_PAGO.md").write_text("\n".join(md), encoding="utf-8")
sin_agua = [c for c in RM if not AGUA.get(c)]; sin_luz = [c for c in RM if not salida[norm(c)]["luz"]]
print("comunas", len(salida), "| sin agua", sin_agua, "| sin luz", sin_luz, "| luz con dos", sorted(ENEL & CGE))
