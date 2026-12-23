# Auditoría 5. Operación, recuperación y seguridad

Fecha 22 de Diciembre de 2026. Trabajo hecho sobre copias desechables de /home/claude/aud_5 (en /home/claude/op5). No se llamó a Haiku, Supabase, GitHub ni El Mercurio. Los scripts de los simulacros están en /home/claude/op5/sim. Python 3.13 en Linux, no el 3.14 de Windows de Diego.

Resultado de base. Las 21 pruebas dan TODO OK en la copia completa. En un clon limpio (sin lo que .gitignore excluye) fallan 3.

## Resumen por severidad

| ID | Severidad | Tema | ¿Se puede aplicar solo? |
|---|---|---|---|
| H5-01 | Alta | Un corte a media escritura hace que la agenda diga "base dañada" y no abra, estando sana | Sí |
| H5-02 | Media | Disco lleno, respaldo en uso y versión distinta dan un diagnóstico falso o silencio | Sí |
| H5-03 | Alta | Una edición a medias queda "listo", aunque el lector haya dado la alarma | La parte de la alarma sí |
| H5-04 | Media | Una edición marcada sin_remates no se corrige nunca sola | Sí, con cuidado |
| H5-05 | Alta | La agenda solo tiene copias en el mismo disco y Ventas no tiene ninguna | Decide Diego (destino) |
| H5-06 | Media | Si falta el archivo de la base se crea una vacía en silencio y la rotación borra los respaldos buenos | Sí |
| H5-07 | Media | La agenda "de prueba" escribe en la tabla Ventas real | Decide Diego (bloquear o avisar) |
| H5-08 | Media | recargar_ediciones acepta como respaldo una copia de otra base y puede dejar ediciones borradas | Sí |
| H5-09 | Media | Desde un clon limpio fallan 3 pruebas y no hay guía de recuperación | Sí |
| H5-10 | Media | "TODO OK" no cubre la conexión con Supabase, el lector ni el servidor local | Sí |
| H5-11 | Media | La llave que despierta la nube vence y la fecha no está anotada | Diego da la fecha |
| H5-12 | Media | No hay forma de cargar una edición leída a mano si la nube falla | Decide Diego |
| H5-13 | Baja | .gitignore no cubre archivos que los .md dan por "fuera de git" | Sí |
| H5-14 | Baja | Al reabrir se borran y recrean las vistas sin transacción | Sí |
| H5-15 | Baja | Documentos y mensajes desactualizados, migraciones ya aplicadas | Sí |

---

## H5-01. Un corte a media escritura deja la agenda cerrada con un falso "la base está dañada"

Categoría fallo técnico. Severidad alta. VERIFICADO (simulacro).

Ubicación. db/respaldo.py líneas 38 a 50 (abre el origen con mode=ro y convierte cualquier error en "error al copiar"), interfaz/servidor.py, servidor() y main().

Causa. Si el PC se apaga o el proceso muere mientras SQLite escribe, queda agendar_remates.db-journal. SQLite se arregla solo en la siguiente apertura normal, pero para eso necesita escribir. respaldar() abre en solo lectura, no puede deshacer lo pendiente y falla. La agenda nunca llega a crear(), que sí lo habría arreglado.

Evidencia (python3 op5/sim/hot.py y luego el arranque normal).

    diario colgado 1822240
    La base agendar_remates.db está dañada. La base agendar_remates.db no pasó la revisión (error al copiar). No se guardó respaldo.
    --- abrir normal la misma base
    ('ok',) (4819,) (0,)      <- quick_check ok, los 4.819 remates, nada a medias

Si ya existe el respaldo de hoy, respaldar() sale antes y la agenda abre bien. El bloqueo aparece cuando la próxima apertura es otro día, y se repite en cada doble clic.

No es teórico. El 4 de Noviembre ya quedó un diario colgado en la base real (BITACORA_2026-11-04.md línea 32).

Impacto. Diego queda sin agenda, y la página BASE_DANADA.html le pide reponer un respaldo. Seguir ese consejo pierde lo marcado desde ese respaldo, sin necesidad. Si además se borra el -journal "sobrante", la base sana sí queda dañada.

Arreglo mínimo. En respaldo.py línea 38 usar sqlite3.connect(ruta_base) sin mode=ro. Probado. La misma base abre, deja su respaldo y test_interfaz sigue en TODO OK, incluida la revisión de base dañada de verdad. Sumar el simulacro como prueba.

Seguro de aplicar solo. Sí.

## H5-02. Otros problemas comunes se informan mal o no se informan

Categoría fallo técnico. Severidad media. VERIFICADO en Linux. El caso b se simuló con la excepción que daría Windows.

Ubicación. db/respaldo.py líneas 43 a 55, interfaz/servidor.py main() (except sqlite3.DatabaseError y except OSError), db/crear_base.py (raise SystemExit).

| Situación | Lo que pasa hoy |
|---|---|
| a) Disco lleno al respaldar | Página "la base está dañada" y la agenda no abre. El error real se pierde, porque se reemplaza por "error al copiar" |
| b) No se puede borrar un respaldo viejo (archivo en uso, antivirus) | "La agenda ya está abierta. Se abre el navegador." El navegador abre un puerto donde no atiende nadie |
| c) Base de otra versión de esquema | Sale con código 1 y con pythonw no se ve nada |

Evidencia. En b), con unlink fallando en un respaldo, el arranque imprimió esa frase, abrió http://127.0.0.1:8797/ y curl a /api/latido no obtuvo respuesta.

Relación con la auditoría de Octubre. F3-10 solo hablaba del puerto ocupado por otro programa. Los casos a y b nacieron después, con el respaldo diario.

Contexto. Los respaldos ya suman 792 MB y la base crece cerca de 0,65 MB por edición (40,7 MB en 63 ediciones).

Arreglo mínimo. Que un respaldo fallido no impida abrir. Solo "quick_check distinto de ok" debe frenar. Lo demás se anota en servidor.log y sale como franja "hoy no se pudo respaldar". El borrado de viejos va en su propio try. El except OSError debe rodear solo la toma del puerto.

Seguro de aplicar solo. Sí.

## H5-03. Una edición publicada a medias queda cerrada como "listo"

Categoría fallo técnico y punto ciego. Severidad alta. VERIFICADO el mecanismo. SUPUESTO que ocurra con la sección 1616 partida (50% en un año).

Ubicación. servidor/diario.py, revisar_captura() (solo mira alarmas que empiezan con "No se pudo leer"), motor/sincronizacion.py línea 16 (_INCOMPLETA no incluye las alarmas de navegación), motor/navegacion_logica.py ordenar() (produce la alarma que nadie usa).

Evidencia. Se tomaron capturas reales y se quitó la última página, como si no estuviera publicada (op5/sim/parcial.py).

| Edición | Avisos completos | Avisos sin la última página | Alarma del lector | ¿La nube ve problema? |
|---|---|---|---|---|
| 14 de Octubre, sin C8 | 61 | 20 | "B11 dice que siguen avisos en C8, pero esa página no existe" | No |
| 12 de Noviembre, sin C9 | 86 | 68 | "B11 dice que siguen avisos en C9, pero esa página no existe" | No |
| 14 de Diciembre, sin B11 | 44 | 7 | Ninguna | No |

Con solo esa alarma guardada en la edición, estado_sincronizacion devuelve al_dia True y ninguna franja (op5/sim/sinrem.py).

El diario a medias ya pasó. El 17 de Diciembre a las 6:31 el cuerpo B tenía 9 páginas de 12 (BITACORA_2026-12-21.md punto 1), 1 de 63 ediciones. Ese día no apareció ninguna página de remates y por eso se notó. Con una sola página publicada habría quedado "listo". El arreglo de INTENTO_FINAL del 21 de Diciembre no cubre este caso, porque diario.py ni siquiera lo considera un problema.

Impacto. Remates que no entran al buscador, sin franja y con la edición "al día". Si además es la primera publicación de una causa, Diego no se entera.

Arreglo mínimo.
1. En revisar_captura contar como problema las alarmas "pero esa página no existe en la edición". Antes del último intento se reintenta y en el último queda incompleta. Sumar el mismo texto a _INCOMPLETA para la franja ámbar. En las 77 carpetas de capturas actuales hay 0 alarmas de ese tipo, así que no crea falsas alarmas.
2. El caso sin alarma (páginas correlativas) necesita otra señal. La corrida de las 8:35 ya se ejecuta todos los días y podría comparar la cantidad de páginas por cuerpo con la de la captura guardada.

Seguro de aplicar solo. El punto 1 sí. El punto 2 necesita decisión, porque obliga a recargar una edición ya cargada.

## H5-04. Una edición marcada sin_remates no se corrige nunca sola

Categoría fallo técnico. Severidad media. VERIFICADO.

Ubicación. servidor/diario.py pendientes() (solo None y "fallida"), interfaz/nube.py _actualizar_medido (una fecha que ya está en la base se salta).

Evidencia (op5/sim/sinrem.py). El PC carga una edición sin_remates con 0 avisos. Después la nube la relee completa y su marca pasa a listo con 31 avisos.

    primera ['2026-12-17'] [('2026-12-17', 0, 'con_alarmas')]
    la nube la releyo completa. el PC [] [] [('2026-12-17', 0, 'con_alarmas')]
    pendientes con sin_remates []

Es lo que obligó el 21 de Diciembre a borrar a mano la fila de la base real, la captura del PC y dos archivos de Supabase. Es pariente de F2-07 (marca incompleta), que quedó en el grupo 5 con 0 casos. Este ya tiene 1 caso real.

Arreglo mínimo. Que pendientes() incluya "sin_remates", y que nube.py vuelva a cargar una edición local con 0 avisos cuando su marca ya diga listo. Con 0 avisos no hay nada agendado que se pueda perder. Ojo, el máximo de 2 días atrasados por corrida se comparte.

Seguro de aplicar solo. Sí, con prueba.

## H5-05. Lo irreemplazable no tiene copia fuera del disco

Categoría laguna de info y punto ciego. Severidad alta por impacto, probabilidad baja. VERIFICADO en código y documentos.

Ubicación. db/respaldo.py carpeta_de() (la carpeta va junto a la base), .gitignore línea 1, interfaz/venta.py.

- Causas agendadas, quitadas, historial y vistos existen solo en agendar_remates.db. Sus 33 respaldos están en D:\Agendar_Remates\respaldos, el mismo disco. Un disco roto, un robo o un ransomware se lleva todo.
- Los montos de Ventas viven solo en Supabase, tabla venta_propiedades, en plan gratis (BITACORA_2026-10-20.md línea 12). Ningún código los copia. SUPUESTO 95%, ese plan no incluye respaldos automáticos.
- Las ediciones sí se recuperan, porque la nube guarda capturas y respuestas de Haiku.

Ningún .md dice que esto se haya decidido así. La auditoría de Octubre propuso exportar las causas (sección F3, ideas de mejora) y no hay respuesta anotada.

Aparte, 19 de los 33 respaldos son copias manuales "_antes_..." nombradas en las bitácoras. La rotación solo mira nombres agendar_remates_AAAA-MM-DD.db, así que esas 19 no se borran nunca.

Arreglo mínimo. Al respaldar, escribir además un archivo chico (menos de 1 MB) con las tablas agenda, agenda_manual, agenda_quitados, agenda_historial y las filas de Ventas, y copiarlo a un segundo lugar.

Decide Diego. Cuál es el segundo lugar (OneDrive, otro disco o pendrive) y si se borran las 19 copias manuales.

## H5-06. Si falta el archivo de la base, se crea una vacía y los respaldos buenos se van borrando

Categoría fallo técnico. Severidad media. VERIFICADO.

Ubicación. db/respaldo.py (devuelve None si la base no existe), db/crear_base.py crear(), interfaz/servidor.py servidor().

Evidencia (op5/sim/base_falta.py), con 14 respaldos buenos al lado.

    base recreada vacia 172032 agenda 0 franja ['SIN SINCRONIZAR. La base no tiene ninguna edición cargada.']
    respaldos que quedan 14 de los buenos 0      (después de 14 días de uso)

Escenario. Un antivirus la pone en cuarentena, alguien la renombra o una reposición queda a medias. Al abrir se bajan las ediciones de los últimos 30 días, la franja desaparece y la agenda parece normal, pero sin las causas de Diego. En 14 días de uso no queda ningún respaldo diario con ellas.

Arreglo mínimo. Si la base no existe y hay respaldos con su nombre, no crear nada y abrir la página de aviso con los días disponibles.

Seguro de aplicar solo. Sí.

## H5-07. La agenda "de prueba" escribe en la tabla Ventas real

Categoría incongruencia. Severidad media. VERIFICADO.

Ubicación. "Abrir Agenda (prueba).bat" línea 2 ("para revisar la interfaz sin tocar la base real"), ESTADO_PROYECTO.md sección Cómo se corre ("Para probar sin tocar la base real"), interfaz/servidor.py rutas /api/venta/*, que usan V.leer_config() sin mirar qué base está abierta.

Evidencia. Servidor abierto con interfaz_prueba.db y un Supabase de mentira en config.py.

    SUPABASE RECIBE PATCH /rest/v1/venta_propiedades?bien_clave=eq... {"puja_maxima": 1, ...}
    SUPABASE RECIBE PATCH ... {"activa": false, ...}
    SUPABASE RECIBE POST /rest/v1/venta_propiedades?on_conflict=bien_clave ...

Impacto. Una puja o una propiedad cambiada "probando" cambia los números con que Diego decide una compra. No hay copia para volver atrás (H5-05).

Arreglo mínimo. Si la base abierta no es la real, rechazar las acciones de escritura de Ventas con un mensaje.

Decide Diego. Bloquear Ventas en la agenda de prueba o solo avisar en pantalla. Bloquear es lo más simple.

## H5-08. recargar_ediciones acepta el respaldo de otra base y puede dejar ediciones borradas

Categoría fallo técnico. Severidad media. VERIFICADO.

Ubicación. db/recargar_ediciones.py, revisión glob(f"*{hoy}*.db") y las dos transacciones separadas (borrar y después cargar). La misma revisión floja está en db/migrar_f2_01.py y db/migrar_preguntas_2_4.py. En cambio igualar_a_recarga, migrar_24_civil y migrar_texto_sin_dato buscan bien, por el nombre de la base.

Evidencia 1. En respaldos solo estaba interfaz_prueba_2026-12-22.db, que se crea al abrir la agenda de prueba. Aun así borró y recargó.

    python3 -m db.recargar_ediciones agendar_remates.db 2026-12-14 --aplicar
    2026-12-14 44 avisos 44 remates
    Aplicado.

Evidencia 2 (op5/sim/recfalla.py). Si la carga falla después del borrado, de 2 ediciones quedan 0.

Además su descripción dice que revisa agenda_manual, y el código no lo hace.

Arreglo mínimo. Usar carpeta_de(ruta).glob(f"{ruta.stem}_{hoy}*.db"). Antes de borrar, cargar esas ediciones en una base temporal para comprobar que cargan.

Seguro de aplicar solo. Sí.

## H5-09. Desde un clon limpio fallan 3 pruebas y no hay guía para recuperar el proyecto

Categoría laguna de info. Severidad media. VERIFICADO.

Ubicación. pruebas/test_interfaz.py línea 194, pruebas/test_nube.py líneas 19, 46 y 66, pruebas/test_servidor.py línea 19, ESTADO_PROYECTO.md sección Cómo se corre ("las veintiuna deben terminar en TODO OK").

Evidencia. Copia sin lo que .gitignore excluye.

    test_interfaz salida=1  No such file: agendar_remates_vacia_antes_carga_21oct.db
    test_nube     salida=1  No such file: capturas
    test_servidor salida=1  No such file: capturas

Las tres dependen de archivos que solo están en el PC (dos .db de prueba, la base vacía y las capturas del 18 y 21 de Octubre). Son justo las pruebas de la agenda, la actualización y la nube. interfaz_prueba.db es además la base que abre "Abrir Agenda (prueba).bat", o sea que la referencia de una prueba cambia con el uso.

Falta también un paso a paso para otro PC o para reponer un respaldo (crear .venv, instalar requirements, qué claves lleva config.py, qué archivo copiar). ESTADO dice que no se descarta otro PC y BASE_DANADA.html solo dice "Pídele a Claude". No encontré registro de una reposición ensayada.

Arreglo mínimo. Dejar en banco_pruebas las capturas de esos dos días y armar las bases de prueba desde ahí. Agregar una sección corta "Recuperar" en ESTADO.

Seguro de aplicar solo. Sí. Las capturas son texto del diario, como las que ya están en banco_pruebas.

## H5-10. "TODO OK" no cubre la conexión con Supabase, el lector ni el servidor local

Categoría punto ciego. Severidad media. VERIFICADO.

Se hicieron 31 mutaciones en código de operación (op5/sim/mut.py, detalle en mut.txt). 14 se detectaron y 17 pasaron con TODO OK en las pruebas que corresponden a ese módulo. Las que importan.

| Daño que ninguna de esas pruebas nota | Archivo |
|---|---|
| Un error 500 o 401 de Supabase se toma como "no existe la marca" | servidor/estado.py |
| Supabase deja de reemplazar la marca y el zip de respuestas | servidor/estado.py |
| El PC ve solo 5 marcas | servidor/estado.py |
| El lector deja de reintentar páginas fallidas | motor/lector_mercurio.py |
| El módulo de la nube queda mal escrito en el flujo | diario.yml |
| Un error del programa en la nube termina en verde | servidor/diario.py |
| Nunca se recuperan días atrasados (máximo 0) | servidor/diario.py |
| El servidor local escucha en toda la red | interfaz/servidor.py |
| El respaldo se hace después de tocar la base | interfaz/servidor.py |
| El latido no renueva la señal y la agenda se apaga en uso | interfaz/servidor.py |
| No se avisa que una edición llegó incompleta | interfaz/nube.py |
| Retomar deja de anotar los cambios de fecha | interfaz/nube.py |

servidor/estado.py no tiene ninguna prueba, porque las demás usan un Supabase de mentira con las mismas funciones. Tampoco hay corrida automática de pruebas en GitHub, así que un push con error llega directo a la lectura de las 6:30.

Lo que sí está bien cubierto. Ninguna prueba salió a internet, con un config.py de claves falsas y un vigía en las conexiones, y ninguna tocó las bases.

Arreglo mínimo. Una prueba de estado.py contra un servidor HTTP local (unas 40 líneas) y afirmaciones para 127.0.0.1, el latido, el orden del respaldo y el nombre del módulo en el yml.

Seguro de aplicar solo. Sí, solo agrega pruebas.

## H5-11. La llave que despierta la nube vence y nadie tiene la fecha en el proyecto

Categoría laguna de info. Severidad media. VERIFICADO el vacío. La fecha se desconoce.

Ubicación. BITACORA_2026-10-20.md línea 39 ("Diego anotó su vencimiento (fecha no registrada aquí)"). ESTADO_PROYECTO.md no lo menciona.

Impacto. Cuando venza, cron-job.org deja de despertar la lectura. El respaldo es el horario propio de GitHub, que según diario.yml "atrasa o no dispara". Un disparo que llegue después de las 8:40 se descarta en el primer paso del mismo flujo. Diego vería "SIN SINCRONIZAR" sin ninguna pista de la causa.

Arreglo mínimo. Diego mira la fecha en GitHub, se anota en ESTADO junto con cómo renovarla y se programa un recordatorio. Pregunta para Diego, ¿qué día vence la llave "cron-job Agendar"?

## H5-12. No hay plan B para cargar una edición si la nube falla

Categoría incongruencia y laguna de info. Severidad media. VERIFICADO.

Ubicación. ESTADO_PROYECTO.md, Próximo paso 7 a ("Si no... se lee a mano"), motor/procesar_edicion.py (candado de la base real), interfaz/nube.py (solo mira fechas con marca en Supabase).

Evidencia.

    python3 -m motor.procesar_edicion 2026-12-22 agendar_remates.db --solo-guardadas
    Por ahora solo en bases de prueba. La base real espera la aprobación de Diego.      (salida 1)

Diego aprobó la carga real el 21 de Octubre y config.py dice CARGA_REAL_APROBADA = True, pero este comando no lo mira. Leer a mano deja la captura en el PC, y nube.py no la carga porque no hay marca. recargar_ediciones exige que la edición ya esté cargada. Solo queda lanzar el flujo a mano en GitHub, que no sirve si lo que falla es GitHub o Supabase.

Decide Diego. a) Que procesar_edicion respete CARGA_REAL_APROBADA y exija respaldo del día, o b) dejar escrito que el único plan B es Run workflow en modo real con la fecha.

## H5-13. .gitignore no cubre lo que los .md dan por "fuera de git"

Categoría incongruencia. Severidad baja. VERIFICADO con git check-ignore. SUPUESTO que no exista una exclusión local en .git/info/exclude, que no pude ver.

No están ignorados. Corretaje/ (ESTADO dice "fuera de git porque traen nombres de personas"), el escrito de C-11543-2023 en Escritos_PJUD (BITACORA_2026-12-18.md línea 6), SII/, respaldos/*.tmp (una copia completa de la base si se corta un respaldo) y respaldos/BASE_DANADA.html. Un git add -A los subiría. El repositorio es privado según ESTADO.

Arreglo mínimo. Agregar Corretaje/, respaldos/, SII/, *.tmp y ese escrito. Seguro de aplicar solo. Sí.

## H5-14. Al actualizar se borran y recrean las vistas sin transacción

Categoría fallo técnico. Severidad baja. VERIFICADO en condiciones forzadas.

Ubicación. db/esquema.sql líneas 251 a 358 (DROP VIEW y CREATE VIEW), que crear() corre en cada apertura y en cada Actualizar.

Evidencia (op5/sim/carrera.py). Con 3 lectores continuos y 88 aperturas, 32 de 2.186 lecturas fallaron con "no such table: v_buscador" o "v_calendario". En servidor.log real hay 0 casos, así que en el uso normal es raro. Si ocurre, sale un error que desaparece al recargar.

Arreglo mínimo. Envolver las vistas en BEGIN y COMMIT dentro de esquema.sql. Seguro de aplicar solo. Sí.

## H5-15. Documentos, mensajes y scripts vencidos de esta dimensión

Categoría poda .md e incongruencia. Severidad baja. VERIFICADO.

- ESTADO_PROYECTO.md línea 73 dice 14 tablas. La base tiene 15 (falta contar agenda_historial). db/LEEME_BASE_DATOS.md no describe esa tabla, ni el respaldo diario, ni que Ventas vive en Supabase.
- motor/procesar_edicion.py y su encabezado siguen diciendo que la base real "espera la aprobación de Diego" (ver H5-12).
- db/migrar_f2_01.py, migrar_preguntas_2_4.py, migrar_24_civil.py y migrar_texto_sin_dato.py ya se aplicaron y ninguna prueba los usa. Se pueden mover a una carpeta de archivo. Lo mismo pruebas/diag_sii.py y pruebas/diagnostico_sesion.py.

Seguro de aplicar solo. Sí. motor/reglas_tribunal.py línea 124 nombra migrar_24_civil en un comentario.

---

## Dato para el auditor de lectura (fuera de mi dimensión)

La edición del 13 de Noviembre tiene 140 avisos en la base, y 37 textos están dos veces, una desde el cuerpo C y otra desde el G. unir_rollos (motor/procesar_edicion.py) solo compara cada cuerpo con el primero, no el C con el G. Dejó 76 alertas "Aviso que solo aparece en el cuerpo...", de las cuales al menos 74 son falsas. VERIFICADO en copia_real.db.

## Revisado y no reportado

- Claves. Busqué claves de Anthropic, Supabase, GitHub, JWT y contraseñas del Mercurio en todos los archivos de la copia, incluidos los registros. No hay ninguna.
- Ya decidido o conocido. F3-04 y F3-05 (Diego los dejó sin hacer), F3-08 (claves que quedan en config.py), F3-09, F3-11, F3-12 y F2-07. Los errores ConnectionAbortedError 10053 de servidor.log son el ruido ya revisado.
- Una nota sobre F3-05. La decisión es del 4 de Noviembre. Desde el 11 de Diciembre el mismo servidor también escribe en Ventas, así que el alcance es mayor que cuando se decidió.
- Integridad de copia_real.db. quick_check ok, sin llaves foráneas rotas, 63 ediciones.

## No pude comprobar

- Nada en Windows ni con Python 3.14 (pythonw, bloqueos de archivos, suspensión del PC, si "Abrir con Windows.bat" se corrió).
- La carpeta real respaldos, su espacio libre en D: y si los 33 archivos abren.
- El estado de GitHub (corridas, secretos, vencimiento de la llave), de cron-job.org y de Supabase (reglas de acceso, si el plan sigue siendo gratis).
- El arreglo de INTENTO_FINAL en un día a medias real. Sigue pendiente según la bitácora del 22.
- Una reposición completa desde un respaldo viejo, porque la copia trae 863 respuestas de Haiku y el PC tiene más.
- Las mutaciones se corrieron contra las pruebas de cada módulo, no contra las 21. Alguna sobreviviente podría caer en otra prueba (SUPUESTO menos de 10%).
