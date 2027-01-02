# ESTADO DEL PROYECTO AGENDAR_REMATES (documento vivo)

Actualizado el 1 de Enero de 2027 en la noche, con los sets semanales de Ventas y el arreglo de la edición del 1 de Enero (BITACORA_2027-01-01.md). La auditoría integral se cerró el 23 (BITACORA_2026-12-23.md). La agenda está en uso diario desde el 21 de Octubre y la nube lee sola todos los días. Aquí va solo lo vigente y lo pendiente. Lo terminado está en las bitácoras. El registro largo que tenía este archivo hasta el 22 de Diciembre quedó completo y sin cambios en historico\ESTADO_PROYECTO_hasta_2026-12-22.md, y no hace falta leerlo para trabajar.

## Qué es

Programa visual para que Diego agende los remates judiciales de propiedades a los que decide ir. Flujo acordado.
1. Se lee completa la edición del día de El Mercurio (sección 1616 Remates de propiedades).
2. De cada aviso se extrae la fecha del remate, si es por Zoom o presencial, la regla del vale vista tal como la dice ese aviso (fecha exacta o rango), el monto mínimo y la garantía.
3. Todo queda en una base de datos. Diego busca por rol o tribunal en la edición elegida (por defecto todas), elige un remate y recién ahí se marcan en su calendario la fecha del vale vista y la del remate.

## Dónde estamos

✅ Motor de lectura, base de datos, agenda, lector diario en la nube, requisitos para participar, imprimir vale vista, historial y Ventas
✅ Auditoría integral del 22 y 23 de Diciembre, arreglos de código hechos y probados
✅ Arreglos llevados a los avisos ya cargados en la base real el 23 de Diciembre, con la aprobación de Diego
🔄 Edición del viernes 1 de Enero. Una ventana del diario tapó el botón para entrar. Arreglo hecho y subido (77a201b), falta ver la lectura real
✅ Aviso de "posible misma propiedad" en la ficha y todas las decisiones pendientes respondidas (28 de Diciembre)
🔄 Sets semanales de Ventas (AUTOMATIZACION_VENTAS.md). Hechos el menú, el orden, los valores automáticos y las semanas de Diciembre. Faltan los permisos de abajo y las dos tandas del domingo
⬜ Lo de la lista Pendientes, nada urgente

## Al abrir un chat nuevo

1. Si se va a escribir algo, pedir a Diego el permiso para borrar archivos en D:\Agendar_Remates (git y SQLite borran sus archivos de bloqueo, y el permiso vence seguido). Mirar git status y git log.
2. Correr todas las pruebas antes de tocar el código, en una copia fuera de la carpeta (ver Cómo se corre). Deben terminar todas en TODO OK. test_ventana_tapa y test_carga_lenta necesitan playwright con Chromium, que no está en el shell del PC de Claude.
3. Leer la última bitácora y la lista Pendientes.

## Pendientes

Para que los sets de Ventas avancen solos (1 de Enero de 2027). 1) Push de Diego en D:\Agendar_Remates y en D:\Mercurio. 2) Permiso de Diego para que la clave de lectura de la agenda pueda leer estado/principal.csv en el Supabase del Mercurio (hoy solo lee estado/tasaciones.csv). Mientras falte, Ventas muestra "Todavía no se puede leer la tabla filtrada del Mercurio". 3) Secreto MERCURIO_SUPABASE_KEY en GitHub de Agendar_Remates, el mismo valor que está en config.py. Sin él los sets se arman recién al abrir la agenda. Después, probar la tanda 1 con una semana de Diciembre, y luego la 2.

Por comprobar. Que la nube vuelva a leer. Diego ya hizo el push. Está bien si en Supabase la marca del 2 de Enero queda en listo y, después de la corrida de las 8:35 del 2, marcas/2027-01-01.json queda en listo con sin_remates_confirmado (ese día el diario no trajo remates). Si se lee el mismo 1 de Enero, la marca queda en sin_remates y la agenda muestra la franja ámbar hasta la corrida de las 8:35 del 2. Causa y arreglo en la bitácora del 1 de Enero. Cuando esté comprobado, borrar este párrafo y la línea 🔄 de Dónde estamos.

Sugerido a Diego el 23 de Diciembre, opcional y sin respuesta. Renovar la contraseña del Mercurio (va en config.py y en los secretos de GitHub) y borrar la llave remates-push de GitHub si ya no se usa.

Por hacer, sin apuro.
- Ver actuar el arreglo de diario.yml y la alarma nueva con una edición que llegue a medias (bitácoras del 22, punto 3, y del 23).
- Procedimiento de otros tribunales en db\procedimientos_tribunal.json, cuando Diego los revise con Claude con las bases de una causa.
- Volver a medir los requisitos por tribunal (última vez el 26 de Noviembre) con pruebas.medir_requisitos.
- Ahorrar la llamada a Haiku cuando el aviso se republica igual con otros espacios (1,5%, Diego lo dejó para después). Desde el 23 de Diciembre la lectura anterior ya se usa cuando la nueva falla.
- C-14497-2024 sigue pegado a C-3923-2025 en las ediciones del 14 y 15 de Diciembre ya cargadas.
- Node 24 en el Mercurio (BITACORA_TRASPASO_MERCURIO.md). Mandamiento y Excel del Mercurio, en sus propios chats (CORRETAJE_PROPIEDADES.md).
- En Diciembre de 2027, cargar los feriados de 2028.

Sin importancia por ahora (Diego, 23 de Diciembre). El 14° Civil pide el vale vista "a propia orden". La ficha lo muestra a nombre del tribunal con una nota. No hay planes de ir a un remate de ese tribunal.

Futuro sin fecha. Lo de después de adjudicar por tribunal (firma del acta, pago del saldo, devolución, anotado en REQUISITOS_PARTICIPAR.md). Google Calendar o celular. Cómo agrupar varias entregas en una sola visita al tribunal.

Descartado por Diego, no volver a proponer. Revisar el banco de rojos (28 de Diciembre, la carpeta se conserva). Corrida semanal con Claude Code (28 de Diciembre, solo antes de algo delicado). Poner el repositorio de GitHub en privado, los avisos del Mercurio y las causas de remates son públicos (28 de Diciembre, ya lo había dicho antes). Copia de la agenda en OneDrive y regla del 24° Civil (28 de Diciembre). Otras direcciones en Ventas. Editar una causa a mano. Campo Mínimo en las causas a mano. Recargar ediciones viejas con el cortador nuevo. F3-04, F3-05 y F1-04 de la auditoría de Octubre. Arreglar lo detectado en remates a los que no irá. Revisar PORTALES_PAGO.md con alguien que conozca las comunas.

Hallazgos de la auditoría del 30 de Octubre (historico\reportes\REPORTE_AUDITORIA_2026-10-30.md). Todo cerrado, menos los menores que nunca tuvieron una respuesta escrita, F1-05, F1-08, F2-09, F2-10, F2-11, F2-12, F3-02, F3-09, F3-11 y F3-12. F2-07 y F3-10 quedaron cubiertos en parte por los arreglos del 23 de Diciembre.

## Si un día no llega la edición

1. La nube corre entre las 6:25 y las 8:40. La despierta cron-job.org, con la llave "cron-job Agendar" de GitHub que no tiene fecha de vencimiento (visto por Diego el 23 de Diciembre), y de respaldo el horario de GitHub (.github\workflows\diario.yml). Mirar primero Actions en GitHub.
2. Cada edición deja una marca en Supabase, bucket agendar, marcas/AAAA-MM-DD.json. Un día en que el diario no publicó remates queda en "listo" con sin_remates_confirmado, pero solo si se leyó completo en un día posterior. Los estados "fallida" y "sin_remates" se reintentan solos, hasta 7 días atrás y 2 ediciones atrasadas por corrida (servidor\diario.py).
3. El PC baja al abrir la agenda lo que falte de los últimos 30 días (interfaz\nube.py). Con el botón Actualizar ahora se repite.
4. Si falta un día, en GitHub, Actions, Lectura diaria de remates, Run workflow con modo real y la fecha AAAA-MM-DD. Después Actualizar ahora en la agenda. No hay una forma de cargar en la base real una edición leída a mano en el PC, y solo haría falta si fallan GitHub o Supabase.

## Si la base se daña o se pierde

La agenda no crea una base vacía si falta el archivo y hay respaldos. Abre una página con los días disponibles. Para volver a un día, cerrar la agenda, copiar respaldos\agendar_remates_AAAA-MM-DD.db encima de agendar_remates.db y abrir. Las ediciones que falten bajan solas. Lo agendado o marcado después de ese respaldo se pierde. Hay un respaldo por día de uso y se guardan 14. Los montos de Ventas están en respaldos\ventas_AAAA-MM-DD.json, uno por día y se guardan 30.

NO BORRAR de la raíz, aunque parezcan viejos y no estén en git. interfaz_prueba.db, interfaz_prueba_antes_18oct.db, agendar_remates_vacia_antes_carga_21oct.db y la carpeta capturas. Las pruebas los usan y en un clon limpio de GitHub fallan tres.

## Decisiones tomadas por Diego

Sets semanales de Ventas (1 de Enero de 2027).
- Cada semana, de lunes a domingo, es un set con las causas filtradas del Mercurio. Menú del más nuevo al más antiguo, con Mis propiedades primero. Lo que Diego elige va en Mis propiedades, desde el buscador o desde la semana.
- Precio de venta por defecto, promedio de tasaciones menos $15.000.000. Margen por defecto, $20.000.000. Lo que Diego escribe siempre manda.
- El orden es por % de retorno y solo entre las que dan el margen. Las que no lo dan quedan descartadas de golpe, sin %. Las sin tasación, al final. Con una sola tasación se usa esa.
- Un aviso repetido no vuelve a salir. Un nuevo llamado sí, en la semana nueva, con el aviso de cuántas veces se ha intentado rematar.
- El mandamiento se busca solo en las que dan el margen. Si supera la puja se avisa pero no se descarta, porque el banco no siempre puja.
- Propiteq siempre por rol. Sus términos de uso no son tema, es uso personal. Contribuciones, PJUD y deudas se sacan en el Chrome de Diego.

Generales.
- PARA QUÉ ES (Diego, 23 de Diciembre). El programa es una ayuda visual para manejar sus horarios. No vigila si el vale vista se sacó o se entregó. NO poner alertas de plazo vencido o por vencer. Se hizo una franja roja ese día y Diego la mandó a sacar. La ventana de entrega se sigue mostrando y la casilla Vale vista entregado sigue solo para que él la oculte.
- Carpeta madre D:\Agendar_Remates. D:\Mercurio es solo fuente de consulta y no se modifica.
- Corre en el PC de Diego. No se descarta otro PC a futuro, así que rutas relativas y configuración en un solo archivo.
- No filtra (15 de Octubre). Filtrar es la tarea del Mercurio. Este proyecto organiza la entrega del vale vista y la ida al remate. Se descartan del todo, sin pasar por Haiku ni aparecer en la búsqueda, los remates de JUEZ PARTIDOR y de ÁRBITRO, los del tribunal arbitral y los de tribunales que no son civiles. db\carga.py, PARTICION, NO_CIVIL y motivo_descarte.
- Decisión de Diego del 21 de Octubre. SOLO CIVILES. Se descartan del todo, igual que JUEZ PARTIDOR, los avisos de Juzgados de Familia, de Cobranza Laboral y Previsional, de Letras del Trabajo y de Policía Local. Se mantienen los Juzgados Civiles y los Juzgados de Letras (Buin, San Bernardo, Colina y regiones). Motivo guardado "tribunal no civil", no pasan por Haiku. Un aviso sin tribunal leído no se puede clasificar y se sigue mostrando. db\carga.py, NO_CIVIL y motivo_descarte. Bitácora del 21, puntos 5 a 8.
- La lectura debe ser perfecta por diseño. La IA nunca tiene la última palabra. Lo de formato fijo (rol, montos, fechas) lo lee el código. Lo de texto libre lo interpreta la IA citando la frase exacta, y el código verifica que la frase exista. Lo que no se pueda verificar se marca en rojo.
- Cada remate debe mostrar en su ficha las alertas de su aviso (errores de escritura, roles mal impresos, contradicciones, condiciones raras como garantía del 20% o sobre la tasación, caución sin vale vista, aviso previo por correo) y el link directo a su página del Mercurio. Pedido de Diego del 15 de Octubre. Un error del aviso podría usarse para anular el remate.

Lectura del aviso.
- Decisiones de Diego del 17 de Octubre (parte 3.7c). Basta la carátula tal como la imprime el aviso, sin separar demandante y demandado, leída solo por código. Dos carátulas distintas en un aviso son duda de lectura. La misma carátula con diferencias no relevantes (S.A., Ltda) cuenta como una.
- Decisiones de Diego del 17 de Octubre (parte 3.7b). La inscripción en el Conservador (fojas, número y año) se lee por código SOLO para saber qué propiedad es cuál, nunca para filtrar. La dirección la lee Haiku para mostrarla en la ficha, con su comuna, y no entra en la clave del bien. Un terreno sin calle guarda su descripción tal como está en el aviso. Si la dirección queda en rojo, el campo queda vacío y la alerta trae las dos lecturas y la frase del aviso. De un mismo juicio se pueden agendar todas las propiedades que Diego quiera (la agenda va por propiedad).
- Garantía cuyo aviso no dice sobre qué se calcula. Es el 10% del mínimo, confirmado por el abogado el 4 de Noviembre. Se muestra sin etiqueta.
- Decisión de Diego del 10 de Noviembre (tarde). FECHA DEL REMATE CON ERRORES DEL AVISO. El día pegado a la palabra anterior ("rematará19 noviembre 2026") se lee igual y deja una alerta menor. Si el aviso no dice el año o lo imprime mal ("20026"), el año se toma de la primera vez que ese día ocurre desde la edición, así un remate de enero publicado en diciembre queda en enero del año siguiente, y siempre con alerta de error de escritura. Solo se usa si el aviso no trae ninguna fecha completa de remate. motor\extraccion.py, bitácora del 10, puntos 5 y 6.
- Decisión de Diego del 11 de Noviembre. RESGUARDO DE LA FECHA DEL REMATE. Si la fecha elegida es anterior a la edición y el aviso trae otra fecha futura con su hora (que no sea de entrega ni de presentación), se toma la futura y queda una alerta roja que nombra la descartada. Nació de C-17087-2016 del 2° Civil, que tomaba la fecha del informe de tasación porque el verbo "rematar" en infinitivo no estaba en la lista (agregado el mismo día). Medido en 1.471 textos de aviso, con el verbo agregado salta 0 veces. motor\extraccion.py, bitácora del 11, puntos 2 a 6.
- Rol sin guion después de la letra (C 19087-2024, C8834-2022). Se avisa como detalle menor, con tono normal.
- Puesto por Claude en la auditoría del 23 de Diciembre, sin confirmar. El porcentaje de la comisión del martillero no es la garantía. Una garantía en pesos igual al mínimo, con porcentaje escrito, se calcula con el porcentaje.

Vale vista.
- La regla del vale vista se interpreta desde el texto de cada aviso, nunca se asume por la costumbre del tribunal. La historia del tribunal solo sirve como alarma cuando un aviso dice algo distinto. Las únicas excepciones son las reglas por tribunal de más abajo.
- Las 72 horas y las 24 se cuentan en horas de reloj desde la hora del remate. Si el tope cae en fin de semana o feriado, se adelanta al último horario hábil. La hora de cierre de ese día, 14:00, es un supuesto. Los vales vista se entregan de lunes a viernes (abogado, 4 de Noviembre).
- Si el aviso solo dice hasta cuándo se entrega, el desde es el día siguiente a la edición. Diego cree que es el mismo día (pregunta 9), pero no cambia ningún plazo final.
- Decisión de Diego del 18 de Octubre. VALE VISTA EN EL REMATE. "Los vales vista recepcionados serán calificados al momento de hacerse el llamado al remate" SÍ es una regla válida (entrega en el mismo remate). Hay remates donde el vale vista se entrega minutos antes de empezar. La causa lo dice así. Las alertas de falla de lectura ya no culpan a Haiku, dicen que la lectura no pasó las revisiones del programa. Bitácora del 18, puntos 53 a 58.
- Decisión de Diego del 10 de Noviembre (tarde). FRASE DEL LLAMADO LEÍDA POR EL CÓDIGO. Las instrucciones congeladas de Haiku (vv-2, ejemplo 9) contradicen la decisión del 18 de Octubre y dicen que "los vales vista se califican al hacerse el llamado al remate" da sin dato. No se tocan, para no volver a preguntarle a Haiku por todos los avisos. Si Haiku dice sin dato y el aviso trae esa frase exacta, el código la lee como entrega en el remate (motor\vale_vista.py, resolver, bitácora del 10, puntos 3 y 7). Si algún día se cambia la versión de las instrucciones, corregir el ejemplo 9.
- Decisión de Diego del 10 de Noviembre. MENSAJE DE VALE VISTA SIN DATO. Cuando Haiku dice que el aviso no trae la regla y el detector del código no ve ningún plazo, la alerta dice "El aviso no dice cuándo se entrega el vale vista. Pregúntalo en el tribunal." (antes culpaba a la IA y mandaba a releer el aviso). Diego lo usa como señal. Si sale este mensaje y el aviso del diario sí trae la fecha, hay un problema que indagar. Las 105 alertas viejas de la base real se migraron con db\migrar_texto_sin_dato.py (bitácora del 9, puntos 12 a 19).
- Decisión de Diego del 11 de Noviembre. GRUPO 3 DEL VALE VISTA. Se aprueban R1 (día hábil anterior, día anterior y sus variantes del sábado se comparan como una sola regla, porque calculan el mismo día en todo 2026 y 2027), R2 (si las dos lecturas dicen lo mismo y una copió mal la frase, vale la bien citada), R3 (el control del día de la semana ignora "de lunes a viernes" y los días dentro de una excepción), R5 (fecha fija sin año o con guiones), R6 (una entrega por horas fuera de 8.00 a 15.00 no se acepta) y la lectura por código de frases fijas de tribunales, solo cuando Haiku no pasó las revisiones y nunca en avisos que no dicen cuándo o que dan dos plazos. NO se aprueba tolerar en la cita diferencias de mayúsculas ni palabras cambiadas por Haiku (sigue la regla de solo espacios). Supuestos confirmados por Diego. "lunes (o viernes) de la semana anterior" del 27° Civil es ese día de la semana calendario anterior a la del remate. "3 días hábiles de anticipación" del 18° Civil con remate el jueves da el lunes. Jueves (22° Civil), lunes o miércoles (13° Civil) y el lunes de la semana anterior feriados se corren como el viernes del 15° Civil y el martes y jueves del 21°. Al 13° Civil NO se le pone un día recomendado como el martes del 21°. motor\vale_vista.py, bitácora del 11, puntos 8 a 16.
- Puesto por Claude el 23 de Diciembre. Una excepción escrita para el sábado, la misma regla repetida o un plazo de otro trámite ya no cuentan como segundo plazo. Dos horarios distintos para la misma entrega siguen en rojo (3° y 13° Civil). motor\vale_vista.py, bitácora del 23.
- REGLA de Diego del 6 de Noviembre, SOLO para el 24° Juzgado Civil de Santiago, APLICADA el 6 de Noviembre (motor\reglas_tribunal.py, bitácora del 6, puntos 7 a 11). La secretaria le dijo a Diego que en ese tribunal el vale vista se entrega en el mismo momento del remate y que los remates son siempre presenciales. Siempre se contrasta con el aviso. Si el aviso no dice nada, se aplica la regla de la secretaria. Si el aviso dice otra cosa, se alerta. Diego confirmó leyendo el aviso de C-20934-2023 que no dice nada del vale vista. La secretaria es quien redacta los avisos del Mercurio (aclaración de Diego), por eso su palabra pesa y es una excepción a "la regla del vale vista se interpreta desde el texto de cada aviso". Si la lectura del aviso falla, va la fecha del remate en ámbar pidiendo revisar el aviso.
- REGLA de Diego del 6 de Noviembre, SOLO para el 11° Juzgado Civil de Santiago, confirmada por su secretario. Vale vista nominativo a la orden del tribunal, se entrega el mismo día del remate, fotocopia de la cédula por ambos lados. Si el aviso no dice cuándo, va en el mismo remate como en el 24°. Sus avisos ya dicen "al momento de efectuarse el llamado a remate" (bitácora del 6, punto 12).
- REGLA de Diego del 11 de Noviembre, SOLO para el 14° Juzgado Civil de Santiago, APLICADA. El encargado del mesón de atención de público le dijo a Diego que los remates "son a la antigua", siempre presenciales, y que el vale vista se entrega el mismo día antes de que empiece el remate. Se aplica igual que la del 24° (vale vista en el remate y modalidad presencial), siempre contrastada con el aviso (motor\reglas_tribunal.py, bitácora del 11, puntos 19 y 22). Falta saber qué pasa si el 14° hace un remate por videoconferencia (bitácora del 9, puntos 21 y 23).
- REGLA de Diego del 12 de Noviembre, SOLO para el 2° Juzgado Civil de Santiago, APLICADA. El vale vista es siempre endosable y se devuelve desde el día posterior al remate en adelante, de 12:00 a 14:00 (en videoconferencia no se devuelve al terminar el remate). No suele venir en el aviso (ninguno de los 49 avisos del 2° lo dice), se sabe preguntando en el tribunal o leyendo las bases. Si un aviso dijera nominativo, vale el aviso con alerta. La ficha muestra la fila DEVOLUCIÓN con el día hábil siguiente al remate. motor\forma_vale_vista.py (TRIB_2 y DEVOLUCION) e interfaz\datos.py (devolucion_txt), bitácora del 12. Para sumar la devolución de otro tribunal basta agregarlo a DEVOLUCION.
- Decisión de Diego del 6 de Noviembre. CÓMO LLENAR EL VALE VISTA. La ficha muestra el tribunal en palabras ("Décimo Primer Juzgado Civil de Santiago"), su RUT (db\tribunales_santiago.csv, del PDF de Datos tribunales, con el 5° como 60.306.005-9 confirmado por Diego), el monto, si es nominativo o endosable y a la orden de quién, con la frase del aviso. Formas según Diego, a) nominativo a la orden del tribunal, b) endosable a la orden del tribunal, c) endosable a la orden del postor (el 14° Civil escribe "a propia orden, susceptible de ser endosado"). El 30° Civil escribe "nominativo o endosable" y se muestra así. Se lee solo con código desde el texto del aviso, sin cambiar la base (motor\forma_vale_vista.py, bitácora del 6, puntos 13 a 17).
- Decisión de Diego del 11 de Noviembre. IMPRIMIR VALE VISTA. Botón en "Cómo llenar el vale vista" de las causas agendadas. Pregunta si mantener el monto mínimo o escribir otro, permite sumar otras causas agendadas con el "+" y genera un solo .docx igual a la plantilla del banco (Escritos_PJUD\Ejemplo vv banco), cada vale con el título "Vale Vista a nombre de tercero N°1" y así, separados por dos líneas en blanco. Si el aviso no dice el tipo, va en blanco. interfaz\papeleta.py, bitácora del 11, punto 28. Se quitó "Filtrar por tribunal" de Causas agendadas.

Montos y UF.
- "Mínimo X UF más $ Y" sin la palabra costas (Diego, 23 de Diciembre). SON costas aunque el aviso no lo diga, y van enteras en el vale vista. La ficha deja una nota. 17 causas de 300.
- Decisión de Diego del 11 de Noviembre. COSTAS. En los remates en UF (ley de bancos) el vale vista es el 10% de las UF más las costas ENTERAS (ejemplo, 344,0359 UF más $328.400 de costas da $1.420.949 más $328.400, $1.749.349). En pesos no se suman. La garantía es un MÍNIMO, siempre se puede llevar más. interfaz\datos.py y la ficha, bitácora del 11, punto 29.
- Vale vista en UF. Se muestra también en pesos, redondeado hacia arriba al peso. El SII publica por adelantado la UF de cada día hasta el 9 del mes siguiente. La agenda lee esa tabla una vez al día y usa la UF del día del remate cuando ya está publicada. Mientras no lo está, usa la de hoy marcada provisoria. De respaldo, mindicador.cl y findic.cl. Diego puede escribirla a mano y manda la suya. Se guarda en uf_guardada.json, fuera de la base y de git. interfaz\uf.py.

Republicaciones y agenda.
- Republicaciones. Se guarda cada publicación y se avisa si cambian las bases entre una y otra.
- Decisión de Diego del 17 de Octubre (noche), para la interfaz. Vale la versión más nueva del aviso. Si un remate que está en el calendario cambia de fecha entre publicaciones, la interfaz lo debe avisar en grande, con un aviso del tipo "FECHAS DE REMATES HAN SIDO CAMBIADAS EN DIFERENTES AVISOS", hasta que Diego lo marque como visto. Un error del secretario al fijar la fecha es grave. La base ya sigue la publicación más nueva (v_calendario) y cuenta los cambios sin ver (cambios_sin_ver).
- Decisión de Diego del 18 de Octubre. NUEVO LLAMADO. Si un remate no se hizo y la propiedad vuelve a publicarse, es un remate nuevo con sus propias bases. No se compara dato por dato con el llamado anterior, se anota una vez como nuevo_llamado en cambios, la interfaz lo muestra aparte de "FECHAS CAMBIADAS" (no es un error del secretario), vale vista entregado y remate asistido vuelven a cero, y el calendario nunca toma datos del llamado anterior. Si Diego quitó la causa con la X y vuelve a publicarse, la interfaz lo avisa (va con el código de la interfaz). Bitácora del 18, puntos 30 a 33.
- Diego elige el día. El calendario muestra la fecha del remate y la ventana completa del vale vista (desde y hasta), y el programa nunca elige por él. Al marcar el vale vista como entregado la ventana deja de mostrarse.
- Todo remate agendado sin fecha de vale vista se avisa en el HUD como dato faltante que Diego debe resolver.
- Si el último día de entrega es el 24 o el 31 de Diciembre, la ficha da el dato del horario (bancos cerrados el 31, tribunal sin confirmar). No mueve fechas ni dice qué hacer.
- Agenda sin estado "descartado". Si Diego no irá a un remate, lo quita con la X. Las causas que se agregan a mano tienen campo Dirección.
- Decisión de Diego del 11 de Noviembre. HISTORIAL DE CAUSAS AGENDADAS. Botón Historial junto a Causas agendadas, con cada causa agendada y quitada, la fecha y hora exacta y Volver a agendar. Tabla agenda_historial. Parte vacía desde el 11 de Noviembre en la noche, nada de lo anterior cuenta (decisión de Diego). Bitácora del 11, puntos 36 a 38.

Pantalla.
- Decisión de Diego del 22 de Octubre. El oscuro pasa a ser GRAFITO Y CIAN (letra IBM Plex, esquinas más rectas, alertas con el color en el borde y la letra, no de relleno). "Ver ficha" ya no abre el panel derecho. La ficha aparece a lo ancho bajo el segundo mes, con la caja Dinero centrada, los tres tipos de entrega del vale vista (rango de días, un día fijo, en el remate) y las alertas en un recuadro destacado. El claro conserva sus colores, letra y esquinas.
- El claro original sigue disponible con Modo claro, en el engranaje. La elección queda guardada en el navegador.
- Una sola página. A la izquierda Causas agendadas, al centro el mes actual y el siguiente con un carril por causa, y a la derecha la lupa que abre Buscar remates. Ícono del día según la modalidad (martillo presencial, computador virtual, signo de interrogación sin dato).
- La tarjeta lleva TRIBUNAL, DIRECCIÓN y REMATE. El vale vista y el monto van en la ficha. Las alertas del aviso salen hoy en las dos. Todo en planilla de dos columnas.
- Decisión de Diego del 18 de Octubre. Cada causa agendada y su ficha muestran un link por cada aviso publicado de esa propiedad (el del llamado anterior aparte). Si el aviso va partido en dos páginas, los dos links. Diseño de la variante B dado por listo el 18 de Octubre.
- SINCRONIZACIÓN. Si falta la edición de hoy o un día de los últimos 7, sale arriba la franja negra SIN SINCRONIZAR, que no se puede cerrar. Si una edición quedó incompleta (IA sin leer, sin sección de remates o publicada a medias) sale una franja ámbar. motor\sincronizacion.py.
- Decisión de Diego del 11 de Noviembre. BUSCADOR Y CALENDARIO. Tribunal en lista fija (sin escribir, se compara entero). Filtro Día del remate y subfiltro de modalidad Ambas, Presencial, Videoconferencia y Mixto, con los sin modalidad siempre al fondo y con borde amarillo. El buscador abre con Todas las ediciones (14 de Diciembre). Un clic en un día del calendario muestra sus remates en la zona de la ficha, con el mismo subfiltro. RUT de los 30 civiles de Santiago revisados en pjud.cl el 11 de Noviembre, todos iguales. Bitácora del 11, puntos 32 a 35.
- Decisión de Diego del 10 de Noviembre (noche). BOTÓN REVISAR FICHA. En Buscar remates, al lado de Agregar al calendario, abre la ficha de siempre sin agendar. No lleva botón de agregar adentro porque el buscador sigue abierto. Editar una causa a mano se omite, fue un caso puntual.
- El aviso de feriados provisorios sale desde el 20 de Diciembre del año anterior hasta que se cargue la lista. Los 17 feriados de 2027 se cargaron el 21 de Diciembre desde la prensa (El Desconcierto y Meganoticias), porque feriados.cl no respondió.

Requisitos para participar.
- Decisión de Diego del 13 de Noviembre. REQUISITOS PARA PARTICIPAR. Algunos tribunales piden más que el vale vista (correo previo, trámite por la Oficina Judicial Virtual, Clave Única, copia de la cédula, datos de contacto, formulario). El programa los lee con patrones fijos, sin IA (motor\requisitos.py), del aviso de cada causa, y los muestra SOLO en la ficha, en la caja "Requisitos para participar", con el plazo en palabras del aviso, a quién escribir y la frase. Cada causa muestra lo que dice su propio aviso. Si el tribunal tiene un patrón fuerte y el aviso no lo trae, la caja advierte que se rompió el patrón, y el paso siguiente es buscar en las bases aprobadas o propuestas y, si no está, preguntar al tribunal. Nunca se asume el requisito. El equipo y el link de Zoom SÍ se muestran. El Registro de Deudores de Alimentos es irrelevante y no se lee. EXCEPCIÓN puesta por Claude el 23 de Diciembre, dentro de los pendientes que Diego aprobó. Si el aviso obliga al postor a llevar el certificado de ese registro para ser admitido (17° Civil, 8 causas), sí se muestra. Lo de después de adjudicar (firma del acta, pago del saldo, devolución) queda para el futuro, anotado en REQUISITOS_PARTICIPAR.md. Los n se cuentan por causa. El correo que se muestra es el del aviso de esa causa. La palabra correo sola no es un requisito (en el 2° y el 26° es para el pago del saldo y en el 8° para consultas). Patrón fuerte es 80% de las causas y al menos 10 causas, propuesto por Claude y confirmado por Diego el 28 de Diciembre. La tabla medida está en db\requisitos_patron.json y no se actualiza sola (pruebas\medir_requisitos.py sobre una copia). Bitácora del 13.
- Decisión de Diego del 18 de Diciembre. PROCEDIMIENTO DEL TRIBUNAL revisado a mano. El 23° Civil tiene su procedimiento (protocolo de remate telemático más lo visto en C-11543-2023) en db\procedimientos_tribunal.json, y sale arriba de la caja Requisitos para participar de cada causa de ese tribunal, con la fecha de revisión y una alerta roja que pide conversarlo con Claude adjuntando las bases de esa causa para corroborar que nada cambió. Se agregan otros tribunales igual, cuando Diego los revise con Claude. Bitácora del 18.

Ventas (11 de Diciembre).
- Gestión de las propiedades compradas o por comprar en remate. Va TOTALMENTE separada del calendario, en la misma pestaña. Una sola tabla sin meses, con el resumen arriba (propiedades, costos máximos y delta sumados), que cabe entera sin desplazamiento horizontal.
- Columnas. Dirección con tribunal y rol, mínimo, deudas de agua, gas, luz, contribuciones y derechos de aseo, puja máxima, tramitaciones y abogados (500.000 por defecto), remodelación (1.000.000 por defecto), costos máximos, Tasación Inciti, Tasación Propiteq, promedio (con una sola usa esa), precio de venta, delta, % de retorno sobre costos máximos y margen objetivo con la puja sugerida. Sin puja máxima los cálculos usan la sugerida.
- Las filas las agrega Diego con el buscador propio de Ventas, que busca remates pasados y futuros. Todas van iguales, sin estado. Se quitan con clic derecho en la dirección y quedan en el Historial con sus montos (nada se borra).
- Los montos se guardan en Supabase, proyecto Agendar_Calendario, tabla public.venta_propiedades. La clave del PC lee, agrega y edita, no borra. La agenda de prueba deja Ventas en solo lectura (23 de Diciembre).
- La Tasación Inciti se lee del proyecto mercurio-robot, bucket mercurio, estado/tasaciones.csv. La regla agenda_lee_solo_tasaciones deja leer SOLO ese archivo. El tribunal de esa llave se normaliza antes de cruzar.
- La página recalcula con calcV(), que debe dar lo mismo que calcular() de interfaz\venta.py. Si se cambia una, se cambia la otra (pruebas\test_venta.py las compara).
- Los portales de pago por comuna salen de db\portales_pago.json. Ese archivo y PORTALES_PAGO.md los escribe db\generar_portales.py y no se corrigen a mano.

Decisiones del 28 de Diciembre.
- Aviso "posible misma propiedad" en la ficha (interfaz\misma_propiedad.py). Se calcula al mostrarla y no une ni separa nada en la base. También avisa cuando una ficha junta dos inscripciones distintas. Va en ámbar y sale en las dos fichas (eso lo puso Claude y Diego no lo objetó).
- Se quedan como están el umbral de los requisitos (80% de las causas y 10 causas al menos) y la regla de no reemplazar una edición ya cargada con avisos aunque la nube la lea mejor después (H2-02).

## Documentos y dónde está cada cosa

- AUTOMATIZACION_VENTAS.md. Cómo se arman los sets semanales y las instrucciones de las dos tandas del domingo.
- db\LEEME_BASE_DATOS.md. Tablas, vistas y herramientas de mantención.
- REQUISITOS_PARTICIPAR.md. De dónde salió cada patrón y lo de después de adjudicar.
- PREGUNTAS_ABOGADO.md. Doce preguntas, con la regla que usa hoy el programa en cada una.
- CORRETAJE_PROPIEDADES.md. Lo que enseñó Diego sobre comprar en remate y la columna de mandamiento, pendiente para el Mercurio.
- BITACORA_TRASPASO_MERCURIO.md. Lecciones que sirven para D:\Mercurio. El traspaso del motor se hizo el 17 de Octubre. Toda lección nueva se anota ahí.
- banco_pruebas\LEEME_BANCO_PRUEBAS.md. Ediciones con su respuesta correcta y las trampas del diario.
- AUDITORIA_LECTURA_MERCURIO_2026-10-14.md y RECONOCIMIENTO_EDICIONES_2026-10-14.md. La evidencia con que se diseñó la lectura. Leer antes de cambiarla.
- historico\reportes. Los REPORTE_* de Claude Code y de auditorías anteriores, movidos desde la raíz el 23 de Diciembre. Las bitácoras los nombran sin la carpeta.
- historico\auditoria_2026-12-22. Los cinco informes completos de la auditoría integral, con la evidencia de cada hallazgo.
- Escritos_PJUD\LEEME_ESCRITOS.md. Modelos de escritos.

## Reglas de lectura del diario (n = 36 ediciones)

- Revisar todos los cuerpos del día y tomar toda página con la cornisa "1616 Remates de propiedades". Lunes a viernes suele ser B, sábado D, domingo F, pero no se asume.
- Las flechas "MÁS AVISOS ECONÓMICOS CLASIFICADOS EN PÁG./PÁGINA X N" y "VIENEN DE PÁGINA X N" sirven para ordenar y confirmar costuras. Hay flechas de otras secciones (defunciones) que se ignoran.
- Si dos cuerpos repiten avisos (B y G los viernes), se unen sin duplicar.
- Alarma si una flecha apunta a una página que no existe o sin cornisa. Una página con cornisa que no se conecta con nada deja una nota.
- Lectura de cada página con el visor del propio diario (PDFViewerApplication del visor, texto de la página), unos 2 segundos por página. OBLIGATORIO activar el modo HD del visor al inicio de cada sesión. Sin HD el visor muestra imágenes y no hay texto. El texto se arma uniendo los renglones con salto de línea (forma "salto"), única forma que reproduce exacto el texto del banco.
- Todas las páginas de remates se unen en un solo rollo en orden de lectura, sin las cornisas, y se cortan por inicio de aviso con reglas de código (motor\cortador.py). Los trozos con dos roles se separan. El rol lo saca el código.
- La respuesta de Haiku se guarda por la huella del texto ya cortado. Si se cambia motor\cortador.py, el push va el mismo día y antes de las 6:30 del siguiente. Mientras el PC y la nube tengan cortadores distintos, los avisos cuyo corte cambió quedan como no leídos.

## Cómo se corre

En el PC, desde D:\Agendar_Remates, con .venv\Scripts\python (Python 3.14, playwright 1.60). La nube usa Python 3.13 y el shell de Claude 3.10, así que el código debe servir en los tres. Las claves están en config.py, fuera de git.

| Tarea | Comando o archivo |
|---|---|
| Abrir la agenda | "Abrir Agenda.bat" o el ícono Agenda de Remates. Base agendar_remates.db, puerto 8765, sin ventana. Se apaga sola unos 3 minutos después de cerrar el navegador |
| Abrirla al encender el PC | "Abrir con Windows.bat", una sola vez |
| Probar la pantalla | "Abrir Agenda (prueba).bat". Base interfaz_prueba.db, puerto 8766 |
| Una prueba | python -m pruebas.test_extraccion. Se corren todas las pruebas\test_*.py |
| Leer una edición | python -m motor.lector_mercurio --fecha AAAA-MM-DD |
| Cargarla en una base de prueba | python -m motor.procesar_edicion AAAA-MM-DD RUTA_BASE. Con --sin-ia no llama a Haiku, con --solo-guardadas usa solo lo guardado y con --retomar termina una que quedó a medias |
| Base real | Nunca con el comando anterior, que la rechaza. La carga la agenda (interfaz\nube.py) |
| Llevar un arreglo de lectura a la base real | python -m db.igualar_a_recarga RUTA_BASE, y con --aplicar después de la aprobación de Diego. Exige respaldo del día |
| Recargar una edición sin nada agendado | python -m db.recargar_ediciones RUTA_BASE AAAA-MM-DD, y con --aplicar |
| Medir los requisitos | python -m pruebas.medir_requisitos RUTA_COPIA. Con --guardar reescribe db\requisitos_patron.json |
| Medir el cortador | python -m pruebas.foto_cortador sacar NOMBRE, y después comparar ANTES DESPUES |
| Medir la extracción, la dirección o la carátula | python -m pruebas.medir_extraccion 14, medir_direccion 14 o medir_caratula 14 (o 06) |
| Banco de rojos | python -m motor.banco_rojos AAAA-MM-DD --desde-captura. Sin uso desde el 17 de Octubre |

Registros en la carpeta logs. servidor.log los errores, arranque.txt cada apertura, tiempos_actualizar.txt lo que demora la actualización.
La base real no se carga ni se cambia sin la aprobación de Diego. Ninguna prueba llama a Haiku ni a Supabase.

## Forma de trabajo con Diego

- Español latinoamericano neutro, sin voseo. Sin dos puntos ni punto y coma al redactar.
- Los meses JAMÁS se escriben en número (Noviembre o Nov.). Vale para el chat, las planillas, los informes y la interfaz del programa. Los nombres de archivo y los comandos sí llevan la fecha AAAA-MM-DD.
- Paso a paso, con el mapa "Dónde estamos" al cerrar hitos. Al cerrar un trabajo, lista de lo que se puso sin que Diego lo confirmara.
- Separar lo verificado de lo supuesto y dar un porcentaje de confianza cuando sea menor a 90%. Ningún arreglo sin causa raíz con evidencia.
- Una variable por prueba, con su medición antes y después. Para medir un cambio de lectura se saca una foto de todos los avisos de una copia de la base y de todas las capturas, antes y después, y se comparan.
- El repositorio de GitHub es PÚBLICO por decisión de Diego. No es un hallazgo ni se le vuelve a preguntar. Las claves y config.py siguen fuera de git.
- El código lo escribe Claude en el PC de Diego y también hace los commits, firmados DFNR2026 con git -c user.name y user.email. El push lo hace Diego en PowerShell. Claude Code solo cuando haga falta (pruebas con el .venv de Windows o antes de algo importante), con el texto en un solo bloque y un reporte .md al final. El shell de Claude no llega a GitHub, a Supabase ni a la API de Anthropic. Las marcas de Supabase se miran con el conector de Supabase (proyecto Agendar_Calendario) y las corridas de GitHub con el Chrome de Diego.
- Los prompts de apertura de un chat nuevo se entregan en el chat, en un recuadro para copiar y pegar. Nunca en archivos .md. Pedido de Diego del 15 de Octubre.
- REGLA de Diego del 10 de Noviembre. Cada vez que Diego pida un prompt de apertura, el chat que lo genera deja ESTE ARCHIVO completamente actualizado ANTES de entregar el prompt (cabecera, decisiones nuevas, Dónde estamos, Próximo paso y Forma de trabajo), y lo verifica en la carpeta de Diego. Nunca se deja esa tarea al chat nuevo, porque no tiene el contexto de lo trabajado y este archivo es lo primero que lee. Lo que se haya hecho y no esté aquí, para el chat nuevo no existe.
- Este archivo no guarda registro. Lo hecho va a la bitácora del día, y aquí se cambia la regla o se borra el pendiente.
- Permiso de borrar. Toda escritura en la base real desde el shell de Claude lo necesita antes. Sin él SQLite deja un diario colgado o da disk I/O error, y git deja archivos .lock. Si la agenda está abierta, se escribe con SQLite (respeta sus bloqueos) y no copiando un archivo encima.
- Lección del 11 de Noviembre. En las pruebas con mutación, borrar la copia compilada de motor\__pycache__ después de mutar y después de restaurar. Si la mutación tiene el mismo largo, Python sigue usando la versión mutada aunque el archivo ya esté restaurado.
- El reloj del shell de Claude va en hora universal. Después de las 21 horas de Chile ya es el día siguiente para los programas que exigen un respaldo del día.
