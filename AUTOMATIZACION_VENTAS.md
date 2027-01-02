# Automatización de Ventas (sets semanales)

1 de Enero de 2027. Cómo se llenan los sets y qué hace cada tanda del domingo. Las tandas todavía no corren solas. Esto es lo que tiene que leer la sesión que las haga.

## Cómo llega una propiedad al set

1. El Mercurio lee el diario y guarda su tabla principal en Supabase (proyecto mercurio-robot, estado/principal.csv), sin nombres de personas.
2. La agenda cruza esas causas con sus propios avisos. Lo hace la nube después de leer la edición (servidor\diario.py, armar_semana, necesita el secreto MERCURIO_SUPABASE_KEY) y también el PC al abrir la agenda (interfaz\venta.py, importar_semanas).
3. Cada propiedad queda en venta_propiedades y su aparición en venta_semanas, las dos en Supabase, proyecto Agendar_Calendario. Un aviso repetido no vuelve a entrar. Un nuevo llamado sí, en la semana nueva.

Lo que una causa no tenga en la agenda no entra. Así quedó fuera sola la 9000-2026, que era una notificación y no un remate.

## Reglas para las dos tandas

- Trabajar con la vista v_venta_trabajo y la semana que corresponde (semana es el lunes). Trae rol_avaluo, comuna, mínimo en pesos, puja, da_el_margen y lo ya anotado en auto.
- Escribir SOLO con la función venta_anotar(bien_clave, campo, valor, fuente, nota). Nunca con update. Lo que Diego escribió a mano está en otra columna y siempre manda.
- El valor va en pesos, solo números. Si no se encontró, valor vacío y el motivo en la nota (queda a la vista en la celda).
- No repetir lo que ya tiene valor en auto.
- Un dato dudoso no se escribe como valor. Se deja el motivo.
- Ante un captcha o "The requested URL was rejected" se detiene ese portal y se avisa. No se insiste ni se busca otro camino.

Ejemplo. select venta_anotar('9797-2025|16 juzgado civil de santiago', 'tasacion_propiteq', '119000000', 'Propiteq', 'Rol 5558-43');

## Tanda 1. Propiteq (nube, PC apagado)

- Para cada propiedad de la semana con rol_avaluo. Buscar en Propiteq SIEMPRE por rol y comuna, nunca por dirección.
- El valor sale gratis en la ficha ("Valor estimado"). Solo cobra el PDF, que no se pide.
- Comprobar que el rol y la comuna de la ficha sean los de la fila antes de anotar. Campo tasacion_propiteq.
- Sin rol_avaluo no se busca. Se anota vacío con la nota "Sin rol de avalúo".

## Tanda 2. En el PC y el Chrome de Diego

Después de la tanda 1, y solo con las filas que dan el margen (da_el_margen en true). Las demás ya están descartadas.
1. Mandamiento en el PJUD, con D:\Mercurio\Exploracion_PJUD\instrucciones\INSTRUCCIONES_PJUD.md. Campos mandamiento_clp y, si viene en UF, además mandamiento_uf. La agenda muestra el de pesos, así que una deuda en UF se anota también convertida, con la UF usada en la nota. Que supere la puja solo avisa, no descarta, porque el banco no siempre puja.
2. Contribuciones en la TGR, por región, comuna y rol. Campo deuda_contribuciones.
3. Números de cliente. Campos cliente_luz, cliente_agua, cliente_gas. El portal de Enel y Aguas Andinas piden captcha.
4. Deudas en Servipag con el número de cliente. Campos deuda_luz, deuda_agua, deuda_gas. Falta probar una consulta real.

## Qué pone la agenda sola

Precio de venta, el promedio de las tasaciones menos $15.000.000. Margen, $20.000.000. Con una sola tasación usa esa. Orden, primero las que dan el margen por % de retorno, después las que no, al final las sin tasación.
