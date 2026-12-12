# Portales de pago por comuna (Región Metropolitana)

Generado el 11 de Diciembre de 2026 con búsquedas en la web, para la columna de deudas de Ventas. Los datos viven en db/portales_pago.json, que es lo que lee la agenda. Una comuna puede tener dos empresas según el sector, y en ese caso manda la boleta. Lo que dice (en blanco) no se pudo confirmar y queda para que Diego lo revise.

## Empresas y su página de pago

| Empresa | Página | Verificada | Nota |
|---|---|---|---|
| Aguas Andinas | https://www.aguasandinas.cl/web/aguasandinas/pagar-mi-cuenta | No | Dirección tomada de una ayuda de terceros. El sitio bloquea la lectura automática, no se pudo abrir. |
| Aguas Cordillera | https://www.google.com/search?q=pagar+cuenta+Aguas+Cordillera | No | Sin página confirmada, el enlace busca en Google. |
| SMAPA | https://www.smapa.cl | No | Sitio oficial de SMAPA. El botón de pago no se pudo leer sin JavaScript. |
| Sacyr Agua Metropolitana | https://www.google.com/search?q=pagar+cuenta+Sacyr+Agua+Chacabuco+Colina | No | Ex Sacyr Agua Chacabuco. Sin página confirmada. |
| Sacyr Agua Lampa | https://www.google.com/search?q=pagar+cuenta+Sacyr+Agua+Lampa | No | Sin página confirmada, el enlace busca en Google. |
| Enel | https://www.enel.cl/es/clientes/servicios-en-linea/pago-de-cuenta.html | Sí | Verificada. Se paga con el número de cliente y su dígito, sin iniciar sesión. |
| CGE | https://www.cge.cl | No | Sitio oficial de CGE. La página de pago no respondió a la lectura automática. |
| Metrogas | https://www.metrogas.cl/pagar-mi-cuenta | Sí | Verificada. Única distribuidora de gas natural por red en la RM. El gas de balón no deja deuda en la propiedad. |

## Por comuna

| Comuna | Agua | Luz | Gas | Nota |
|---|---|---|---|---|
| Alhué | (en blanco) | (en blanco) | Metrogas | Agua y luz sin confirmar. Hay cooperativas de agua potable rural. |
| Buin | Aguas Andinas | CGE | Metrogas |  |
| Calera de Tango | Aguas Andinas | CGE | Metrogas |  |
| Cerrillos | SMAPA, Aguas Andinas | Enel | Metrogas |  |
| Cerro Navia | Aguas Andinas | Enel, CGE | Metrogas |  |
| Colina | Sacyr Agua Metropolitana | Enel | Metrogas | Agua, hay otras sanitarias en Chicureo y sectores nuevos (Aguas Manquehue, Aguas de Colina). Revisar la boleta. |
| Conchalí | Aguas Andinas | Enel | Metrogas |  |
| Curacaví | Aguas Andinas | (en blanco) | Metrogas | Luz sin confirmar. |
| El Bosque | Aguas Andinas | CGE | Metrogas |  |
| El Monte | Aguas Andinas | CGE | Metrogas |  |
| Estación Central | SMAPA, Aguas Andinas | Enel | Metrogas |  |
| Huechuraba | Aguas Andinas | Enel | Metrogas |  |
| Independencia | Aguas Andinas | Enel | Metrogas |  |
| Isla de Maipo | Aguas Andinas | CGE | Metrogas |  |
| La Cisterna | Aguas Andinas | Enel | Metrogas |  |
| La Florida | Aguas Andinas | Enel | Metrogas |  |
| La Granja | Aguas Andinas | Enel | Metrogas |  |
| La Pintana | Aguas Andinas | CGE | Metrogas |  |
| La Reina | Aguas Andinas | Enel | Metrogas |  |
| Lampa | Sacyr Agua Lampa | Enel | Metrogas | Agua, Batuco y otros sectores pueden tener otra sanitaria o agua potable rural. |
| Las Condes | Aguas Cordillera, Aguas Andinas | Enel, CGE | Metrogas |  |
| Lo Barnechea | Aguas Cordillera, Aguas Andinas | Enel | Metrogas | Agua, en algunos sectores puede ser Aguas Manquehue (no confirmado). |
| Lo Espejo | Aguas Andinas | Enel | Metrogas |  |
| Lo Prado | Aguas Andinas | Enel | Metrogas |  |
| Macul | Aguas Andinas | Enel | Metrogas |  |
| Maipú | SMAPA | Enel, CGE | Metrogas |  |
| María Pinto | (en blanco) | (en blanco) | Metrogas | Agua y luz sin confirmar. Hay comités de agua potable rural. |
| Melipilla | Aguas Andinas | CGE | Metrogas | Agua, fuera de la ciudad hay comités de agua potable rural. |
| Ñuñoa | Aguas Andinas | Enel | Metrogas |  |
| Padre Hurtado | Aguas Andinas | CGE | Metrogas |  |
| Paine | Aguas Andinas | CGE | Metrogas |  |
| Pedro Aguirre Cerda | Aguas Andinas | Enel | Metrogas |  |
| Peñaflor | Aguas Andinas | CGE | Metrogas |  |
| Peñalolén | Aguas Andinas | Enel | Metrogas |  |
| Pirque | Aguas Andinas | CGE | Metrogas |  |
| Providencia | Aguas Andinas | Enel, CGE | Metrogas |  |
| Pudahuel | Aguas Andinas | Enel, CGE | Metrogas | Agua, en algunos sectores puede ser Aguas Santiago Poniente (no confirmado). |
| Puente Alto | Aguas Andinas | CGE | Metrogas |  |
| Quilicura | Aguas Andinas | Enel, CGE | Metrogas |  |
| Quinta Normal | Aguas Andinas | Enel | Metrogas |  |
| Recoleta | Aguas Andinas | Enel | Metrogas |  |
| Renca | Aguas Andinas | Enel | Metrogas |  |
| San Bernardo | Aguas Andinas | CGE | Metrogas |  |
| San Joaquín | Aguas Andinas | Enel | Metrogas |  |
| San José de Maipo | Aguas Andinas | CGE | Metrogas |  |
| San Miguel | Aguas Andinas | Enel | Metrogas |  |
| San Pedro | (en blanco) | CGE | Metrogas | Agua sin confirmar, zona rural. |
| San Ramón | Aguas Andinas | Enel | Metrogas |  |
| Santiago | Aguas Andinas | Enel | Metrogas |  |
| Talagante | Aguas Andinas | CGE | Metrogas |  |
| Tiltil | Aguas Andinas | Enel | Metrogas |  |
| Vitacura | Aguas Cordillera, Aguas Andinas | Enel, CGE | Metrogas |  |

## Fuentes

- Enel, comunas de concesión, comunicado de prensa del 5 de mayo de 2026 (enel.cl).
- CGE, 19 comunas, El Desconcierto del 7 de mayo de 2025. El Bosque, La Pintana y El Monte, reportes de CGE de agosto de 2024 (mediabanco.com, 24horas.cl). Isla de Maipo, Diario Financiero.
- Aguas Andinas, localidades atendidas, decreto tarifario (bcn.cl) y Diario Oficial del 22 de agosto de 2025.
- Aguas Cordillera, Emol del 1 de Diciembre de 2026. SMAPA, Chócale de agosto de 2025 y Municipalidad de Maipú.
- Sacyr Agua en Colina, Diario Oficial de 2025. Metrogas, página de pago revisada el 11 de Diciembre de 2026.
