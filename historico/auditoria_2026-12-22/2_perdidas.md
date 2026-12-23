# Auditoría 2. Que ningún remate se pierda en silencio

Fecha 22 de Diciembre de 2026. Trabajo hecho solo en /home/claude/aud_2 y copias temporales. Sin internet, sin Haiku, sin Supabase. No se cambió código del proyecto. Los guiones que reproducen cada medición están en /home/claude/aud_2/_aud2_scripts (se corren desde la raíz con python3).

Base medida. copia_real.db, 63 ediciones (21 de Octubre al 22 de Diciembre), 4.781 avisos, 4.819 remates, 1.180 propiedades (bienes), 246 remates vigentes hoy, 2 causas agendadas. Capturas, 74 ediciones y 86 rollos. Las 9 pruebas del recorrido (cortador, procesar_edicion, republicaciones, nube, servidor, extraccion, interfaz, union_direccion, navegacion_logica) dan TODO OK, o sea ninguna detecta lo que sigue.

Dato tranquilizador medido. Ninguna de las 2 causas agendadas hoy (C-11543-2023 y C-14721-2023) está afectada por estos hallazgos, y las 62 ediciones distintas del 17 de Diciembre no muestran páginas faltantes (20 huecos de un día revisados, roles que salen antes y después pero no ese día. 18 no están en las páginas guardadas de ese día, y los otros 2 son 1-2025, un número tan corto que la búsqueda no distingue).

| ID | Severidad | En una línea |
|---|---|---|
| H2-01 | Alta | Una edición publicada a medias, con al menos una página 1616, se da por completa |
| H2-02 | Alta | Una edición cargada vacía o incompleta no se reintenta ni se recarga nunca, y su franja desaparece a los 7 días |
| H2-03 | Alta | Un aviso civil pegado a uno de juez partidor se descarta con él, sin alarma (C-574-2025) |
| H2-04 | Alta | "22 3 JUZGADO" se lee como 3° Juzgado Civil, sin alerta (5 causas) |
| H2-05 | Media | Avisos pegados que siguen visibles con datos mezclados o con una explicación falsa |
| H2-06 | Media | 7 causas quedaron sin fecha en todas sus publicaciones y no salen al buscar por día |
| H2-07 | Media | Dos propiedades de la misma causa publicadas en días distintos se funden en una |
| H2-08 | Media | La misma propiedad partida en varios bienes, la agenda sigue solo uno |
| H2-09 | Media | El cuadre no puede detectar texto perdido al recortar la página |
| H2-10 | Media | Tres rollos en una edición, 37 avisos duplicados y ninguna franja (13 de Noviembre) |
| H2-11 | Baja | Una edición que entra tarde borra "vale vista entregado" |
| H2-12 | Baja | Remates sin fecha que nunca caducan y remates sin tribunal que el filtro calla |
| H2-13 | Baja | Frases de los documentos que el código no cumple |

---

## H2-01. Una edición a medias se da por completa
Categoría. Fallo técnico y punto ciego. Severidad alta.
Ubicación. servidor/diario.py líneas 77 a 90 (revisar_captura solo mira "No se pudo leer" y cero páginas). motor/sincronizacion.py línea 16 (_INCOMPLETA). motor/lector_mercurio.py línea 42 (un cuerpo que falla al listarse se salta sin alarma).

Evidencia, VERIFICADO (m14.py). Se quitaron páginas finales a tres capturas reales y se pasaron por el programa.

| Edición | Página ausente | Avisos | Alarma del lector | Marca de la nube | Franja en el PC |
|---|---|---|---|---|---|
| 12 de Noviembre | C9 | 86 a 68 | "B11 dice que siguen avisos en C9, pero esa página no existe" | listo | ninguna, al_dia True |
| 25 de Octubre | F12 a F14 | 129 a 79 | ninguna | listo | ninguna, al_dia True |
| 18 de Diciembre | B15 | cambia el rollo principal, queda el de G | ninguna | listo | ninguna, al_dia True |

El caso del 12 de Noviembre es el más claro. El lector sí lo sabe, lo escribe en ediciones.alarmas, y nadie lo muestra.

El disparador es real. El 17 de Diciembre a las 6:31 el cuerpo B tenía 9 páginas y después 12 (bitácora del 21, punto 1), n = 1 de 63 ediciones. Ese día faltó la sección completa y se notó. Si hubiera faltado solo una parte, habría quedado "listo". Que eso ocurra es SUPUESTO, 30% en los próximos seis meses. El arreglo de diario.yml no lo cubre, porque solo reintenta cuando hay problema detectado.

Impacto. Los remates de las páginas finales no existen para Diego ese día. La republicación de los días siguientes salva la mayoría, no los que salen una sola vez.

Arreglo mínimo. Hay una señal de cierre muy limpia. En 84 de 86 rollos la última página trae el código de la sección siguiente después de la 1616, y en 0 páginas intermedias aparece (m15.py). Las 2 excepciones son B11 del 13 de Noviembre, que de verdad quedó cortada, y B10 del 13 de Octubre (falsa alarma). Propuesta. En revisar_captura, problema si la última página de un rollo no cierra la sección o si alguna alarma dice "esa página no existe". Eso reintenta, y en el último intento marca incompleta. Sumar las dos alarmas a _INCOMPLETA.
Aplicación. Seguro. Una falsa alarma cuesta reintentos y una franja ámbar.

## H2-02. Una edición vacía o incompleta no se recupera sola
Categoría. Vacío operativo. Severidad alta.
Ubicación. servidor/diario.py línea 210 (pendientes solo toma sin marca o fallida) y estado_marca en correr. interfaz/nube.py líneas 146 a 155 (si la fecha ya está en la base, no se vuelve a cargar). .github/workflows/diario.yml, paso "Mirar si la edición ya quedó hecha". motor/sincronizacion.py línea 12 (VENTANA = 7).

Evidencia, VERIFICADO (m16.py, Supabase de mentira y la captura real del 17).
- Con marcas sin_remates, incompleta, fallida, listo y tres días sin marca, la nube solo reintenta la fallida y los sin marca.
- El PC carga la edición sin_remates con 0 avisos. Después la nube pasa a tener la captura completa con marca listo. El PC responde cargadas [] y la base sigue con 0 avisos.
- El 24 de Diciembre la franja de esa edición del 17 ya no sale, aunque siga vacía.

El 21 de Diciembre se resolvió a mano (borrar la fila de la base, mover la captura y borrar dos archivos en Supabase). La causa de fondo no quedó anotada como pendiente en ESTADO_PROYECTO.md. El arreglo de INTENTO_FINAL reduce la frecuencia, pero si la edición sigue incompleta a las 8:35 el resultado es el mismo. Lo mismo vale para una página que no se pudo leer (marca incompleta). F2-07 del reporte del 30 de Octubre cubría solo lo que Haiku dejó sin leer.

Además, correr el flujo a mano con esa fecha tampoco sirve, porque la marca existente corta la lectura.

Impacto. Un día entero de remates (31 avisos el 17 de Diciembre) queda fuera, y pasada una semana nada lo recuerda.

Arreglo mínimo. a) pendientes toma también sin_remates, e incompleta por páginas, con un tope de reintentos usando intentos/FECHA.txt. b) El PC recarga una edición local que tiene 0 avisos cuando la marca ya dice listo. Con 0 avisos no hay agenda ni claves que cuidar. c) La franja de una edición vacía no caduca a los 7 días.
Aplicación. a) y b) para ediciones de 0 avisos son seguros. Recargar una edición que ya tiene avisos necesita decisión de Diego, porque reemplaza filas.

## H2-03. Un aviso civil pegado a un juez partidor se descarta con él
Categoría. Fallo técnico, contradice una decisión escrita. Severidad alta.
Ubicación. db/carga.py líneas 94 a 105 y 227 (motivo_descarte mira los primeros 300 caracteres y descarta el trozo entero). motor/cortador.py línea 93 (INICIO) y líneas 209 a 216 (campo revisar).

Evidencia, VERIFICADO (m5.py). C-574-2025 del Juzgado de Letras de Colina, remate el 17 de Diciembre a las 13:00, propiedad en Villa Alegre, mínimo $15.960.356. Se publicó del 27 al 30 de Noviembre. En 3 de las 4 ediciones (27, 29 y 30, avisos 106, 106 y 73) quedó dentro de "REMATE PARTICIONAL..." y se guardó como descartado por juez partidor. Solo el 28 se ve. Consulta. SELECT edicion FROM v_buscador WHERE rol='574' AND tribunal LIKE '%Colina%' devuelve solo el 28 de Noviembre.

Es la misma falla de C-10-2025 de Peñaflor (Noviembre), arreglada solo para esa frase. Aquí el aviso anterior termina en un correo sin punto ("jmvglegal@gmail.com JUZGADO DE LETRAS DE COLINA"). Si hubiera salido solo esos tres días, Diego no tendría forma de saberlo. Un descartado no aparece en ninguna vista. n = 2 causas en 63 ediciones entre 132 textos descartados distintos. Los demás descartes revisados son correctos.

Además el cortador promete que un trozo dudoso "se marca para revisión y nunca se descarta" (línea 12), pero el campo revisar no lo lee ningún archivo de la carga, solo pruebas y foto_cortador (grep de ".revisar"). En las 63 ediciones se marcaron 19 trozos.

Arreglo mínimo. a) Agregar el comienzo JUZGADO DE LETRAS DE en mayúsculas seguido de rematará. Medido sobre las 74 capturas junto con otros tres comienzos (m19.py), separa C-574-2025 los tres días. b) Red de seguridad. No descartar un trozo cuyo texto, después del comienzo, traiga un encabezado de juzgado civil o de letras en mayúsculas con rol, y mostrarlo con alerta.
Aplicación. Seguro para ediciones nuevas. Recargar las viejas no hace falta (decisión de Diego del 10 de Noviembre y el remate ya pasó).

## H2-04. El signo de grado impreso como 3 cambia el tribunal
Categoría. Fallo técnico. Severidad alta.
Ubicación. motor/extraccion.py línea 438 (_ORDINAL) y línea 450 (_TRIBUNAL).

Evidencia, VERIFICADO (m3.py y m18.py). Algunos avisos llegan con " 3 " en vez de "°" ("REMATE 22 3 JUZGADO CIVIL DE Santiago, Huérfanos N 3 1409, Piso 17 3"). El programa toma el 3 como número del tribunal y no deja alerta del tribunal.

| Causa | Tribunal verdadero | Guardado | Ediciones malas |
|---|---|---|---|
| C-15569-2025 | 22° | 3° | 4 de 4, 23 al 26 de Noviembre, remate 21 de Diciembre |
| C-11769-2025 | 16° | 3° | 3 de 4 |
| C-21355-2023 | 2° | 3° | 1 de 2 |
| C-1753-2025 | 21° | 3° | 1 de 4 |
| C-14301-2024 | 7° | 3° | 1 de 4 |

En 4 de las 5 el mismo aviso salió otro día con "°", lo que confirma el tribunal verdadero. En C-15569-2025 el 22° sale del propio texto. Buscar C-15569-2025 filtrando 22° Juzgado Civil da 0 resultados, y filtrando 3° da 1 sin ninguna alerta (m22.py). La única señal en toda la base fue indirecta, la alerta de costumbre en C-1753-2025.

Impacto. Diego iría al tribunal equivocado con un vale vista a la orden del tribunal equivocado. Tampoco se aplican las reglas propias (2°, 11°, 14° y 24°), y la propiedad queda partida en dos bienes.

Arreglo mínimo. Aceptar un 3 suelto entre el número y JUZGADO como signo de grado, con alerta roja. Medido sobre todos los avisos visibles, cambian 10 avisos de 5 causas, los 10 correctos, y 0 más.
Aplicación. El código es seguro. Pasarlo a la base real cambia claves de 5 causas con remate ya pasado, no vale la pena.

## H2-05. Avisos pegados visibles con datos mezclados o mal explicados
Categoría. Fallo técnico. Severidad media.
Ubicación. motor/cortador.py línea 93, motor/extraccion.py regla de las dos fechas (cercanas), motor/republicaciones.py alertas_cuadre.

Evidencia, VERIFICADO.
- C-340-2022 de Illapel. En su última publicación (13 de Diciembre) lleva pegado "EN QUINTO LLAMADO SE REMAtará el 18 de diciembre..." de un juez partidor. Los dos remates eran el mismo día, así que no saltó la alerta de pegado. La modalidad pasó de Zoom a Google Meet (el vale vista ya estaba en rojo desde antes). La ficha usa la publicación más nueva, o sea la mala. Quedó anotado como cambio de modalidad.
- C-14497-2024 del 22° Civil, remate el 18 de Enero, estuvo escondido el 14 y el 15 de Diciembre dentro de C-3923-2025. La alerta decía "Es un error de escritura del aviso. Confirma en el tribunal cuál es el correcto", que es falso, eran dos avisos. Buscar 14497 no daba nada hasta el 16, cuando salió separado.
- C-23100-2024 (12 de Diciembre) y C-12450-2024 (20 de Diciembre), vigentes, quedaron ese día sin tribunal, fecha ni vale vista. Los salva su publicación anterior, en otro bien.
- La misma alerta falsa de "error de escritura" sale en causas acumuladas (C-4611-2023, 4 ediciones). Es F2-12, que sigue.

Arreglo mínimo. Tres comienzos nuevos después de punto. "EN ... LLAMADO", "EXTRACTO PARA PUBLICACIÓN" y "SEÑOR JUEZ ÁRBITRO". Medidos en 74 capturas junto con el de H2-03 (m19.py), cambian 16 ediciones y todos los trozos nuevos empiezan un aviso de verdad. Y cuando hay dos roles, la alerta debe decir "pueden ser dos avisos pegados o un error del aviso", y nombrar el segundo rol para que se pueda buscar.
Aplicación. Seguro, con la medición de foto_cortador que ya pide el proyecto.

## H2-06. Causas que nunca muestran su fecha
Categoría. Fallo técnico e incongruencia con ESTADO. Severidad media.
Ubicación. motor/extraccion.py línea 45 (VERBO termina en \b) y la excepción "entreg" de la regla de las dos fechas. interfaz/datos.py, buscar con fecha.

Evidencia, VERIFICADO (m12.py, m18.py, m22.py). Desde el 10 de Noviembre, 7 de 612 propiedades nuevas (1,1%) quedaron sin fecha en todas sus publicaciones. C-3327-2025 ("subastará7 diciembre 2026"), C-16306-2024 ("subastar á17 diciembre 2026"), C-6229-2025 ("subasta 02-12-2026", la fecha con guiones no se lee), C-18383-2023, C-18874-2024 y C-21941-2024 (la fecha queda lejos del verbo) y C-17726-2024. En esta última el plazo del vale vista dice "acompañar" y no "entregar", y el programa la trató como dos avisos pegados en sus 4 ediciones.

ESTADO_PROYECTO.md línea 47 dice que el día pegado a la palabra anterior se lee igual. Con "subastará7" no, porque \b no corta entre una letra y un dígito.

Impacto. Salen al fondo de la lista general con su alerta, así que no hay silencio total. Pero al hacer clic en el 17 de Diciembre aparecen 59 remates y faltan 3 de estas causas, sin decirlo.

Arreglo mínimo. Cambiar el \b final por (?![a-zñ]). Medido, cambian 5 avisos de 2 causas, los 5 correctos, 0 más. Sumar "acompañ" a la excepción. En la lista de un día, una línea "además hay N remates sin fecha leída".
Aplicación. El primero es seguro. El resto necesita medirse antes.

## H2-07. Dos propiedades de una causa se funden en una
Categoría. Fallo técnico. Severidad media (n = 1 real).
Ubicación. db/carga.py líneas 299 a 315 (si la causa trae un solo remate ese día, la clave es la causa).

Evidencia, VERIFICADO. C-2860-2025 del 27° Civil, bien 555. Del 8 al 11 de Noviembre es el departamento 610 (fojas 82686 N° 116606). Del 11 al 14 de Diciembre es el departamento 1713 (fojas 2694 N° 4001). El programa anotó "nuevo llamado" y diría que el remate del 610 "no se hizo", algo que no sabe.

Si las dos estuvieran vigentes a la vez, la segunda tapa a la primera. Simulado (m20.py), con el 610 agendado para el 5 de Enero, el calendario pasa a mostrar el 1713 el 7 de Enero y el buscador ya no muestra el 610. Sale el aviso de cambio de dirección y fecha, así que en la agenda se nota, en el buscador no.

Arreglo mínimo. Al unir por causa, comparar fojas y número (sin el año) con la publicación anterior. Si las dos existen y no comparten ninguna, es otro bien. En toda la base eso separa 1 caso, el correcto. No usar el año, porque C-6648-2025 lo trae mal escrito (2010 y 2020).
Aplicación. Toca las claves. Decisión de Diego y respaldo previo.

## H2-08. La misma propiedad en varios bienes
Categoría. Fallo técnico, resto de F2-01. Severidad media.
Ubicación. db/carga.py líneas 299 a 330.

Evidencia, VERIFICADO (m2.py y m11.py). 11 causas con la misma propiedad en más de un bien, sin contar las que no tienen tribunal leído. Vigentes hoy 3.
- C-5085-2024 del 17° Civil, remate el 3 de Marzo de 2027, 3 bienes. La regla B de F2-01 no actúa porque la inscripción "Fs 2031 Vta N° 2246" no se lee y la identidad queda vacía.
- C-21126-2024, remate mañana 23 de Diciembre, 2 bienes. El diario imprimió dos días "JUZGADO CIVIL SANTIAGO" sin el 23°.
- C-10-2025 de Peñaflor, remate el 15 de Enero.
Pasadas. C-253-2025 (el lote 17 salió solo entre dos publicaciones de tres lotes), C-10355-2024, C-4613-2024, C-1602-2023 y las 4 de H2-04 que cambian de tribunal.

La alerta posible_republicacion solo compara texto idéntico. Salió en C-5085-2024 y C-4613-2024, y no en C-253-2025, C-10355-2024, C-21126-2024 ni C-10-2025.

Impacto. Si Diego agenda un bien y el cambio de fecha llega al otro, no hay aviso. El reporte del 30 de Octubre ya propuso una revisión de consistencia al cargar (idea 1 de su cierre) y no se hizo.

Arreglo mínimo. a) Leer "Fs N Vta N°" como inscripción. b) Alerta "posible misma propiedad" cuando otro bien tiene el mismo rol y año y el mismo mínimo con la misma fecha y hora, sin unir nada. Con esa regla salen también lotes distintos de igual mínimo, así que debe ser solo aviso.
Aplicación. b) es segura (solo alerta). Unir bienes existentes necesita decisión de Diego.

## H2-09. El cuadre no puede ver lo que se pierde al recortar
Categoría. Punto ciego. Severidad media.
Ubicación. motor/navegacion_logica.py (CORNISA acepta cualquier espacio) contra motor/cortador.py líneas 24 a 27 (exige tres renglones exactos). motor/procesar_edicion.py, desde_captura (los roles se cuentan del rollo ya recortado).

Evidencia, VERIFICADO (m21.py). En la captura del 26 de Octubre se dejó la cornisa de B10 en un solo renglón. La navegación sigue viendo 8 cornisas, el recorte devuelve vacío, los avisos bajan de 102 a 62, y la edición queda ok, sin alarma, al_dia True. El cuadre compara los roles del rollo con los avisos cortados del mismo rollo, por eso ha saltado 0 veces en 63 ediciones y no puede saltar por esto.

No ha pasado. n = 0 en 74 capturas. Hace falta un cambio de formato del diario (SUPUESTO, 5% al año).

Arreglo mínimo. Alarma "Cuadre." si una página con cornisas queda vacía o sin avisos tras el recorte.
Aplicación. Seguro.

## H2-10. Tres rollos en una edición
Categoría. Fallo técnico. Severidad media.
Ubicación. motor/procesar_edicion.py línea 391 (compara solo con el primer rollo). motor/navegacion_logica.py (varios rollos dan una nota, no una alarma).

Evidencia, VERIFICADO. El viernes 13 de Noviembre la sección pasó de B11 a C8 sin flecha impresa, y G repitió todo. Quedaron 3 rollos. La base tiene 140 avisos ese día. Comparando cada aviso con todos los ya aceptados quedan 103 (m19.py). O sea 37 duplicados, 31 propiedades con dos avisos el mismo día, 76 alertas "solo aparece en el cuerpo C" o "G", casi todas falsas porque el aviso sí está en el otro cuerpo, y C-4613-2024 partida en tres bienes. C-1445-2024 quedó cortado entre B11 y C8. Lo salvó que G lo traía entero. Un día que no sea viernes ese aviso queda roto, sin tribunal o sin rol.

La edición dice con_alarmas en la base, pero ninguna franja lo mostró.

Arreglo mínimo. Cambiar la línea 391 para comparar con todos los avisos aceptados. En las 74 capturas cambia solo el 13 de Noviembre. Y si un rollo no cierra la sección (H2-01) y el siguiente cuerpo empieza en minúscula, encadenarlos o avisar.
Aplicación. La línea 391 es segura.

## H2-11. Una edición tardía borra "vale vista entregado"
Categoría. Acoplamiento frágil. Severidad baja.
Ubicación. motor/republicaciones.py línea 149 (ya_avisados usa bien y remate nuevo).

Evidencia, VERIFICADO por simulación (m20.py). Nuevo llamado cargado el 18, Diego marca entregado y visto, después entra la edición del 17 con la misma propiedad. vv_entregado vuelve a 0 y el aviso de nuevo llamado sale otra vez. El 22 de Diciembre entró tarde la del 17. n real = 0, no había causas agendadas en ese caso.
Arreglo mínimo. No reiniciar si el mismo bien ya tenía un nuevo_llamado con la misma fecha nueva.
Aplicación. Seguro.

## H2-12. Ruido sin fecha y filtro de tribunal que calla
Categoría. Vacío operativo. Severidad baja.
Ubicación. interfaz/datos.py, buscar.

Evidencia, VERIFICADO (m10.py, m17.py). Hoy 22 de los 246 vigentes no tienen fecha, el más viejo del 22 de Octubre. Los sin fecha no caducan nunca, y tapan al que sí importe. Además 21 propiedades visibles no tienen tribunal (51 avisos). Al filtrar por tribunal se omiten sin decirlo, mientras que los sin modalidad sí se muestran al fondo (decisión del 11 de Noviembre). "JUZGADO DE CIVIL" (F2-09) sigue sin leerse, n = 3 causas (C-10624-2025, C-9218-2025 y C-3127-2024).
Arreglo mínimo. Leer "JUZGADO DE CIVIL". Los sin tribunal al fondo cuando se filtra por tribunal. Los sin fecha con edición de más de 60 días fuera de los vigentes, igual que DIAS_FECHA_ERRADA.
Aplicación. Lo primero es seguro. Lo demás cambia lo que Diego ve, preguntarle.

## H2-13. Frases de los documentos que el código no cumple
Categoría. Incongruencia. Severidad baja.
- ESTADO_PROYECTO.md línea 98, "Alarma si ... una página con cornisa no se conecta con nada". El código solo deja una nota. Caso real, C8 del 13 de Noviembre.
- ESTADO_PROYECTO.md línea 97, "Si dos cuerpos repiten avisos se unen sin duplicar". Falso con tres rollos (H2-10).
- ESTADO_PROYECTO.md línea 47, día pegado a la palabra anterior (H2-06).
- ESTADO_PROYECTO.md línea 194, "roles perdidos encienden la franja ámbar". Cierto solo para una pérdida que hoy no puede ocurrir (H2-09).
- motor/cortador.py línea 12, "nunca se descarta" (H2-03).
- .github/workflows/diario.yml línea 3, "los siguientes no hacen nada". Desde F2-05 el de las 8:35 siempre corre.
- ESTADO_PROYECTO.md, Próximo paso, punto 7 a) y b). Dan por cerrado el 17 de Diciembre sin dejar anotado que la nube y el PC no se recuperan solos (H2-02).
Aplicación. Corregir los textos es seguro, mejor junto con cada arreglo.

---

## Orden sugerido
1. H2-01 y H2-02 a) y b), que protegen un día entero.
2. H2-04, H2-03 y H2-05, cambios cortos de lectura ya medidos.
3. H2-10 (una línea), H2-06 (el \b), H2-09 y H2-11.
4. Con Diego. H2-07, H2-08 y lo visible de H2-12.

## Preguntas para Diego
1. Si la nube vuelve a leer mejor una edición que ya tiene avisos, ¿el PC la reemplaza solo o te pregunta antes?
2. Cuando la misma causa sale otro día con otra inscripción, ¿la separamos como otra propiedad?
3. Al filtrar por tribunal, ¿quieres ver al fondo los remates sin tribunal leído?

## Revisado sin hallazgo nuevo
El tope de 300 resultados del buscador avisa en pantalla cuando corta. No se encontraron avisos de remate civil de inmueble fuera de la sección 1616 en las páginas guardadas (búsqueda por palabras, no lectura completa). Ninguna propiedad pasó de tener fecha a no tenerla dentro del mismo bien (F2-10 sigue en n = 0, aunque los pegados llegan al mismo efecto en un bien aparte). La página abierta de un día para otro muestra la franja negra al cambiar el día.

## Lo que no se pudo comprobar
- Marcas reales de Supabase, registros de GitHub Actions y cron-job.org. Sin acceso.
- Las páginas que el lector no marcó con la 1616 no se guardan, así que una página de remates sin cornisa no se puede detectar después.
- Si el diario impreso muestra "°" o "3" en H2-04. Solo se tiene el texto del visor.
- El arreglo de INTENTO_FINAL en la nube real, sigue pendiente de ver actuar.
- Si El Mercurio publica el 25 de Diciembre y el 1 de Enero. Si no publica, el programa dejaría marca fallida y franja negra hasta 7 días (SUPUESTO, no probado con el sitio).
- Las mediciones de arreglos se hicieron sobre una copia del código, sin correr las 21 pruebas con ellos aplicados.
