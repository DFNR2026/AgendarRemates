# Auditoría 3. Lo que Diego ve y toca (22 de Diciembre de 2026)

Copia de trabajo /home/claude/aud_3, sobre copia_real.db (63 ediciones, 1.180 propiedades visibles, 246 vigentes al 22 de Diciembre, 2 agendadas). La página se probó en un Chrome real sin ventana, con la UF verdadera de uf_guardada.json. Los guiones y las capturas quedaron en /home/claude/aud_3/_w3. "Vigente" es lo que el buscador muestra por defecto. Las pruebas interfaz, venta, vistas, servidor, nube y requisitos salen TODO OK antes de tocar nada, o sea ninguna detecta lo que sigue. No se cambió código del proyecto.

## Severidad alta

### H3-01. Mínimo y vale vista falsos, sin ninguna alerta
Categoría fallo técnico. VERIFICADO.
Ubicación. motor/extraccion.py líneas 192 a 197 (_NUM_UF y MONTO). Se ve en Dinero, Cómo llenar el vale vista, la papeleta (interfaz/agenda.html 259 y 275) y el mínimo de Ventas (537).
Evidencia. n = 16 causas de 1.112 propiedades con mínimo leído, 3 vigentes. Dos orígenes.
a) "4.458,8163.- unidades fomento ... más $649.600.- costas". El patrón exige "unidades DE fomento", no la reconoce y toma las COSTAS como mínimo. Lo mismo con "U.F. 784,4309". 9 causas, C-5969-2025, C-8359-2025, C-8884-2025, C-8479-2025, C-8735-2011, C-4080-2021, C-86-2026, C-4510-2025 y C-5783-2025.
b) Decimales mal cortados. "1.701, 851272" (espacio tras la coma) se lee 851.272 UF, y "1599.29948" (punto decimal) se lee 29.948 UF. 7 causas, C-22140-2024, C-21355-2023, C-9522-2023, C-9691-2022, C-10254-2022, C-9206-2023 y C-7511-2023.
Escenario, las 3 vigentes, todas con vale vista en verde "Calculado" y cero alertas.
| Causa | Remate | Muestra | Lo que corresponde según el aviso |
|---|---|---|---|
| C-5969-2025, 22° Civil | 11 de Enero de 2027 | $45.690 | 10% de 1.485 UF más $456.900, cerca de $6.660.000 (UF del 9 de Enero) |
| C-8359-2025, 19° Civil | 5 de Enero de 2027 | $64.960 | $19.251.220 |
| C-10254-2022, 7° Civil | 28 de Diciembre | $125.145.427 | $7.060.673 |
Con un vale vista de $45.690 Diego queda fuera del remate. C-9691-2022 mostraba 278 UF en vez de 119, un error que no salta a la vista.
Arreglo mínimo, medido sobre los 4.408 avisos visibles (_w3/med.py). "de" opcional y "U.F." con puntos cambia 80 avisos de 24 causas, corrige las 9 del grupo a) y además recupera el mínimo de unas 13 que hoy dicen "Sin dato". Aceptar un espacio después de la coma cambia 14 avisos de 4 causas, las 4 bien. El punto decimal (3 causas) es ambiguo y pide una alerta roja. Conviene además una alerta de cordura si el mínimo en pesos es muy chico o las UF son más de 30.000.
¿Seguro solo? El código sí, con prueba y mutación. Dos casos (C-7314-2015 y C-3923-2025) pasan a varios remates y hay que mirarlos. Aplicarlo en la base real necesita el visto bueno de Diego.

### H3-02. Garantía falsa. El mínimo completo o la comisión del martillero como garantía
Categoría fallo técnico. VERIFICADO.
Ubicación. motor/extraccion.py, _MONTO_FIJO y garantia() (el control de "mínimo" solo mira dentro de la frase calzada, no antes). interfaz/datos.py 177, dinero(), da prioridad al monto fijo.
Evidencia. C-14187-2024 (19° Civil, 27 de Enero de 2027, vigente). Aviso "Mínimo de las posturas ascendente a $45.531.315 ... vale vista ... por el 10% del mínimo". La ficha muestra GARANTÍA Monto fijo y VALE VISTA $45.531.315, sin alertas. Lo correcto es $4.553.132. Igual C-8121-2024. n = 2.
Además, 4 causas del martillero Zárate (C-12813-2026 y C-2250-2026 vigentes, C-118-2026 y C-1826-2026 pasadas) dicen "garantía 7.800.000.- comisión 2%". La ficha muestra "Garantía del 2%, no del 10%", que es falso, y monto Sin dato, aunque el aviso da el monto.
Impacto. En C-14187 Diego inmovilizaría diez veces lo necesario.
Arreglo mínimo. No tomar "ascendente a" si la frase anterior habla del mínimo (medido, cambia 8 avisos y solo esas 2 causas). No tomar como garantía un porcentaje precedido de "comisión". Seguro en el código, base real con permiso.

### H3-03. Tribunal y RUT equivocados, o propiedad partida en dos
Categoría fallo técnico. VERIFICADO.
Ubicación. motor/extraccion.py 450 (_TRIBUNAL). Se ve en la ficha, el buscador (datos.py, buscar, compara el tribunal entero) y la papeleta.
Evidencia.
a) Algunas páginas entregan el signo ° como un 3 suelto. "REMATE 22 3 JUZGADO CIVIL DE Santiago" se lee 3° Civil. n = 5 causas y 10 avisos. C-15569-2025 salió las 4 veces como 3° siendo del 22°, sin alerta. C-11769-2025 (16°), C-14301-2024 (7°), C-1753-2025 (21°) y C-21355-2023 (2°) quedaron duplicadas, una propiedad en cada tribunal. Hoy ninguna es vigente, las cinco fueron en Noviembre y Diciembre.
b) Tribunal sin su número. Tres causas, no una. El documento maestro solo anota C-2690-2024. C-21126-2024 (remate el 23 de Diciembre) y C-12684-2025 (28 de Diciembre) son vigentes. C-21126 está dos veces en el buscador, como 23° Civil (avisos del 5 y 6) y como "Juzgado Civil de Santiago" (avisos del 7 y 8). Filtrando por 23° Civil se ve solo la publicación vieja, y la nueva no tiene RUT ni el procedimiento del 23° con su alerta roja. Ninguna alerta avisa que falta el número.
c) "28° Juzgado Civil de Santiag" (C-12813-2026, vigente) queda como tribunal aparte y sin RUT.
Escenario. Vale vista a nombre y RUT de otro juzgado. Y si Diego agenda una de las dos copias, los cambios publicados en la otra no le llegan.
Arreglo mínimo. Leer "N 3 JUZGADO" como N° cuando hay otro número antes. Alerta roja si es "Juzgado Civil de Santiago" sin número o si el tribunal de Santiago no está en db/tribunales_santiago.csv, y si el mismo rol con igual fecha y dirección aparece en otro tribunal. La alerta es segura. Unir propiedades en la base real necesita a Diego.

### H3-04. La caja Requisitos afirma que el aviso no trae algo que sí trae, y omite correos con plazo
Categoría fallo técnico. VERIFICADO.
Ubicación. motor/requisitos.py 55 (_MAIL), 67 (_ENVIAR), 93 (_FORM), 98 y 99 (Zoom).
Evidencia. De 65 causas vigentes con advertencia "y el aviso de esta causa no lo trae", 7 son falsas.
- Correo. C-6757-2025 (4° Civil) y C-811-2024 (29° Civil). El aviso dice "deberán enviar al correo electrónico jcsantiago4_remates-@pjud.cl ... hasta las 14:00 horas del día hábil anterior". El guion antes de la arroba rompe el patrón.
- Link o ID. C-11613-2024 ("zoom.us/j / 95423161850"), C-5440-2022 ("El ID de la reunión es 965 7958 4828") y C-14497-2024 ("audien cia" partida).
- Formulario. C-21941-2024 ("documentos anexo"). Contacto. C-6342-2025.
Sin advertencia y con el correo omitido, C-652-2026 (Viña del Mar, comprobante por correo 48 horas antes), C-716-2023 (Pucón) y C-3923-2025 (pedir el código de acceso, aviso con dos remates pegados).
Impacto. La regla de Diego dice "nunca se asume el requisito", pero aquí el programa niega uno que está impreso. Quien le crea no manda el correo y no lo consideran postor.
Arreglo mínimo. Aceptar guion y espacios antes de la arroba, "j /", "ID de la reunión es", "documentos? anexos?" y "acompañado ... mediante correo". Y cambiar la frase a "el programa no lo encontró en el aviso, léelo". Ambos seguros, los patrones con pruebas/medir_requisitos.py antes y después.

## Severidad media

### H3-05. El MONTO de "Cómo llenar el vale vista" sale $1 bajo el 10% y contradice a la papeleta
Categoría incongruencia. VERIFICADO.
Ubicación. interfaz/datos.py 89 (plata redondea al más cercano) contra 201 (monto_clp redondea hacia arriba).
Evidencia. C-11543-2023, agendada. Mínimo $51.301.262. La ficha dice $5.130.126 dos veces, el panel y el .docx $5.130.127, y la bitácora del 18 de Diciembre anota 5.130.127. Pasa en 51 de 99 vigentes con monto en pesos, 329 de 758 en toda la base.
Impacto. Quien copie el monto de la ficha lleva menos del 10%.
Arreglo mínimo. Mostrar monto_clp en dinero(). Seguro.

### H3-06. La casilla "Vale vista entregado" queda marcada aunque no se guardó
Categoría fallo técnico. VERIFICADO.
Ubicación. interfaz/agenda.html 239, hacer(). Si falla, solo muestra el mensaje y no redibuja.
Evidencia. Con la base ocupada, el mensaje dijo "database is locked", la casilla quedó en True y la base en 0. La ocupación durante la actualización callada ya estaba anotada en F3-11 (se dijo que "no se pierde en silencio"). Lo nuevo es que la pantalla queda diciendo lo contrario de la base cuando el mensaje se va a los 7 segundos.
Arreglo mínimo. En el catch de hacer(), llamar a render() y subir la espera de sqlite a 30 segundos. Seguro.

### H3-07. Una causa a mano quitada pierde su botón "Volver a agendar"
Categoría fallo técnico. VERIFICADO sobre la copia real.
Ubicación. db/esquema.sql 188 (id sin AUTOINCREMENT) e interfaz/datos.py 598 y 607, historial().
Evidencia. C-8034-2020 fue la número 1 y está quitada. Hoy puede_volver es True. Al agregar cualquier causa a mano, SQLite reutiliza el número 1 y C-8034-2020 pasa a False. Sigue en False después de quitar la nueva. Sus datos siguen en la base pero no hay cómo recuperarlos desde la página. Va a pasar con la próxima causa a mano.
Arreglo mínimo. En agregar_manual, usar un id mayor que el máximo de agenda_manual y de agenda_historial.manual_id. Sin cambiar el esquema. Seguro.

### H3-08. La papeleta imprime frases del programa como si fueran datos
Categoría fallo técnico. VERIFICADO.
Ubicación. motor/forma_vale_vista.py 91 y 92, interfaz/agenda.html 275.
Evidencia. El .docx de C-12684-2025 dice "A Nombre de: Juzgado Civil de Santiago" y "RUT: Sin RUT en la tabla de tribunales". 39 de 246 vigentes no tienen RUT, y en 14 la papeleta diría "Sin tribunal".
Arreglo mínimo. Sin RUT o sin tribunal, dejar la línea en blanco y avisar en rojo en el panel. Seguro.

### H3-09. La papeleta usa la UF de hoy para remates futuros y no lo dice
Categoría incongruencia. VERIFICADO.
Ubicación. interfaz/agenda.html 245 (pesosHTML), 259 (montoMin) y 264 (papHTML).
Evidencia. C-3530-2023 (13 de Enero de 2027). El panel dice "Mantener el monto mínimo ($4.944.638)", calculado con la UF del 22 de Diciembre. Solo hasta el 9 de Enero la UF ya sube ese monto en $14.477. 58 de 93 vigentes en UF no tienen todavía UF publicada para su día.
La ficha pone "provisoria" mirando la fecha de ENTREGA, no la del remate, así que cuando no hay fecha de entrega dice solo "del Mar. 22 Dic.", sin la marca. n = 6 vigentes, entre ellas esta. Choca con la decisión del 5 de Noviembre.
Arreglo mínimo. Decidir la marca con la fecha del remate y repetirla en el panel, con el consejo de imprimir después del 9 o llevar de más. Seguro.

### H3-10. 14° Civil. La ficha dice "a la orden del postor" y a la vez "a nombre de" el tribunal
Categoría incongruencia y laguna de info. VERIFICADA la contradicción. SUPUESTO (80%) que lo correcto es que el beneficiario sea el postor.
Ubicación. motor/forma_vale_vista.py 91, interfaz/papeleta.py 40.
Evidencia. C-4945-2026. El aviso pide "vale vista tomado a propia orden, susceptible de ser endosado". El .docx sale "A Nombre de: Décimo Cuarto Juzgado Civil, RUT 60.306.014-8, Tipo Endosable". 11 vigentes, 27 en la base.
Impacto. Un vale vista emitido a nombre del tribunal no es "a propia orden", y Diego no podría endosarlo.
Necesita decisión. ¿En el 14° la papeleta va a nombre de Diego con su RUT? Mientras tanto, una advertencia en el panel es segura.

### H3-11. Nada avisa que el plazo del vale vista ya venció
Categoría laguna de info. VERIFICADO.
Ubicación. interfaz/datos.py 159 (color_vv) y las tarjetas de agenda.html. F1-05 trató solo el plazo vencido AL PUBLICARSE. Esto es el vencido hoy.
Evidencia. El 22 de Diciembre en la noche, 27 de las 246 vigentes tienen la entrega vencida y siguen en verde "Calculado". C-11543-2023, agendada, tuvo su única entrega el 21 de Diciembre de 9:00 a 11:00, sigue sin marcar y la pantalla no lo dice.
Necesita decisión sobre el texto y si el buscador las manda al fondo. Una etiqueta "Plazo vencido" es segura.

### H3-12. Ventas propone una puja menor que el mínimo y calcula ganancia con ella
Categoría laguna de info. VERIFICADO con un Supabase de mentira.
Ubicación. interfaz/venta.py, calcular(), e interfaz/agenda.html 576 y 656.
Evidencia. C-11543-2023, mínimo $51.301.262, precio de venta $60.000.000, margen $20.000.000. Resultado, puja sugerida $38.500.000, delta $20.000.000 y retorno 50%, sin aviso. Nadie puede adjudicarse bajo el mínimo. Solo hay aviso si la puja sugerida es cero o negativa. Con una puja máxima escrita tampoco se compara.
Arreglo mínimo. Aviso rojo "menor que el mínimo" en la puja sugerida y en la máxima. El aviso es seguro. Si además no debe calcularse delta ni retorno, decide Diego.

### H3-13. Ventas valoriza lo ya rematado con la UF de hoy y lo llama provisorio para siempre
Categoría fallo técnico. VERIFICADO.
Ubicación. interfaz/uf.py 147 (entrega solo de hoy en adelante) y agenda.html 537.
Evidencia. C-1585-2023, rematada el 11 de Noviembre. Muestra "UF de hoy, provisoria" (41.606,18). La del día del remate, 41.309,19, está en uf_guardada.json. Son $121.363 de diferencia en 408,6431 UF y crece cada día. La tabla es justamente para lo comprado.
Arreglo mínimo. Entregar también los días pasados que ya están guardados. Seguro.

### H3-14. El buscador queda con resultados viejos
Categoría fallo técnico. VERIFICADO.
Ubicación. interfaz/agenda.html 695 (solo busca si no hay resultados) y 239 (solo refresca con el panel abierto).
Evidencia. Buscar C-14721-2023, cerrar el panel, quitarla con la X y abrir la lupa. Dice "Ya está en tu calendario", no ofrece agregarla y Revisar ficha no abre nada. Por el mismo código, una edición que llega con la actualización callada no aparece hasta tocar un filtro (SUPUESTO 90%, leído y no ejecutado).
Arreglo mínimo. Buscar siempre al abrir el panel. Seguro.

## Severidad baja

### H3-15. La marca de vale vista entregado se pierde en dos caminos
Categoría fallo técnico. VERIFICADO.
a) Quitar una causa del diario y Volver a agendar la deja sin marca (1 a 0). En una causa a mano sí se conserva. datos.py 647 y 659.
b) reemplazar_manual (datos.py 727) pisa la marca si la publicada ya estaba agendada como entregada (1 a 0).
Arreglo mínimo. En b), conservar el mayor de los dos valores, seguro. En a), guardar la marca al quitar, o confirmar que Diego quiere partir de cero.

### H3-16. Tasación Inciti repetida y rótulo falso en Ventas
Categoría incongruencia. VERIFICADO.
a) La tasación se cruza por causa y no por propiedad (venta.py 337). En C-253-2025 los tres lotes 17, 18 y 26 mostraron la misma tasación y entraron con ella al promedio. En la base hay 19 causas con más de una propiedad, 54 propiedades. "Tasó ..." lo atenúa, pero no hay aviso. Sugerencia, nota "tasación única para N propiedades de esta causa". Segura.
b) El resumen dice "(1 de 8 con precio de venta)" con 2 filas que lo tenían, porque cuenta las que tienen delta (agenda.html 597). Debe decir "con delta calculado". Segura.

### H3-17. La fecha a mano acepta cualquier año y la tarjeta no lo muestra
Categoría fallo técnico. VERIFICADO.
datos.py 709. Se guardó 0226-03-01. La tarjeta dice "Mié. 1 Mar." y el calendario no la muestra. La ficha sí deja ver el año. corta() (61) nunca lo escribe, y por eso C-18503-2019 aparece primera en el buscador como "Mié. 6 Nov." siendo de 2024, con su alerta roja solo en la ficha. Es pariente de F3-04, que Diego dejó sin hacer. Sugerencia, rechazar años que no sean el actual o el siguiente y escribir el año cuando no sea el de hoy. Segura.

### H3-18. Documentos contra pantalla
Categoría incongruencia y poda .md. VERIFICADO.
a) ESTADO_PROYECTO.md 39 dice que la tarjeta lleva solo tribunal, dirección y remate y que los avisos van solo en la ficha. agenda.html 315 pinta todas las alertas en la tarjeta. "Avisos" puede significar los links. Preguntar a Diego.
b) ESTADO 20 y PREGUNTAS_ABOGADO.md 15 dicen que la garantía sin base se muestra como ASUMIDO. La línea 203 dice que se quitó, y hay 0 alertas con esa palabra en la base. Falta la corrección al lado, y la etiqueta en la página es código muerto.
c) ESTADO 32 dice tres meses apilados. La página muestra dos.
d) ESTADO 73 dice "La agenda va por remate" y 14 tablas. La línea 19 dice que va por propiedad, y así está en la base. Las tablas son 15 con agenda_historial, que falta en db/LEEME_BASE_DATOS.md.
e) La visita al tribunal (juntar vales vista del mismo tribunal y día) es una decisión sin construir. La vista v_entregas_vv solo la usan las pruebas y no figura entre los pendientes.
f) remate_asistido y notas no tienen control en la página, pero el nuevo llamado avisa que "remate asistido volvió a cero".
b), c) y d) son seguras. a), e) y f) son de Diego.

## Qué revisé y qué no pude comprobar
- Revisé ficha, tarjetas, buscador, historial, papeleta, requisitos y Ventas, con el código completo de interfaz/. Los mínimos se compararon con un patrón propio y lectura de cada diferencia, así que pueden quedar errores que ese patrón tampoco vea.
- No pude mirar Supabase, las filas reales de Ventas ni el tasaciones.csv real. H3-12, H3-13 y H3-16 usan filas de mentira.
- No contrasté el texto guardado con la página impresa. Que el 3 suelto sea el signo ° se apoya en que otras ediciones del mismo aviso lo traen bien.
- No probé Windows, el .docx abierto en Word ni la impresión.
- No audité fecha, hora, modalidad y dirección contra el aviso, ni el cálculo del plazo del vale vista.
- Sin medir. Que "Marcar como visto" se trague un cambio que entre durante una actualización callada (visto() marca por propiedad, no por lo mostrado).
