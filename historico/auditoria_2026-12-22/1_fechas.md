# Informe 1. Fechas y montos que deciden

Auditor independiente. Copia de trabajo aud_1, base copia_real.db (62 ediciones, del 21 de Octubre al 22 de Diciembre de 2026). Fecha de referencia 22 de Diciembre de 2026.

Universo medido. 4.408 avisos visibles, 4.439 remates, 1.114 causas. Con fecha de remate desde el 22 de Diciembre hay 217 remates distintos (la publicación más nueva de cada propiedad). En la agenda de Diego hay 2 causas (C-11543-2023 y C-14721-2023) y sus fechas y montos están bien leídos, salvo 1 peso (H1-09).

Comprobación previa. Volví a pasar el código actual por los 4.408 avisos y en fecha, hora, mínimo y modalidad la base da lo mismo salvo 3 avisos viejos, así que esas fallas de lectura están vivas en el código de hoy. El vale vista solo se pudo rehacer en los 192 avisos que traen la respuesta de Haiku guardada (1 diferencia, vieja). Las 21 pruebas dan TODO OK sin cambios, o sea ninguna atrapa lo que sigue.

Lectura general. Las FECHAS y HORAS de remate se leen bien. En las 4.439 no encontré ninguna fecha equivocada sin alerta por culpa del programa. El riesgo grave está en los MONTOS del vale vista, que salen mal con la ficha en verde y el texto "Sin alertas".

| ID | Severidad | Categoría | Tema | Casos | Futuros |
|---|---|---|---|---|---|
| H1-01 | Crítica | fallo técnico | Mínimo en UF mal leído, vale vista absurdo sin alerta | 17 causas, 59 avisos | 3 |
| H1-02 | Alta | fallo técnico y laguna | Costas no sumadas sin alerta | 18 causas, 71 avisos | 5 |
| H1-03 | Alta | fallo técnico | El mínimo completo mostrado como garantía | 2 causas, 8 avisos | 1 |
| H1-04 | Alta | fallo técnico | "Error del aviso, dos plazos" falso, sin fecha de entrega | 13 causas, 35 avisos | 5 |
| H1-05 | Alta | vacío operativo | Nada avisa que un plazo vence o ya venció | 1 de 2 agendadas | 1 |
| H1-06 | Media | fallo técnico | La fecha del vale vista desaparece al republicarse el mismo texto | 16 de 2.725 pares, 11 con texto idéntico | 2 |
| H1-07 | Media | laguna de info | 24 y 31 de Diciembre tratados como días hábiles completos | 36 remates | 36 |
| H1-08 | Media | fallo técnico | Día de la semana que no calza con la fecha del remate, sin alerta | 3 causas, 12 avisos | 0 |
| H1-09 | Media | incongruencia | La ficha muestra 1 peso menos que el 10% | 45 de 90 remates en pesos | 45 |
| H1-10 | Media | fallo técnico | Una de tres propiedades desaparece y las otras quedan mal nombradas | 1 causa | 1 |
| H1-11 | Media | fallo técnico | Imprimir usa UF provisoria sin decirlo | 58 remates | 58 |
| H1-12 | Media | incongruencia | 3° Civil, "Llega a las 10:30" sin que el aviso dé horario | 10 causas | 6 claros |
| H1-13 | Media | acoplamiento | Una causa futura partida en varios bienes | 2 causas | 2 |
| H1-14 | Baja | fallo técnico | Comisión del 2% leída como garantía | 4 causas | 2 |
| H1-15 | Baja | fallo técnico | Alertas falsas de "no dice el año" | 4 causas | 2 |
| H1-16 | Baja | fallo técnico | Variantes de frases que aún quedan sin leer (con alerta) | 5 causas o más | 2 |
| H1-17 | Baja | incongruencia y poda | Feriados 2027 y ASUMIDO contradictorios en ESTADO_PROYECTO.md | n/a | n/a |

## H1-01. Mínimo en UF mal leído. El vale vista sale absurdo y la ficha dice "Sin alertas"
Severidad CRÍTICA. Fallo técnico. VERIFICADO.
Ubicación. motor\extraccion.py, MONTO y _NUM_UF (líneas 191 a 196) y _a_numero (199 a 205).

Cuatro formas que el patrón no reconoce. En vez de quedar vacío, toma otro número.
1. "unidades fomento" sin "de", o "U.F." con puntos delante. Salta al siguiente monto en pesos, que son las COSTAS, y lo guarda como mínimo. 9 causas.
2. Punto como decimal. "1599.29948 Unidades de Fomento" da 29.948 UF. 3 causas.
3. Espacio después de la coma. "6216, 562763 UF" da 562.763 UF. 4 causas.
4. "$ 140.000 .813" da $140.000. 1 causa.

Remates FUTUROS (salida de interfaz.datos.armar sobre una copia de la base).
| Causa | Remate | El aviso dice | Muestra como vale vista | Correcto (10% más costas, UF del SII o de hoy) |
|---|---|---|---|---|
| C-10254-2022, 7° Civil | 28 de Diciembre, entrega 24 de Diciembre | 1599.29948 UF más $398.890 | 2.994,8 UF más costas, $125.145.427 | $7.060.673 |
| C-8359-2025, 19° Civil | 5 de Enero | 4.458,8163 UF más $649.600 | $64.960 | $19.251.220 |
| C-5969-2025, 22° Civil | 11 de Enero | 1.485 UF más $456.900 | $45.690 | cerca de $6.635.400 |
Las tres con 0 alertas.

Causas ya pasadas con el mismo error. C-8735-2011, C-8479-2025, C-8884-2025, C-5783-2025, C-4080-2021, C-86-2026, C-4510-2025, C-22140-2024, C-9206-2023, C-21355-2023, C-9522-2023, C-7511-2023, C-9691-2022, C-2285-2020.

El mismo patrón deja además 16 causas (55 avisos) sin mínimo, pero con la alerta "No se encontró el mínimo". Futuras. C-4717-2025 (6 de Enero, "1.650. U.F"), C-14497-2024 (18 de Enero), C-14668-2024 (25 de Enero) y C-16190-2024 (28 de Enero).

Reproducir.
    python3 -c "from motor.extraccion import minimo_y_costas as f; print(f('Mínimo subasta 4.458,8163.- unidades fomento equivalente pesos día subasta más \$649.600.- costas')); print(f('El mínimo para la subasta es 1599.29948 Unidades de Fomento'))"
    da 649600.0 CLP y 29948.0 UF, las dos con alertas []

Impacto. Un vale vista de $64.960 deja a Diego fuera del remate. Uno de $125 millones inmoviliza dinero de más. "Imprimir vale vista" y la tabla Ventas usan el mismo dato.

Arreglo mínimo, probado en una copia aparte. Aceptar "unidad(es) (de) fomento", "U.F." y "U. F." a los dos lados, espacio después de la coma, y tratar como decimal un último grupo tras punto que no tenga 3 cifras. Más un límite para no partir un número por la mitad, (?<![\d.,]). Medido sobre los 4.408 avisos, cambian 116 (61 con valor equivocado y 55 vacíos), 0 fechas u horas cambian. Los revisé por causa y son correctos, salvo 3 avisos que traen otro aviso pegado (C-3923-2025 y uno de C-7314-2015) y pasan a mostrar dos mínimos en vez de uno. Pruebas 20 de 21 TODO OK. test_nube falla en "alertas del 18 iguales a la carga con Haiku" porque compara con una foto vieja (interfaz_prueba.db). Hay que mirar esa diferencia y anotarla en la prueba.
Red de seguridad barata. Alerta roja si el mínimo en pesos es menor a $3.000.000, si la UF es mayor a 30.000, o si entre "mínimo" y el monto elegido aparece "fomento" o "UF". Ojo, hay mínimos chicos reales (C-14927-2023, $474.749), por eso alerta y no descarte.
¿Seguro solo? El código sí. Aplicarlo en la base real (db\igualar_a_recarga.py) necesita la aprobación de Diego. Conviene avisarle hoy de las tres causas futuras.

## H1-02. Costas que no se suman al vale vista, sin alerta
Severidad ALTA. Fallo técnico y laguna. VERIFICADO que se omiten. Que ese monto sean costas es SUPUESTO (90%) cuando el aviso no usa la palabra.
Ubicación. motor\extraccion.py, _costas (línea 208). Exige la palabra "costas" DESPUÉS del monto, o la forma "suma de $".

Decisión de Diego del 11 de Noviembre. En UF el vale vista es el 10% más las costas ENTERAS. Pero "Mínimo 1.500 unidades de fomento, más $ 314.900" deja las costas vacías y no avisa.

Futuras, todas sin alerta de esto.
| Causa | Remate | Falta | Peso en el vale vista |
|---|---|---|---|
| C-3029-2025, 22° | 4 de Enero, entrega 31 de Diciembre | $440.150 | 1,7% |
| C-17739-2023, 18° | 14 de Enero | $314.900 | 4,8% |
| C-15942-2025, 28° | 19 de Enero | $1.665.300 | 18,7% |
| C-10624-2025, 1° | 26 de Enero | $760.100, y aquí el aviso SÍ dice "más las costas calculadas en el proceso de $" | 5,4% |
| C-15214-2024, 4° | 24 de Febrero | $256.100 | 1,2% |

No es del todo nuevo. BITACORA_2026-10-15.md, punto 43, letra b, ya vio "más la suma de $2.097.500" sin la palabra costas y se aceptó el margen. En esa fecha las costas no se sumaban a nada. Desde el 11 de Noviembre sí, y nadie volvió a medir. Tampoco se comparan las costas entre publicaciones (motor\republicaciones.py, CAMPOS no las trae).

Impacto. Vale vista bajo lo exigido, sin aviso.
Arreglo mínimo. a) Seguro. Aceptar "más las costas ... de $ X". b) Seguro. Si tras el mínimo en UF viene "más $ X" sin la palabra costas, alerta roja con el monto.
Decisión de Diego. ¿Ese "más $ X" se suma solo o solo se avisa?

## H1-03. El mínimo completo aparece como garantía ("Monto fijo")
Severidad ALTA. Fallo técnico. VERIFICADO.
Ubicación. motor\extraccion.py, _MONTO_FIJO. La segunda mitad, "ascendente a $", no exige que se hable de garantía. interfaz\datos.py, dinero(), da prioridad al monto fijo.
Evidencia. C-14187-2024 del 19° Civil, remate el 27 de Enero de 2027. "Mínimo de las posturas ascendente a $45.531.315" da GARANTÍA Monto fijo y VALE VISTA $45.531.315. Lo correcto es $4.553.132. Sin alertas. También C-8121-2024 (ya pasó). Son 8 avisos y los ÚNICOS 8 visibles con garantia_monto en toda la base, o sea hoy ese campo solo trae errores.
Impacto. Vale vista 10 veces mayor.
Arreglo mínimo, probado. En extraer(), si la garantía en monto es igual al mínimo, se borra el monto y queda el porcentaje. El aviso 58 del banco del 14 de Octubre, que sí trae monto fijo, sigue bien. Excluir por la palabra "mínimo" cercana NO sirve, rompe ese caso. Seguro solo.

## H1-04. "Error del aviso. El aviso da dos plazos" es falso y borra la fecha de entrega
Severidad ALTA. Fallo técnico. VERIFICADO leyendo las frases.
Ubicación. motor\vale_vista.py, verificar(), tratamiento de "contradiccion", y _siguiente_si_trunca.
De 63 causas con ese mensaje (231 avisos), en 13 (35 avisos) no hay dos plazos.
- 29° Civil, 8 causas. El "segundo plazo" es la excepción "y si dicho día fuera sábado, hasta las 12:00 hrs. del viernes", o el del correo.
- 15° Civil, 2 causas. Es hasta cuándo avisar por correo quién va.
- 17° (C-13791-2020) y 18° (C-12208-2024). Es el pago del saldo.
- 22° (C-3923-2025). La misma frase repetida, por otro aviso pegado.
Los casos del 3° y del 13° son dobles de verdad y siguen con la decisión de Diego de solo advertir.

Futuras que quedan "Sin fecha" y la que da calcular() del propio programa.
| Causa | Remate | Entrega real |
|---|---|---|
| C-6131-2025, 29° | 28 de Diciembre | jueves 24 de Diciembre hasta las 12:00 |
| C-3923-2025, 22° | 28 de Diciembre | jueves 24 de Diciembre de 10:00 a 12:30 |
| C-12554-2024, 15° | 29 de Diciembre | jueves 24 de Diciembre de 12:00 a 13:00 (el viernes es Navidad) |
| C-5114-2026, 29° | 4 de Enero | jueves 31 de Diciembre hasta las 12:00 |
| C-811-2024, 29° | 28 de Enero | miércoles 27 de Enero hasta las 12:00 |

Reproducido con el resolver() de hoy, con la frase de la regla y la supuesta contradicción de cada aviso (la respuesta original de Haiku de esos 5 no viene en la copia). Con la contradicción, los 5 dan rojo sin fecha. Sin ella, 4 dan verde con la fecha de la tabla. C-811-2024 sigue en rojo por otro motivo, el aviso imprime "hrs. Del viernes" y el control del día de la semana corta ahí la excepción del sábado, así que necesita un segundo ajuste.

Impacto. Doble. Diego pierde el plazo, y el texto le dice que el error "podría servir para objetar el remate", lo que es falso.
Arreglo mínimo. No contar como contradicción una frase que a) es igual o está dentro de la regla citada, b) empieza con la excepción del sábado, o c) habla de saldo, precio, demanda o correo en su oración. Medir contra las lecturas guardadas. Seguro solo en el código, la base real necesita a Diego.

## H1-05. Nada avisa que la entrega vence hoy, mañana o ya venció
Severidad ALTA. Vacío operativo. VERIFICADO.
Ubicación. interfaz\agenda.html (mes, renderIzq y fichaHTML) e interfaz\datos.py. No existe la palabra "vence" ni ninguna comparación entre vv_hasta y hoy.
Evidencia real. C-11543-2023, agendada, remate mañana 23 de Diciembre a las 12:30. Su entrega venció el lunes 21 a las 11:00 y sigue con vv_entregado en 0. La ficha dice "Calculado" en verde. No sé si Diego entregó y no lo marcó, el programa tampoco y no lo pregunta. La tarjeta de Causas agendadas no muestra la fecha del vale vista (decisión del 5 de Noviembre), y el calendario pinta los días pero no la hora límite.
Choque entre decisiones. ESTADO_PROYECTO.md, "Todo remate agendado sin fecha de vale vista se avisa en el HUD". Una causa sin fecha solo se nota por la alerta en la tarjeta, el calendario no marca nada.
Impacto. Si el plazo pasa, Diego no se entera hasta el tribunal.
Arreglo mínimo. Una franja que compare vv_hasta con hoy para las causas sin entregar, con tres textos (vence hoy a las X, vence mañana, venció el X). Necesita decisión de Diego por ser diseño nuevo.

## H1-06. La fecha del vale vista desaparece cuando el mismo aviso se republica
Severidad MEDIA. Fallo técnico. VERIFICADO.
Ubicación. db\esquema.sql, v_calendario. Solo retrocede a la publicación anterior con la alerta de "todavía no lee", no cuando la lectura nueva quedó en rojo. motor\republicaciones.py no anota de valor a vacío (decisión del 17 de Octubre).
Evidencia. De 2.725 pares de publicaciones seguidas del mismo llamado con fecha, en 16 la fecha se pierde. En 11 el texto es idéntico letra por letra (solo cambian espacios), Haiku respondió distinto. Ejemplos. C-6206-2023, C-3227-2023, C-3510-2023, C-1296-2023. La mayoría es de comienzos de Noviembre. Desde el 14 de Noviembre van 3, uno con texto idéntico. Siguen vigentes C-1962-2026 (remate mañana) y C-3923-2025.
Impacto. Una causa agendada pierde su ventana de un día para otro, sin franja de cambios.
Arreglo mínimo. Si la huella del texto es igual a la de la publicación anterior del mismo llamado, usar su lectura. Está anotado como pendiente menor "por ahorro de 1,5%", pero el motivo de peso son las fechas. Cambia la vista, necesita a Diego.

## H1-07. El 24 y el 31 de Diciembre cuentan como días hábiles completos
Severidad MEDIA. Laguna de información.
VERIFICADO. 29 remates (28 causas) tienen el plazo el jueves 24 de Diciembre y 7 el jueves 31. De los 29, 10 vencen a las 14:00 y 7 no muestran hora. 18 aceptan la entrega SOLO ese día. HORA_CIERRE_SUPUESTA es 14:00 todo el año. Ningún .md menciona horario reducido ni feriado bancario.
SUPUESTO, sin internet para comprobarlo. El 31 de Diciembre los bancos no atienden público (85%), así que el vale vista habría que sacarlo a más tardar el 30. Los tribunales podrían cerrar antes esos dos días (55%).
Arreglo mínimo. Una nota en la ficha cuando el plazo cae 24 o 31 de Diciembre. No mover fechas.
Decisión de Diego. Preguntar en el tribunal el horario del 24 y del 31, y en su banco si el 31 emiten vale vista. Es urgente, el 24 es pasado mañana.

## H1-08. Día de la semana que no calza con la fecha del remate, sin alerta
Severidad MEDIA. Fallo técnico. VERIFICADO.
Ubicación. motor\extraccion.py, fecha_y_hora. El control del día de la semana existe solo para el vale vista.
Evidencia. 3 causas, 12 avisos, ninguna con alerta de esto. C-15089-2012 "jueves 16 de noviembre del año 2026" (es lunes), C-17525-2025 "miércoles 23 de noviembre de 2026" (es lunes), C-3127-2024 "martes 17 de diciembre de 2026" (es jueves). 0 futuras hoy.
Choca con la regla de Diego de avisar SIEMPRE toda contradicción del aviso.
Arreglo mínimo. Si hay un día de la semana pegado a la fecha elegida y no calza, alerta "contradiccion" con las dos versiones. Seguro solo.

## H1-09. La ficha muestra 1 peso menos que el 10%
Severidad MEDIA. Incongruencia. VERIFICADO.
Ubicación. interfaz\datos.py, dinero(). El texto usa plata(), que redondea al más cercano. monto_clp usa ceil.
Evidencia. C-11543-2023, agendada. 10% de $51.301.262 es 5.130.126,2. La ficha dice $5.130.126 y la papeleta $5.130.127. Pasa en 45 de los 90 remates futuros en pesos. BITACORA_2026-11-11.md, punto 29, dice que se redondea hacia arriba "igual en la ficha y en la papeleta".
Impacto. Un vale sacado con el número de la ficha queda bajo el 10%.
Arreglo mínimo. Mostrar monto_clp cuando el mínimo es en pesos. Seguro solo.

## H1-10. Una propiedad desaparece y las otras quedan mal nombradas
Severidad MEDIA. Fallo técnico. VERIFICADO.
Ubicación. motor\extraccion.py, _ETIQUETA. "Departamento N° 1.714" se corta en el punto y da "departamento 1".
Evidencia. C-11859-2025 del 22° Civil, remate el 28 de Diciembre, entrega el 24. El aviso remata tres departamentos (1.714 y 1.914 a $60.356.526, 2.214 a $60.363.505). La base tiene dos, "departamento 1" y "departamento 2". El 1.914 no existe. La única alerta habla de la dirección y culpa a la IA.
Arreglo mínimo. Aceptar punto de miles en _ETIQUETA. Seguro solo en el código. Cambia la clave del bien, así que la base real necesita a Diego.

## H1-11. "Imprimir vale vista" usa la UF de hoy sin decirlo
Severidad MEDIA. Fallo técnico. VERIFICADO corriendo las funciones de la página con node.
Ubicación. interfaz\agenda.html, papHTML, montoMin y pesosHTML.
Evidencia. El SII llega hasta el 9 de Enero. De 102 remates futuros en UF, 58 son posteriores. El panel dice "Mantener el monto mínimo ($X)" y el .docx sale con ese número, sin la marca provisoria que sí tiene la ficha. En 7 de esos 58, sin fecha de vale vista, tampoco la ficha avisa (dice "Con la UF de $41.606,18, del Mar. 22 Dic."), porque la marca depende de vv_hasta y no de la fecha del remate. La UF sube cerca de $8 al día, así que para C-23124-2024 (18 de Enero) faltarían unos $236.000 si sigue ese ritmo (SUPUESTO, 80%).
Arreglo mínimo. Llevar la marca provisoria al panel y calcularla con la fecha del remate. Seguro solo.
Decisión de Diego. Si quiere un margen sugerido.

## H1-12. 3° Civil, "Llega a las 10:30" cuando el aviso no da horario
Severidad MEDIA. Incongruencia. VERIFICADO.
Ubicación. interfaz\datos.py, nota_llegada, con las 11:00 fijas para el 3° Civil.
Evidencia. 10 causas futuras del 3° muestran a la vez "Sin fecha. Dato faltante" y "Llega a las 10:30, media hora antes de que abra la entrega". En 6 de ellas (C-7072-2024, C-1334-2025, C-1493-2023, C-6415-2024, C-7036-2024 y C-17067-2025) el remate es presencial a las 15:00 o después y el aviso no dice nada de la entrega. La respuesta del abogado era para los avisos por Zoom que dicen "de 11 a 14". Choca con "la regla nunca se asume por la costumbre del tribunal".
Arreglo mínimo. Usar las 11:00 solo si el aviso trae ese horario. Seguro solo.
Decisión de Diego. Preguntar en el 3° cómo se entrega en sus remates presenciales.

## H1-13. Una misma causa futura partida en varios bienes
Severidad MEDIA. Acoplamiento frágil. División VERIFICADA, consecuencia SUPUESTA (85%, leída del código).
C-5085-2024 (17°, 3 de Marzo) está en 3 bienes, porque el diario repite el aviso y un día sale una vez y otro dos. C-21126-2024 (23°, 23 de Diciembre) está en 2, porque el 7 y el 8 de Diciembre el aviso quedó como "Juzgado Civil de Santiago" sin número. Lo mismo le pasa a C-12684-2025 y a C-2690-2024 (esta ya anotada como menor).
Impacto. Si Diego agenda un bien y el cambio de fecha llega al otro, la franja FECHAS CAMBIADAS no salta.
Arreglo mínimo. Alerta cuando mismo rol, año y fecha de remate caen en bienes distintos sin inmueble que los separe. Unirlos necesita a Diego.

## H1-14. La comisión del martillero se lee como garantía
Severidad BAJA. VERIFICADO. "garantía 7.600.000.- comisión 2% más IVA" da "Garantía del 2%". 4 causas, 2 futuras (C-2250-2026 y C-12813-2026, 7 de Enero). Sale con alertas y sin monto. Arreglo. Ignorar un porcentaje precedido de "comisión". Seguro solo.

## H1-15. Alertas falsas de "El aviso no dice el año"
Severidad BAJA. VERIFICADO. De 10 causas con la alerta, 1 lo dice ("29 de diciembre del año de 2026", C-583-2025), otra dice "15 de diciembre mes de 2026" (C-552-2023) y 3 dicen "del año en curso" (C-6550-2025, C-1730-2024 y C-3876-2026). La fecha queda bien, pero se acusa un error de escritura inexistente. Arreglo. Aceptar "del año de AAAA" y "del año en curso". Seguro solo.

## H1-16. Frases que siguen sin leerse, con alerta
Severidad BAJA. VERIFICADO.
- "subastará7 diciembre 2026" y "subastar á17 diciembre" (C-3327-2025 y C-16306-2024). El arreglo del día pegado no cubre el verbo pegado y la causa queda sin fecha de remate.
- "a las 14:00hrs." sin espacio (C-17692-2024) queda sin hora.
- "y día viernes, en caso de que..." con coma, 8° Civil (C-3530-2023, futura) queda sin fecha de vale vista.
- "hasta el lunes semana anterior a subasta", 27° Civil (C-9534-2024, futura) queda como regla desconocida.

## H1-17. ESTADO_PROYECTO.md se contradice sobre feriados 2027 y ASUMIDO
Severidad BAJA. Incongruencia y poda. VERIFICADO.
- Líneas 41, 62, 151 y 299 dicen que los feriados 2027 son provisorios y están pendientes. db\feriados_2027.csv, la base y BITACORA_2026-12-21.md, punto 4, dicen que ya está la lista de 17. Un chat nuevo podría reemplazar un archivo bueno. Matiz. La fuente son dos medios de prensa, no la oficial, y el aviso de provisorio ya se apagó. Conviene decirlo así y dejar viva la tarea del 28 de Diciembre como confirmación.
- Línea 20. "el HUD lo muestra destacado como ASUMIDO". La línea 203 y el código dicen que eso se quitó el 4 de Noviembre. También el comentario de garantia() en motor\extraccion.py.
Arreglo. Corregir esas líneas con una nota de corrección. Seguro solo.

## Qué revisé y qué no pude comprobar
Revisado sin hallazgos nuevos. Cálculo de cada regla del vale vista contra la frase del aviso en los 217 futuros, Navidad y Año Nuevo que caen en viernes, plazos vencidos al publicarse (0), desde posterior al hasta (0), 16 nuevos llamados y 2 cambios de fecha u hora, todos registrados en cambios, feriados de 2026 y 2027 iguales en CSV y base, tabla de la UF del SII hasta el 9 de Enero.
No pude comprobar.
- Las páginas impresas. Si el diario imprime un número y la captura trae otro, no lo veo. En especial "1599.29948" y "6216, 562763".
- Horario de tribunales y bancos el 24 y el 31 de Diciembre, sin internet.
- Si Diego entregó el vale vista de C-11543-2023.
- El comportamiento de Haiku. En la copia solo hay respuestas guardadas para 192 avisos.
- La página en un navegador. Leí el código y corrí funciones sueltas con node.
Nota. Al correr las 21 pruebas, el proxy bloqueó 5 intentos de conexión a accounts.google.com. No busqué la causa.
