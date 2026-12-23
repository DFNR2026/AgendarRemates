# Auditoría 4. Coherencia documental de Agendar_Remates

Fecha 22 de Diciembre de 2026. Copia revisada /home/claude/aud_4 (no se modificó). E = ESTADO_PROYECTO.md, L = línea.

**Qué se hizo.** Leídos completos E, los otros documentos vivos y las bitácoras del 20 de Octubre al 22 de Diciembre. Las bitácoras del 14 al 18 de Octubre se leyeron recortadas por línea (y la del 15 y la del 17 no hasta el final), los REPORTE_* por partes. Contraste con código, base (solo lectura), .bat, flujo de GitHub e HISTORIAL_GIT.txt. Las 21 pruebas se corrieron en otra copia (/tmp) con python3 y las 21 dan TODO OK.
**Qué no se pudo ver.** GitHub, Supabase, cron-job.org, las tareas programadas, config.py, la carpeta respaldos y las subcarpetas de Escritos_PJUD que E nombra y no vienen en la copia.

**Diagnóstico.** E mide 89.104 bytes en 314 líneas. Dos tercios es registro ya guardado en bitácoras. El problema no es solo el largo. El registro usa los mismos verbos que lo vigente ("falta", "LO QUE SIGUE", "PENDIENTE"), así que lo muerto se lee como vivo. La parte viva cabe en unos 30 a 35 KB (estimación).

| Parte de E | Bytes | Vigente |
|---|---|---|
| Cabecera L3 | 4.605 | una o dos frases |
| Decisiones L12 a L69 | 29.652 | más de la mitad |
| Dónde estamos L105 a L240 | 20.904 | unas 15 líneas |
| Próximo paso L246 a L299 | 21.360 | unas 15 líneas (L265 a L298, 13.481 bytes, son registro) |

---

## Severidad alta

### H4-01. E dice que los feriados de 2027 son provisorios y que falta la lista oficial. Ya está cargada
Categoría incongruencia. VERIFICADO.
- E L62 "PENDIENTE ... Los feriados 2027 están cargados como PROVISORIOS ... reemplazar db\feriados_2027.csv". Lo repiten L41, L151 ("Esperar la lista oficial"), L273 y L299.
- db/feriados_2027.csv trae 17 filas con fuente "lista oficial publicada en El Desconcierto y Meganoticias, consultada el 21 de Diciembre de 2026". La tabla feriados de copia_real.db tiene las mismas 17. Commit 9310921. BITACORA_2026-12-21 punto 4. test_feriados exige que ya no diga PROVISORIO.
- E L41 agrega que hay dos tareas programadas, el 28 de Diciembre de 2026 y el 2 de Marzo de 2027, que buscan esa lista. Ningún documento dice que se hayan cancelado (SUPUESTO 85% que siguen vivas).
Impacto. En seis días la tarea avisa al teléfono, el chat abre E, lee PENDIENTE y rehace un trabajo terminado. Puede reemplazar un archivo bueno por otro.
Matiz. La fuente es prensa, no un sitio oficial (feriados.cl no respondió). El CSV la llama "lista oficial publicada en". Conviene dejar escrito ese origen.
Corrección. L62 "Feriados 2027 cargados el 21 de Diciembre (17). En diciembre de 2027 cargar 2028". Quitar las otras menciones. Seguro solo en el documento. Cancelar las dos tareas necesita a Diego.

### H4-02. El 17° Civil exige un certificado para participar y la ficha no lo muestra, porque los documentos lo llaman "totalmente irrelevante"
Categoría laguna de info y contradicción entre documento y avisos. VERIFICADO en avisos, código y salida de la ficha. El alcance del texto es discutible (ver matiz).
- E L57 "El Registro de Deudores de Alimentos es irrelevante y no se lee". REQUISITOS_PARTICIPAR.md L23 "totalmente irrelevante. No se lee ni se muestra". motor/requisitos.py L17 lo aplica.
- C-7264-2024 del 17° Civil, remate el 30 de Diciembre de 2026 a las 10:30, dice que la persona natural "deberá contar con el correspondiente certificado", bajo apercibimiento de no ser admitida como postor.
- Salida real de requisitos.para_ficha para esa causa. Correo, Clave Única, contacto y compra para otro. Ninguna mención al certificado. En toda la base hay 0 alertas con la palabra alimentos.
- Son 8 causas del 17° Civil con esa frase (7264-2024, 9691-2022, 9836-2023, 3539-2023, 10956-2024, 12550-2014, 3041-2025, 8964-2023). Una es futura.
- La bitácora del 13 de Noviembre ya lo había visto (punto 5, 17°, 6 causas) y lo dejó fuera (punto 18).
Impacto. Diego va a un remate del 17° Civil con todo lo que dice la ficha y no lo admiten.
Matiz. La decisión de Diego es explícita y sigue vigente, no se toca. La frase puede referirse solo a la persona por quien se presenta el postor. Pero la decisión se escribió como regla general, y aquí es un documento de admisión. Además Escritos_PJUD/LEEME_ESCRITOS.md L18 lo llama obligatorio después de adjudicar, que es otra etapa.
Corrección. Preguntar a Diego si se hace una excepción para el 17° Civil, como la que hizo el 26 de Noviembre con la firma electrónica. NECESITA DECISIÓN.

### H4-03. El Próximo paso está desordenado, mezcla registro con pendientes y manda a leer una auditoría cerrada
Categoría redundancia y pasos innecesarios. VERIFICADO.
- La numeración es 1, 2, 3, 4, 5, 7, 6, (6 otra vez, L267), 7. Hay dos puntos 7 (L258 y L299). L273 remite a "los otros pendientes del punto 7" y es el segundo.
- L252 ordena a todo chat leer REPORTE_AUDITORIA_2026-10-30.md (45.457 bytes), cuyas etapas A, B y C están cerradas.
- L256 presenta la etapa C como abierta, con F1-03, F1-07, F2-13 y F3-08, y dice que "siguen pendientes con el abogado la pregunta 5" y el jueves anterior del 22° Civil. L198 a L201 dan las cuatro por hechas, L203 dice que la 5 se respondió, y el jueves anterior se lee por código desde el 11 de Noviembre (motor/vale_vista.py L404, 159 remates calculados con esa frase).
- L260 "Falta el push de Diego". Ya está hecho (commit f7360b7, BITACORA_2026-12-22 punto 1, HISTORIAL_GIT.txt).
- L299 lista como pendiente "Un campo Mínimo en las causas a mano". L220 lo da por OMITIDO por decisión de Diego (bitácora del 10 de Noviembre, punto 24).
- L299 "Opción sin decidir" de cargar los remates futuros de las capturas anteriores al 21 de Octubre. Medido hoy en interfaz_prueba.db (ediciones del 1 de Septiembre al 21 de Octubre). Queda 1 remate futuro y ya está en la base real. La opción no tiene objeto.
- Los pendientes vivos están dentro de un párrafo que empieza con "REGISTRO" (L265, letras a a f). Uno existe solo ahí, la regla ofrecida del 24° Civil.
Impacto. Cada chat gasta lectura en trabajo cerrado y puede reabrir la etapa C o llevar al abogado una pregunta ya respondida. Lo que sí espera respuesta queda escondido.
Corrección. Reescribir la sección con tres partes, al abrir, pendientes y futuros (contenido en la tabla 2). Seguro.

### H4-04. Nadie sabe cuándo vence la llave que despierta la nube
Categoría laguna de info. VERIFICADO que no está escrito. Fecha desconocida.
- BITACORA_2026-10-20 punto 25. La llave de GitHub "cron-job Agendar" vive solo en cron-job.org, "Diego anotó su vencimiento (fecha no registrada aquí)". E no menciona ni la llave ni su vencimiento (L188 solo dice que hay tres trabajos).
- diario.yml explica que cron-job.org es el despertador principal, porque GitHub atrasa o no dispara sus horarios.
Impacto. Al vencer, las corridas dejan de partir a la hora y queda solo el respaldo de GitHub. El chat que lo investigue no tiene la pista en E.
Corrección. Pedir la fecha a Diego y anotarla en E con qué hacer. Sumar una sección corta "Si un día no llega la edición" (cron-job.org, Actions, marca en Supabase, límite de 7 días y 2 ediciones por corrida según servidor/diario.py L39 y L40). NECESITA A DIEGO por la fecha.

## Severidad media

### H4-05. Hay tres reglas distintas sobre quién hace commit, push y pruebas
Categoría reglas repetidas con versiones distintas. VERIFICADO.
- L310 "Diego no ejecuta comandos ... lo que toque GitHub lo hace Claude Code".
- L311 los commits los hace Claude, y Claude Code va una vez por semana, corre el .venv y hace el push con el "apruebo push".
- L250 "El push lo hace Diego en PowerShell".
Cuál rige. L250. Las bitácoras anotan pushes de Diego desde el 4 de Noviembre hasta el 22 de Diciembre. La última sesión de Claude Code con reporte es del 8 de Noviembre.
Consecuencia no escrita. La última corrida documentada con el .venv de Windows (Python 3.14) es del 1 de Noviembre. Desde entonces se prueba solo con el python3 del shell, y ninguna bitácora posterior nombra el .venv. La agenda y la nube corren en 3.14.
Corrección. Una sola regla. Commits Claude, push Diego, Claude Code solo cuando haga falta. Quitar "Último push b27935e", "1afa1ae" y "Los tres sin push" de L311, falsos hoy. Redactar es seguro. Si la corrida semanal con el .venv sigue vigente NECESITA DECISIÓN.

### H4-06. PREGUNTAS_ABOGADO.md dice que las costas no se suman. El programa las suma desde el 11 de Noviembre
Categoría contradicción. VERIFICADO.
- Pregunta 10 (L14) "las guarda aparte del mínimo y no las suma a nada". Decisión de Diego en E L52, en los remates en UF se suman enteras. Código en interfaz/datos.py L184 a L199 y agenda.html L260.
- Pregunta 11 (L15) "mostrarlo como ASUMIDO". Quitado el 4 de Noviembre (motor/extraccion.py L352). E L20 repite lo viejo.
- L27 y L34 dejan sin respuesta el jueves anterior del 22° Civil, ya resuelto en el código.
- L27 lista la 2 y la 4 como sin respuesta y L29 a L32 las da por resueltas.
- E L90 "Once dudas legales pendientes". Son 12 preguntas, 8 resueltas y 4 que Diego decidió no hacer. E L65 deja el sábado "como pregunta para el abogado", respondido el 4 de Noviembre.
Impacto. Un chat toma el documento como regla y "corrige" el monto del vale vista hacia abajo, o le hace repetir preguntas a Diego.
Corrección. Tabla de estado al comienzo, una línea por pregunta con la regla que usa hoy el programa, y las preguntas originales abajo. Seguro.

### H4-07. La ficha sigue diciendo "Depende de la pregunta 3 al abogado", que los documentos dan por respondida
Categoría incongruencia entre documento y programa. VERIFICADO.
- E L203 y PREGUNTAS_ABOGADO.md L21, pregunta 3 respondida. motor/vale_vista.py L128 a L130 la sigue agregando cuando el tope cae en día no hábil, y pone las 14:00 supuestas.
- 29 alertas en la base, 8 en avisos de remates futuros, 2 causas. C-2285-2020 del 1° Civil de San Miguel (hasta el 24 de Diciembre a las 14:00) y C-4937-2019 de Letras de Melipilla (hasta el 31 de Diciembre a las 14:00).
- La pregunta 12 queda viva solo para martes o jueves feriado (8 alertas, ninguna futura).
Lo que falta saber no es cómo se cuentan las horas, es a qué hora cierra la Secretaría ese día.
Impacto. Diego lee que depende del abogado, busca la respuesta y encuentra que ya la tiene. No se entera de que la hora es un supuesto.
Corrección. En el documento, separar la parte abierta (seguro). El texto de la alerta NECESITA DECISIÓN y toca código y pruebas.

### H4-08. La cabecera de E se contradice sola
Categoría poda .md. VERIFICADO.
- L3, 4.605 bytes en un párrafo. Dice "No queda ningún chat abierto" y "HAY DOS CHATS ABIERTOS". Dice que lo que sigue está en el punto 7 y, al final, que está en el punto 6. Dice "Ahora son VEINTE pruebas" (son 21). Da por último push 35f103b y a70ac28. Dice que las bitácoras llegan a BITACORA_2026-11-10.md y a BITACORA_2026-10-30.md.
- Fecha de actualización 21 de Diciembre, pero L259 ya trae lo del 22.
- El hallazgo F3-13 de la auditoría del 30 de Octubre ya decía que el encabezado estaba desactualizado. No se arregló y creció.
Corrección. Tres líneas. Fecha, estado en una frase y dónde está lo que sigue. Sin SHA de push, porque git log lo dice mejor. Seguro.

### H4-09. El mapa "Dónde estamos" muestra como abierto lo cerrado
Categoría incongruencia. VERIFICADO.
- L112 "falta aplicar los cambios de la parte 3.5", contra L75 y L122 a L127. L78 "La base hoy solo acepta zoom, presencial, mixta y sin_dato", y db/esquema.sql ya acepta en_linea.
- En curso pero terminados. L115 y L137 (motor parte 3), L180 (lector diario), L198 (etapa C con todo marcado).
- L175 "falta que Diego lo mire". La bitácora del 20 de Octubre, Apertura, dice que lo revisó.
- "Sin push", "sin commit" o "falta commit" en L127, L140, L147, L150, L194, L196, L197, L211 y L238. Todo está subido.
- L232 "base real pendiente de aprobación" y L234 aplicado.
- "Diego lo está probando" o "lo tiene que mirar" en L219, L228, L229, L230 y L235, de Noviembre, sin cierre escrito.
Impacto. El mapa se le muestra a Diego en cada cierre, así que hereda pendientes falsos.
Corrección. Mapa corto por bloques. Seguro. Lo que Diego nunca confirmó haber mirado se le pregunta una vez.

### H4-10. Decisiones reemplazadas que siguen escritas como vigentes
Categoría incongruencia. VERIFICADO salvo donde se indica.

| E dice | Rige hoy | Evidencia |
|---|---|---|
| L16 se mantienen los filtros del Mercurio. L38 los que no pasan quedan como "fuera de filtro" | No filtra (L17) | En la base hay 0 avisos fuera_filtro |
| L17 única exclusión JUEZ PARTIDOR | También árbitros, tribunal arbitral y tribunales no civiles | Base, descartados 313 partidor, 56 no civil, 4 arbitral. La decisión del arbitral no está en Decisiones, solo en L200 |
| L20 ASUMIDO destacado | Sale solo el mínimo, sin etiqueta | motor/extraccion.py L352 |
| L28 oscuro café y caramelo | Grafito y cian (L27, que va antes) | Bitácora del 22 de Octubre, puntos 14 a 16 |
| L29 "Actualizar ahora" o lector programado, para más adelante | Hechos los dos | servidor.py /api/actualizar, diario.yml |
| L32 tres meses apilados | Mes actual y siguiente | Bitácora del 18 de Octubre, puntos 51 y 60 |
| L32 recuadro "Cálculo de VV por UF" | UF automática y del SII | Bitácoras del 5 y 11 de Noviembre |
| L39 cabecera con la leyenda | Leyenda eliminada | E L69 |
| L39 dirección de C-8034-2020 vacía | Se cargó el 10 de Noviembre. Hoy agenda_manual tiene 0 filas | E L213, base |
| L49 "sin regla todavía ... Diego irá al tribunal" | Regla del 14° aplicada | motor/reglas_tribunal.py |
| L67 el motor "después se traspasa" | Traspaso hecho el 17 de Octubre | E L190 |
| L69 columna "derechos de agua" | "Derechos de aseo" | agenda.html, COLS_V |
| L69 "Diego lo revisa" | Revisión cerrada | E L261 |

Además L40 tiene la frase cortada ("punto 24). y Diego puede escribirla a mano") y explica primero lo falso y después la corrección.
Corrección. Dejar solo la versión que rige, con la fecha y su bitácora. Seguro, porque cada reemplazo tiene decisión escrita.

### H4-11. No está escrito el estado de los hallazgos menores de la auditoría de Octubre
Categoría laguna de info. VERIFICADO que falta en E y en las bitácoras. No revisé en el código si alguno quedó resuelto de paso.
- L257 dice que F3-04, F3-05 y F1-04 Diego los deja sin hacer. L299 dice solo "Hallazgos del grupo 5 del reporte".
- Sin estado escrito. F1-05, F1-08, F2-07, F2-09, F2-10, F2-11, F2-12, F3-02, F3-09, F3-10, F3-11, F3-12.
- Resueltos por otra vía sin que el reporte lo diga. F1-02 (respuesta 3 del abogado), F1-06 (R3, 11 de Noviembre), F1-07 (regla del 14°).
Impacto. Quien siga el punto 3 vuelve a evaluar los 34. F3-04 puede dejar la agenda sin abrir y su descarte ocupa media línea.
Corrección. Una tabla de una línea por hallazgo en E, para no volver al reporte. Seguro armarla con lo escrito. Cerrar los que no tienen estado NECESITA DECISIÓN.

### H4-12. LEEME_BASE_DATOS.md y E describen 14 tablas. La base tiene 15
Categoría incongruencia. VERIFICADO.
- E L73 "14 tablas y 5 vistas". LEEME lista 14. Falta agenda_historial (11 de Noviembre) y la columna direccion de agenda_manual.
- LEEME L13 dice que descartado es solo JUEZ PARTIDOR y describe fuera_filtro como en uso.
- LEEME L38 explica qué pasa "mientras no exista la parte 3.7".
- LEEME L31 y E L34 y L35 tratan v_entregas_vv como parte de la agenda. Solo la usan las pruebas, ningún archivo de interfaz.
- No nombra las herramientas de mantención. db/igualar_a_recarga.py, db/recargar_ediciones.py, db/respaldo.py y los migrar_*.
Impacto. El próximo arreglo sobre la base real parte sin saber qué herramienta usar. Una corre si hay algo agendado y la otra se detiene.
Corrección. Actualizar tablas y agregar una sección de herramientas. Seguro. Si la visita al tribunal (L35) sigue en pie NECESITA DECISIÓN.

### H4-13. Bases de prueba sin las que las pruebas no corren, y no están en git ni en E
Categoría laguna de info. VERIFICADO.
- test_interfaz.py L194 copia agendar_remates_vacia_antes_carga_21oct.db. test_nube.py L46, L66, L228 y L236 usan interfaz_prueba_antes_18oct.db e interfaz_prueba.db. .gitignore excluye *.db.
- E no nombra las dos primeras. Por su nombre parecen respaldos viejos.
Impacto. Un chat que limpia la raíz las borra y dos pruebas fallan sin causa visible. Un clon de GitHub en otro PC (L15 no lo descarta) tampoco las pasa.
- Tampoco está escrito cómo instalar en otro PC ni cómo volver a un respaldo.
Corrección. Lista "No borrar" en E y un párrafo de recuperación. Seguro lo primero.

### H4-14. REQUISITOS_PARTICIPAR.md tiene dos listas de patrones fuertes y la destacada es la vieja
Categoría incongruencia. VERIFICADO contra db/requisitos_patron.json.
- La sección "Patrones fuertes" (L89 a L115) es del 13 de Noviembre. La vigente está en el último párrafo (L145) y calza con el json.
- Diferencias. 12° y 30° pierden Clave Única, 19° pierde cédula, 26° gana formulario. L115 dice que el 26° no tiene patrón fuerte.
- L18 "sus 20 mutaciones". Eran 41 el 26 de Noviembre.
- L127 dice que el 23° devuelve "el lunes hábil siguiente". db/procedimientos_tribunal.json dice "el día hábil subsiguiente". Con un remate en miércoles no es el mismo día.
- No menciona procedimientos_tribunal.json, que manda en el 23° desde el 18 de Diciembre.
Impacto. Se cree roto un patrón que ya no existe, o se va otro día a buscar un vale vista.
Corrección. Dejar solo la lista vigente y remitir al json. La tabla por tribunal del 13 de Noviembre se conserva por su columna Lectura, con la fecha en el título. La medición vieja está en la bitácora del 13, punto 5. Seguro. La devolución del 23° se confirma con sus bases.

### H4-15. BITACORA_TRASPASO_MERCURIO.md sigue pidiendo hacer un traspaso ya hecho
Categoría incongruencia. VERIFICADO dentro del proyecto. D:\Mercurio no estaba a la vista.
- L6 no se toca D:\Mercurio "hasta la etapa Traspaso". L67 "Pendiente antes del traspaso". L92 a L115 "Cómo empezar el traspaso". E L190 lo da por hecho el 17 de Octubre.
- L10 "Qué falla hoy en el Mercurio" es de antes del traspaso.
- L129 aplica Node 24 "solo después de que el ensayo quede verde". Quedó verde el 22 de Octubre (bitácora de ese día, punto 8) y sigue pendiente en E L299.
Impacto. Un chat del Mercurio que empiece por este archivo planifica de nuevo el traspaso.
Corrección. Nota de estado arriba y una lista corta de lo que falta llevar (Node 24, fechas del 10 de Noviembre, NO_CIVIL por decidir, F2-01 a F2-03). No borrar las lecciones. Seguro.

### H4-16. config_template.py pide la clave secreta de Supabase para el PC
Categoría incongruencia entre código y decisión. VERIFICADO.
- "SUPABASE_KEY = "" # clave secreta (secret o service_role)". Desde F3-08 el PC usa la publicable de solo lectura (E L201, bitácora del 1 de Noviembre, puntos 24 y 25).
- La nube la recibe del secreto de GitHub, no de la plantilla.
Impacto. Al rearmar config.py se pone de nuevo una llave que puede borrar el bucket.
Corrección. Cambiar el comentario por "clave publicable, solo lectura". Seguro.

### H4-17. El banco de rojos no se revisa desde que se creó y su análisis no cuadra
Categoría laguna y procedimiento que no funciona como se describe. VERIFICADO.
- ANALISIS_ROJOS.md dice 84 registros y 51 textos, y 3 en dirección. Los archivos tienen 151 y 27. El llenado del 15 al 17 de Octubre no se anotó.
- 0 de 178 registros con el campo revision lleno. "Falta la primera revisión semanal" es del 17 de Octubre. Las ediciones cargadas en la base real (21 de Octubre en adelante) no están.
- La mejora real se hizo de otra forma, leyendo 94 lecturas de la base el 11 de Noviembre.
Corrección. Anotar los conteos (seguro). Mantener el banco, reemplazarlo por la medición sobre la base o cerrarlo NECESITA DECISIÓN.

## Severidad baja

### H4-18. PORTALES_PAGO.md pide una revisión cerrada, repite su tabla y su generador no corre como se describe
VERIFICADO.
- L3 "queda para que Diego lo revise" y "Lista para revisar, agrupada" (L76 a L94). Cerrado el 21 de Diciembre. La lista repite la tabla por comuna.
- El archivo lo escribe db/generar_portales.py, así que una poda a mano se pierde al regenerar. El .md no lo avisa.
- `python db/generar_portales.py` termina en IndexError. Necesita una carpeta de destino, y deja ahí los dos archivos, también el json, que no llega a db/. Con destino, la salida es idéntica a la actual.
Corrección. Podar en el generador y regenerar, con el uso escrito. Seguro.

### H4-19. CORRETAJE_PROPIEDADES.md y E L83 tratan el valor de venta como tema sin tocar
VERIFICADO. CORRETAJE L28 y L53 "Falta definir de dónde sale el valor comercial" y "tampoco se toca ahora". La Tasación Inciti está en Ventas desde el 11 de Diciembre (interfaz/venta.py). Además se escribe Incity e Inciti. Lo que sí sigue pendiente es la columna de mandamiento. Corrección, una nota. Seguro.

### H4-20. "Cómo se corre" es un párrafo de unos 4.100 caracteres con un camino que no existe
VERIFICADO. L244 dice que una edición se termina con --retomar y que "la base real espera la aprobación de Diego". motor/procesar_edicion.py L496 rechaza siempre la base real, no hay forma de aprobarlo por ahí. En la base real carga y retoma interfaz/nube.py. Corrección, tabla de tarea y comando, y decirlo. Seguro.

### H4-21. El número de pruebas está escrito en varios lugares con cifras distintas
VERIFICADO. L3 veinte. L214, L252, L257 y L271 diecinueve. L244 y L251 veintiuna. Traspaso L111 dieciséis. Son 21. Corrección, "todas las pruebas\test_*.py" en un solo lugar. Seguro. Lo mismo con el permiso de borrar (L250, L307 y L311).

### H4-22. LEEME_BANCO_PRUEBAS.md no describe la mitad del banco
VERIFICADO. Sin mención, las carpetas 2026-10-10, 10-13, 10-22, 10-23, 10-25, 10-27, 11-05 y 11-07, requisitos, fotos_cortador y los uf_sii_*.htm. Las pruebas o los scripts nombran todas esas fechas y archivos (en alguna fecha la mención puede ser a capturas y no a esta carpeta). L19 dice que el nivel 2 "se agrega cuando", y existe desde L41. Corrección, una línea por carpeta. Seguro.

### H4-23. Los documentos vivos escriben el mes en número
VERIFICADO. La regla de E L304 dice nunca, y ella misma cierra con "2026-10-15". También L34, L38 y las formas ambiguas "06-10", "14-10" y "01-09" en L129, L133 y L154 a L160, además de PREGUNTAS_ABOGADO.md L3 y LEEME_BANCO_PRUEBAS.md. No aplica a nombres de archivo ni a comandos. Casi todo desaparece con la poda. Seguro.

### H4-24. La raíz tiene 68 archivos .md
VERIFICADO.
- 29 son REPORTE_*. Solo REPORTE_AUDITORIA_2026-10-30.md se cita en un documento vivo. Los otros 28 suman 260 KB, casi la mitad en REPORTE_MARCHA_BLANCA_2026-10-17.md (124 KB). Casi todos se citan solo desde bitácoras u otros reportes. REPORTE_COMMIT_PARTE2_2026-10-15.md no se cita en ninguna parte.
- 31 son bitácoras fechadas. E las nombra "bitácora del 13", así que se encuentran.
Corrección. Mover los 28 a historico\reportes sin reescribirlos y anotarlo en E. Ningún código los usa. Riesgo bajo, pero cambia el orden de la carpeta de Diego, así que conviene su visto bueno.

---

## Preguntas para Diego

1. H4-02. En el 17° Civil el aviso pide un certificado del Registro de Deudores para ser admitido. ¿Se muestra en la ficha como excepción?
2. H4-04. ¿Qué día vence la llave "cron-job Agendar"?
3. H4-01. ¿Se cancelan las tareas del 28 de Diciembre y del 2 de Marzo?
4. H4-05. ¿Sigue la corrida semanal de Claude Code con el .venv?
5. H4-07. ¿Se cambia la alerta para que diga que la hora de cierre es supuesta?
6. H4-11 y H4-17. ¿Se cierran los hallazgos menores sin estado y el banco de rojos?
7. Pendientes sin respuesta desde Noviembre. Umbral del patrón fuerte (80% y 10 causas) y regla del 24° Civil sobre quién toma el vale vista.

---

## Tabla 1. Lo que se puede podar de ESTADO_PROYECTO.md

"Comprobado" significa que busqué el contenido y lo encontré en el lugar indicado. Los SHA que no están en bitácoras están en HISTORIAL_GIT.txt.

| Líneas | Qué es | Por qué es seguro | Dónde queda |
|---|---|---|---|
| L3 desde "Antes, última actualización" | Historia de cabeceras | Falsa hoy (H4-08) | Bitácoras del 29 de Octubre al 21 de Diciembre. Comprobado |
| L16 | Filtros del Mercurio | Reemplazada por L17 | Bitácora del 15 de Octubre, punto 32. Comprobado |
| L20, parte ASUMIDO | Etiqueta quitada | Respuesta 11 | Bitácora del 4 de Noviembre, punto 4. Comprobado |
| L28, colores | Café y caramelo | Reemplazada por L27 | Bitácora del 21 de Octubre, puntos 17 a 20. Comprobado |
| L29, última parte | "Para más adelante" | Hecho | Bitácoras del 18, puntos 37 a 39, y del 20 de Octubre. Comprobado |
| L32 y L33, detalle de bosquejos | Diseño inicial | Construido y cambiado | Bitácora del 18 de Octubre, puntos 15 a 23, 51 y 60. Comprobado |
| L40, lo creído el 5 de Noviembre | Corregido | Dejar solo la regla actual | Bitácoras del 5, puntos 10 a 12, y del 11 de Noviembre, puntos 23 a 26. Comprobado |
| L49 desde "Lo que sigue es la evidencia" | Evidencia previa del 14° | Regla aplicada | Bitácoras del 9, puntos 21 y 23, y del 11 de Noviembre, punto 19. Comprobado |
| L54, "abre con la última edición" | Cambiado | Rige Todas las ediciones | Bitácora del 14 de Diciembre, punto 1. Comprobado |
| L67 | "Después se traspasa" | Hecho | E L190, BITACORA_TRASPASO L117. Comprobado |
| L69, ajustes | Historia de la tabla de venta | Dejar columnas, separación y fuentes de datos | Bitácoras del 11, segunda parte, y del 13 de Diciembre. Comprobado |
| L75 a L81 | Cambios de la parte 3.5 | Aplicados | Bitácora del 15 de Octubre, puntos 5, 6, 10 y 24 a 26, y LEEME_BASE_DATOS. Comprobado |
| L103, cifras del prototipo | 130 de 150 | Superadas, 61 de 61 en el banco | "130 de 150" está SOLO en E. Copiarla a la bitácora del día antes de borrar |
| L107 a L168 | Pasos del motor | Terminados | Bitácoras del 14 al 18 de Octubre. Comprobado por puntos citados, no línea por línea |
| L169 a L193 | Interfaz, nube, primera carga | Terminados | Bitácoras del 18 al 29 de Octubre. Comprobado |
| L194 a L206 | Etapas A, B, C y abogado | Terminadas | Bitácoras del 30 de Octubre al 4 de Noviembre. Comprobado |
| L207 a L238 | Mejoras de Noviembre y Diciembre | Terminadas | Bitácoras del 5 de Noviembre al 21 de Diciembre. Comprobado |
| L252 a L257 | Auditoría y etapas | Cerradas (H4-03) | Reporte y bitácoras del 30 de Octubre al 4 de Noviembre. Comprobado. Antes, pasar a E el estado de los menores (H4-11) |
| L259 y L261, L260 salvo lo pendiente | Hecho | Verificado el 22 | Bitácoras del 21, puntos 2, 5 y 6, y del 22 de Diciembre, punto 1. Comprobado |
| L264 | Espera resuelta | Cerrado por Diego | Bitácora del 11 de Diciembre, puntos 6 a 10. Comprobado |
| L265, L266 | Registro | Salvo los pendientes de la tabla 2 | Bitácoras del 11 de Diciembre y del 26 de Noviembre. Comprobado |
| L267 a L269 | Registro del 13 de Noviembre | Hecho, salvo el umbral | Bitácora del 13 de Noviembre, puntos 18 a 32. Comprobado |
| L270 a L281 | Registro del 11 de Noviembre | Hecho | Bitácora del 11 de Noviembre, puntos 9 y 19 a 39. Comprobado |
| L282 a L298 | Registro del 10 de Noviembre | Hecho u omitido por Diego | Bitácoras del 9, puntos 8 y 16, y del 10 de Noviembre, puntos 2 a 30. Comprobado |
| L299, partes cerradas | 88 contra 137, C-5618-2025, Caglevic, Mínimo a mano, capturas viejas, ventana negra, error 10053 | Cerradas o sin objeto | Bitácoras del 29 y 31 de Octubre, 4, 6, 8, 9 y 10 de Noviembre. Comprobado |
| L310, y L311 los SHA | Forma de trabajo vieja | Reemplazada (H4-05) | Bitácora del 17 de Octubre, puntos 19 y 24. Comprobado |

## Tabla 2. Lo que sigue vigente o pendiente y no se puede perder

| Tema | Líneas de E | Estado |
|---|---|---|
| Qué es y flujo | L5 a L10 | Vigente |
| D:\Mercurio solo consulta, rutas relativas | L14, L15 | Vigente |
| No filtra. Exclusiones partidor, árbitro, tribunal arbitral y no civiles | L17, L38, L60, L200 | Vigente. Falta sumar el arbitral a Decisiones |
| Carátula, inscripción y dirección, agenda por propiedad | L18, L19 | Vigente |
| Garantía sin base, 10% del mínimo | L20 | Vigente sin etiqueta |
| Regla del vale vista desde el texto, con las excepciones por tribunal | L22, L42, L43, L49, L56 | Vigente (24°, 11°, 14° y 2°) |
| Versión más nueva, aviso de fechas cambiadas, nuevo llamado | L23, L24, L31 | Vigente |
| Link por cada aviso, franjas negra y ámbar | L26, L29 | Vigente |
| Tema Grafito y cian, claro disponible, ficha bajo el calendario | L27 | Vigente |
| Ventana completa, Diego elige el día | L35 | Vigente. Cómo agrupar visitas, sin diseñar |
| "Desde" el día siguiente a la edición | L36, L64 | Vigente. Pregunta 9, que Diego no considera necesaria |
| Dato faltante avisado, quitar con X, historial | L37, L38, L55 | Vigente |
| Planilla en tarjeta y ficha | L39 | Vigente, sin leyenda |
| UF del SII, provisoria y a mano, costas enteras, imprimir vale vista | L40, L52, L53 | Vigente |
| Cómo llenar el vale vista y RUT | L44 | Vigente |
| Mensaje de sin dato como señal | L45 | Vigente |
| Revisar ficha, editar a mano omitido | L46 | Vigente |
| Fechas con errores del aviso, resguardo de fecha | L47, L50 | Vigente |
| Instrucciones vv-2 congeladas, ejemplo 9 por corregir si se cambia la versión | L48 | Vigente. motor/vale_vista.py L67 aún lo trae |
| Grupo 3 y lo que NO se aprobó (tolerar mayúsculas o palabras cambiadas) | L51 | Vigente |
| Buscador con Todas las ediciones y clic en un día | L54 | Vigente |
| Requisitos, nunca se asumen, y procedimiento del 23° | L57, L59 | Vigente. Umbral sin confirmar |
| Lectura perfecta por diseño, 72 y 24 horas de reloj, lunes a viernes | L63 a L65 | Vigente. El sábado ya está respondido |
| Alertas de errores del aviso con link | L66 | Vigente |
| Gestión de venta. Separada, 500.000 y 1.000.000 por defecto, calcV igual a calcular, Supabase sin borrar, lectura solo de tasaciones.csv | L69 | Vigente |
| Reglas de navegación y modo HD | L93 a L99 | Vigente |
| Permiso de borrar, copia compilada en mutaciones, hora universal | L250, L307, L312, L313 | Vigente |
| E al día antes de un prompt de apertura, prompts en el chat, meses en palabras, verificado y supuesto, lista sin confirmar | L303 a L309, L314 | Vigente |
| La base real solo con aprobación, ninguna prueba llama a Haiku | L244, L251 | Vigente |
| PENDIENTE. Ver actuar el arreglo de diario.yml con una edición a medias | L260 | Bitácora del 22, punto 3 |
| PENDIENTE. Procedimiento de otros tribunales | L262 | Cuando Diego los revise |
| PENDIENTE. Regla del 24° Civil, el vale vista lo toma quien puja. Ofrecida y sin respuesta | L265 b | El ofrecimiento está solo en E |
| PENDIENTE. Umbral del patrón fuerte | L57, L269 b | Sin confirmar desde el 13 de Noviembre |
| PENDIENTE. Volver a medir los requisitos | L265 e | Última vez el 26 de Noviembre |
| PENDIENTE menor. Tribunal sin número en C-2690-2024 | L265 a | Su remate pasó el 10 de Diciembre. Queda el patrón del aviso |
| PENDIENTE menor. Reutilizar la lectura de Haiku con otros espacios | L165 | Diego lo dejó para después |
| PENDIENTE. Node 24 en el Mercurio | L299 | Sin hacer según E |
| PENDIENTE. Mandamiento y Excel del Mercurio | L83, L265 f | En sus propios chats |
| FUTURO. Después de adjudicar por tribunal, Google Calendar | L239, L240, L25 | Sin fecha |
| Descartados por Diego, para no reproponer. Otras direcciones en Ventas, editar causa a mano, campo Mínimo, recargar ediciones viejas, F3-04, F3-05, F1-04 | L263, L220, L218, L257 | Conservar en una línea |
| Tres ideas para bajar más la espera | L264 | Basta la referencia a la bitácora del 11 de Diciembre, punto 9 |
