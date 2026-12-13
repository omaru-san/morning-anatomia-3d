# Fusibles y relés del Kia Morning TA (Picanto 2.ª generación)

Investigación del 2026-12-13 para el Morning TA facelift chileno «EX 1.2L 5MT SPORT» (2017, motor G4LA, caja manual, volante a la izquierda). La lista legible por máquina está en [`fusibles_ta.json`](fusibles_ta.json): 93 entradas, cada una con su posición, amperaje, tipo, qué protege, piezas del modelo que dependen de ella, si aplica a esta versión, fuentes y confianza.

Los datos de esta página están escritos con palabras propias a partir de las fuentes. No se copian tablas ni figuras del manual. Las páginas citadas (7-54 a 7-67) son las impresas en el capítulo 7 «Maintenance».

## Fuentes

| Sigla | Fuente | Qué aporta |
|---|---|---|
| **OM16** | [Manual del propietario Kia Morning TA 2016, Europa (en_GB), cap. 7 «Maintenance» (PDF)](https://ownersmanual.kia.com/full_webhelp/TA/2016/en_GB/manual/20150625053608182_91DFJXM5.pdf) | **Principal.** Págs. 7-54 a 7-67: tipos de fusible, fusible de memoria, dibujo de la tapa interior (etiqueta 91941-1Y646), las dos variantes de caja del vano (foco normal, 91950-1Y423; proyector, 91950-1Y442 más caja auxiliar 91940-1Y133), tapa del borne de la batería y tablas con amperaje y circuitos. Figuras con sufijo «L» (volante a la izquierda). |
| **OM17** | [Manual Kia Morning TA 2017, Europa (en_GB), «Maintenance» (PDF)](https://ownersmanual.kia.com/full_webhelp/TA/2017/en_GB/manual/20160304002142650_BBEKLH4G.pdf) | El texto de la sección de fusibles es **idéntico** al de 2016. Confirma que no hubo cambios en el año-modelo 2017. |
| **RG16** | [Manual Kia Morning TA 2016, edición general de exportación (en_RG), PDF completo](https://ownersmanual.kia.com/full_pdf/TA/2016/en_RG) | Mismos datos y la misma etiqueta 91941-1Y646 que OM16. Solo cambian la ortografía británica y las fotos, que son de volante a la derecha (sufijo «R»). Es la edición más cercana a Latinoamérica que hay en línea. |
| **RG14** | [Manual Kia Morning TA 2014, edición general (en_RG), PDF completo](https://ownersmanual.kia.com/full_pdf/TA/2014/en_RG) | TA **antes del facelift**: sirve para ver qué cambió. Sus tablas traen el símbolo de cada fusible, lo que confirma qué ícono es de cada circuito (por ejemplo, el de las aspas es el ventilador del habitáculo y el del radiador, el electroventilador). |
| **CL16** | [Ficha técnica Kia Chile Morning, enero 2016 (Internet Archive)](http://web.archive.org/web/20161119180547/http://www.kia.cl:80/modelo/download/0003500012/Morning-Ficha-T%C3%A9cnica.pdf) | Equipamiento de la SPORT: encendedor, dirección asistida eléctrica, espejos calefaccionados, neblineros, alzavidrios en las 4 puertas, ABS con EBD, techo corredizo. |
| **SMC** | [StartMyCar, Kia Picanto 2016 (TA), fusibles](https://www.startmycar.com/kia/picanto/info/fusebox/2016) | Tercero. Numera los fusibles (F1 a F45) y dice que los del panel interior son **mini**. Sale del mismo manual y tiene errores en la caja del vano (ver diferencias). |
| **AG** | [AutoGenius, Kia Picanto mk2 (desde 2011)](https://www.autogenius.info/kia-picanto-mk2-from-2011-fuse-box-diagram/) | Tercero. Reproduce la tabla del TA antes del facelift (coincide con RG14). |
| **WP** | [Wikipedia, «Automotive fuse»](https://en.wikipedia.org/wiki/Automotive_fuse) | Código de colores común a los fusibles de cuchilla (mini y mini de perfil bajo). |

No hay manual del TA en español ni edición latinoamericana en ownersmanual.kia.com. Probé `full_webhelp` y `full_pdf` para los años 2011 a 2017 en los idiomas en_GB, en_RG, en_AU, es_ES, es_LA y es_RG: solo responden en_GB (2014 a 2017) y en_RG (2014 a 2017). Las páginas de [fuse-box.info](https://fuse-box.info/?p=9364) y [fuseandrelay.com](https://fuseandrelay.com/kia/picanto-2-3.html) tienen sus tablas en imágenes o en una traducción automática poco fiable, así que no se usaron como fuente de datos.

## Resumen

- **Hay tres puntos con fusibles:** el panel interior del conductor, la caja del vano junto a la batería y un fusible pequeño en la tapa del borne positivo ([OM16, 7-54, 7-57, 7-64](https://ownersmanual.kia.com/full_webhelp/TA/2016/en_GB/manual/20150625053608182_91DFJXM5.pdf)). Con focos de proyector se suma una **caja auxiliar** en el vano, con los minifusibles del motor y de las luces.
- **El manual nombra cuatro tipos:** de cuchilla (amperajes bajos), de cartucho, el fusible del borne de la batería y el multifusible. Confianza alta.
- **Panel interior:** 45 puestos, todos minifusibles. Son 44 con nombre en la tabla, más un segundo copo de nieve que la tabla no describe. Lleva además un fusible de memoria, que es el bloque central extraíble con ROOM 1 y AUDIO. En la tapa no hay relés.
- **Caja del vano, tipo foco normal:** un multifusible (125 A y 80 A), 11 puestos de cartucho de los que 10 se usan en este tipo, 16 minifusibles y un bloque de relés integrado (PCB) que no aparece en la tapa.
- **Caja del vano, tipo proyector:** los mismos cartuchos más el B+3 de 40 A, que alimenta la caja auxiliar de 15 minifusibles.
- **Borne de la batería:** un fusible AMS de 10 A en la tapa del positivo (tipo A o tipo B).
- **El multifusible no va en el borne de la batería.** Va apernado dentro de la caja del vano, abajo a la izquierda de la etiqueta. La foto de la pág. 7-57 muestra dos espárragos en la caja.

## 1. Panel interior (lado del conductor)

Va en la parte baja del tablero, a la izquierda de la columna, tras una tapa ([OM16, 7-56 y 7-58](https://ownersmanual.kia.com/full_webhelp/TA/2016/en_GB/manual/20150625053608182_91DFJXM5.pdf)). La etiqueta es la **91941-1Y646**, la misma en en_GB 2016, en_GB 2017 y en_RG 2016.

**Cómo leer la posición.** El manual dibuja la etiqueta girada 90°, con el texto «USE THE DESIGNATED FUSE ONLY» en vertical a la izquierda. Así se ve una grilla de **11 filas por 5 columnas**. En la foto de la pág. 7-56 el panel real se ve apaisado, con unas 11 columnas de fusibles en 5 filas, así que las «filas» del dibujo corresponden a columnas físicas. No pude confirmar hacia qué lado queda la fila 1 en el auto. Confianza de la grilla: alta. Orientación física: baja.

Tipo: **mini** según [SMC](https://www.startmycar.com/kia/picanto/info/fusebox/2016); el manual solo dice «de cuchilla». Colores según el código común de los fusibles de cuchilla ([WP](https://en.wikipedia.org/wiki/Automotive_fuse)): 10 A rojo, 15 A azul, 20 A amarillo, 25 A transparente. El color es una deducción a partir del estándar; ninguna fuente de Kia lo dice.

| Fila / col. | Etiqueta (nombre en la tabla) | A | Qué protege | ¿Aplica a la SPORT? |
|---|---|---|---|---|
| 1 / 1 | Ampolleta 2 (ROOM2) | 10 | Relé de la luz de techo | sí |
| 2 / 1 | POWER OUTLET | 15 | Toma de 12 V | por confirmar (la ficha solo menciona el encendedor) |
| 3 / 1 | Encendedor (C/LIGHT) | 15 | Encendedor | sí ([CL16](http://web.archive.org/web/20161119180547/http://www.kia.cl:80/modelo/download/0003500012/Morning-Ficha-T%C3%A9cnica.pdf)) |
| 4 / 1 | ACC | 10 | BCM, radio, mando de espejos (contacto en ACC) | sí |
| 5 / 1 | Airbag IND (A/BAG IND) | 10 | Testigo de airbag | sí |
| 6 / 1 | Airbag (A/BAG) | 10 | Unidad de airbags y panel del aire | sí |
| 7 / 1 | Flechas (T/SIG) | 10 | Intermitentes: interruptor de balizas fuera de Europa | sí |
| 8 / 1 | IG1 2 (IG1_2) | 10 | BCM, aviso del cinturón; sensores de retroceso y TPMS si los trae | sí |
| 9 / 1 | Copo de nieve 1 (A/CON, ver nota) | 10 | Panel de control del aire | sí |
| 10 / 1 | Limpia trasero (R/WPR) | 15 | Limpiaparabrisas trasero | sí |
| 11 / 1 | Volante calefaccionado (HTD STRG) | 15 | Calefacción del volante | no |
| 1 / 2 | RR neblinero (R/FOG) | 10 | Relé del neblinero trasero | por confirmar |
| 2 / 2 | FRT neblinero (F/FOG) | 15 | Relé de neblineros delanteros | sí |
| 3 / 2 | Luz diurna (DRL) | 10 | Luces diurnas vía BCM | por confirmar (depende del tipo de foco) |
| 4 / 2 | STOP LAMP | 15 | Luces de freno, interruptor del pedal, conector de diagnóstico | sí |
| 5 / 2 | CLUSTER | 10 | Tablero de instrumentos, BCM, panel del aire | sí |
| 6 / 2 | IG1 1 (IGN1) | 10 | Interruptor de luz de freno, **alternador (G4LA)**, accesorios con contacto | sí |
| 7 / 2 | ABS | 10 | Módulo ABS (y ESC si lo trae) | sí |
| 8 / 2 | B/UP LAMP | 10 | Interruptor de marcha atrás | sí |
| 9 / 2 | E (PCU) | 10 | Inmovilizador y computador del motor | sí |
| 10 / 2 | LH foco (H/LP LH) | 10 | Foco izquierdo (el ícono parece de luz alta) | sí |
| 11 / 2 | IG2 2 (IG2_2) | 10 | BCM y panel del aire | sí |
| 1 / 3 | Triángulo (HAZARD) | 15 | Balizas: relé, intermitencia, interruptor | sí |
| 2 / 3 | P1 (PDM1) | 25 | Llave inteligente | no |
| 3 / 3 | Auto con techo (S/ROOF) | 15 | Motor del techo corredizo | sí |
| 4 / 3 | P2 (PDM/2) | 10 | Llave inteligente, botón de partida | no |
| 5–6 / 3–4 | **Bloque de memoria**: ROOM 1 (10 A) arriba, AUDIO (20 A) abajo | — | ROOM 1: luces interiores, tablero, BCM. AUDIO: radio (autos sin partida y parada automática) | sí |
| 8 / 3 | Volante 1 (MDPS) | 10 | Señal del módulo de la dirección eléctrica | sí |
| 9 / 3 | T (TCU) | 15 | Sensores de la caja automática y sensor de velocidad | por confirmar (caja manual) |
| 10 / 3 | IG2 1 (IGN2) | 10 | Techo corredizo, desempañador, presostato del aire, altura de focos, relé de alzavidrios | sí |
| 11 / 3 | Plumilla (F/WPR) | 25 | Limpiaparabrisas delantero | sí |
| 1 / 4 | Puerta con llave (DOOR LOCK) | 20 | Relés del cierre centralizado y del portalón | sí |
| 2 / 4 | SAFETY (SAFETY P/WDW) | 25 | Alzavidrios del conductor con antiaprisionamiento | por confirmar |
| 3 / 4 | Asiento calefaccionado (S/HTD) | 15 | Calefacción de asientos | no |
| 4 / 4 | BRAKE SWITCH | 10 | Interruptor del pedal de freno | sí |
| 8 / 4 | LH posición (TAIL LH) | 10 | Luces de posición izquierdas, patente, parachoques trasero, iluminación del tablero | sí |
| 9 / 4 | RH posición (TAIL RH) | 10 | Luces de posición derechas (la tabla repite «LH», parece errata) | sí |
| 10 / 4 | S1 (START) | 10 | Chapa, computador del motor, relé de partida | sí |
| 11 / 4 | RH foco (H/LP RH) | 10 | Foco derecho y testigo del tablero | sí |
| 2 / 5 | LH alzavidrios (P WDW LH) | 25 | Alzavidrios del lado izquierdo y botoneras | sí |
| 3 / 5 | RH alzavidrios (P WDW RH) | 25 | Alzavidrios del lado derecho y botoneras | sí |
| 4 / 5 | Espejo calefaccionado (HTD MIRR) | 10 | Calefacción de los espejos | sí |
| 10 / 5 | Copo de nieve 2 (sin nombre) | 10 | No descrito en la tabla | por confirmar |
| 11 / 5 | Aspas (BLOWER) | 10 | Mando y resistencia del ventilador del habitáculo | sí |

Puestos vacíos en el dibujo: fila 1 col. 5, filas 5 a 7 de la col. 5, la fila 7 de las cols. 3 y 4, y dos cuadrados pequeños a cada lado del bloque de memoria. No sé qué son esos cuadrados: pueden ser puestos sin uso o el alojamiento de los relés.

**Fusible de memoria.** El manual lo describe como un fusible que se tira hacia arriba antes de dejar el auto guardado mucho tiempo. Al sacarlo dejan de funcionar el aviso sonoro, la radio, el reloj y las luces interiores ([OM16, 7-56](https://ownersmanual.kia.com/full_webhelp/TA/2016/en_GB/manual/20150625053608182_91DFJXM5.pdf)). En la etiqueta, ROOM 1 y AUDIO están en un bloque aparte, en el centro, con marco propio, y la flecha de la foto de la pág. 7-56 apunta al centro del panel. Lo que corta coincide con lo que alimentan esos dos fusibles. **Deducción, confianza media:** el fusible de memoria es ese bloque.

**Relés del panel interior.** La tapa no muestra ninguno. La tabla del vano dice que el **relé de luces de posición** y el **relé de alzavidrios** están en la «I/P Junction Box», que es este panel. Confianza media.

**Pinza sacafusibles.** El manual dice que está en la **caja del vano**, no en el panel interior ([OM16, 7-55 y 7-57](https://ownersmanual.kia.com/full_webhelp/TA/2016/en_GB/manual/20150625053608182_91DFJXM5.pdf)). En la foto de la caja auxiliar se ve dentro de la tapa.

## 2. Caja del vano motor

Va junto a la batería, por fuera, contra el tapabarro izquierdo, como ya estaba en `ta.md`. Hay **dos variantes según el tipo de foco** ([OM16, 7-62 y 7-63](https://ownersmanual.kia.com/full_webhelp/TA/2016/en_GB/manual/20150625053608182_91DFJXM5.pdf)):

- **Foco normal** (etiqueta 91950-1Y423): todos los fusibles en la caja principal.
- **Proyector** (etiqueta 91950-1Y442): la caja principal tiene los cartuchos y el multifusible, y sus puestos de minifusible quedan vacíos. Los minifusibles van en una **caja auxiliar** (91940-1Y133) alimentada por el cartucho B+3 de 40 A, en el mismo sector del vano. La foto la muestra cerca del borde, junto al tapabarro.

**No sé qué tipo de foco trae la SPORT chilena:** la ficha de Kia Chile no lo dice. Por eso las entradas que dependen de eso quedan «por confirmar». Basta abrir el capó y ver si hay una caja chica adicional, o mirar el foco por dentro.

En la foto de la pág. 7-57 se ve la caja abierta, con la etiqueta «PCB BLOCK ASS'Y», número 91950-1Y300. Se distinguen cartuchos con ventana, minifusibles arriba a la derecha y el multifusible apernado con dos espárragos abajo a la izquierda. Los **relés no son enchufables a la vista**: van en el bloque de circuito impreso (PCB Fuse & Relay Box), bajo una cubierta. Confianza media, porque sale solo de la foto.

### 2.1 Multifusible y cartuchos (iguales en las dos variantes)

Colores: no encontré una fuente que fije el color de los cartuchos, así que no lo indico.

| Posición en la etiqueta | Etiqueta | A | Tipo | Qué protege | Aplica |
|---|---|---|---|---|---|
| Abajo a la izq., mitad superior | ALT | 125 | multifusible | Carga del alternador y alimentación del bloque | sí |
| Abajo a la izq., mitad inferior | Volante 1 (MDPS) | 80 | multifusible | Potencia de la dirección eléctrica | sí |
| Cartuchos izq., fila 4, derecha | B+1 | 50 | cartucho | Panel interior (fusibles de la cabina y relé de luces de posición) | sí |
| Cartuchos izq., fila 2, derecha | B+2 | 50 | cartucho | Panel interior (otro grupo de fusibles y relé de alzavidrios) | sí |
| Cartuchos izq., fila 3, derecha | B+3 | 40 | cartucho | Caja auxiliar (solo proyector; vacío en el tipo normal) | por confirmar |
| Cartuchos izq., fila 1, derecha | IG1 | 40 | cartucho | Chapa de encendido, circuito 1 | sí |
| Cartuchos izq., fila 4, izquierda | ABS 1 | 40 | cartucho | Módulo ABS | sí |
| Cartuchos izq., fila 3, izquierda | ABS 2 | 30 | cartucho | Módulo ABS, segundo circuito | sí |
| Cartuchos izq., fila 2, izquierda | RR HTD | 40 | cartucho | Relé del desempañador de la luneta | sí (confianza media) |
| Cartuchos centro, fila 1 (arriba) | Radiador con ventilador | 40 | cartucho | Relé del electroventilador | sí |
| Cartuchos centro, fila 2 | (vacío) | — | — | — | — |
| Cartuchos centro, fila 3 | Aspas | 40 | cartucho | Relé del ventilador del habitáculo | sí |
| Cartuchos centro, fila 4 | E1 | 30 | cartucho | Relé principal del motor y fusible de inyectores | sí |
| Cartuchos centro, fila 5 | IG2 | 40 | cartucho | Chapa, circuito 2, y relé de partida | sí |

### 2.2 Minifusibles

Las posiciones del tipo normal corresponden al bloque de la derecha de la etiqueta principal: 4 columnas por 5 filas, más dos fusibles sueltos a la izquierda. Las del tipo proyector corresponden a la caja auxiliar, con una fila superior de 10 puestos y una inferior de 7 alineada a la derecha. Colores como en el panel interior (deducción del estándar).

| Etiqueta | A | Foco normal | Proyector | Qué protege | Aplica |
|---|---|---|---|---|---|
| IND (luz alta) | 10 | suelto izq., abajo | no existe | Testigo de luz alta y relé de luz alta | por confirmar |
| FUEL PUMP 2 (FFV) / VACUUM PUMP | 20 en la etiqueta, 15 en la tabla | suelto izq., arriba | sup. 7 | Segunda bomba (flex) o bomba de vacío (1.0 automático europeo) | no |
| FUEL PUMP 1 | 15 | fila 5, col. 1 | sup. 5 | Relé de la bomba de bencina | sí |
| Luz alta (líneas rectas) | **20** normal / **10** proyector | fila 4, col. 1 | sup. 8 | Relé de luz alta | sí (el amperaje depende del tipo) |
| Luz baja (líneas inclinadas) | 20 | fila 3, col. 1 | sup. 3 | Relé de luz baja | sí |
| Bocina | 10 | fila 2, col. 1 | sup. 6 | Relé de la bocina y de la bocina de alarma | sí |
| Copo de nieve (A/C) | 10 | fila 1, col. 1 | sup. 2 | Relé del compresor del aire | sí |
| AMS | 10 | fila 1, col. 2 | inf. 3 | Según la tabla: computador del motor, motor del limpia delantero, palanca multifunción | sí (confianza media) |
| B/UP LAMP | 10 | fila 2, col. 2 | inf. 2 | Luces de marcha atrás, su interruptor, BCM, tablero | sí |
| E2 | 10 | fila 3, col. 2 | inf. 5 | Normal: caja automática o motor 1.0 (B3LA). Proyector: computador del motor y relé principal | no (normal) / por confirmar (proyector) |
| E3 | 10 | fila 4, col. 2 | inf. 1 | Computador del motor 1.0 (B3LA) | no |
| INJECTOR | 15 | fila 2, col. 3 | sup. 10 | Inyectores 1 a 4 | sí |
| IGN COIL | 20 | fila 3, col. 3 | sup. 9 | Bobinas y condensador | sí |
| LH foco | 10 | fila 1, col. 3 | inf. 4 | Foco izquierdo (luz baja o proyector) | sí |
| RH foco | 10 | fila 1, col. 4 | inf. 6 | Foco derecho (luz baja o proyector) | sí |
| S1 | 10 | fila 3, col. 4 | inf. 7 | Sensores de levas, sondas lambda, purga del cánister, válvulas CVVT, relés del aire, ventilador y partida | sí |

Puestos vacíos: en el tipo normal, fila 2 col. 4, fila 4 cols. 3 y 4 y fila 5 cols. 2 a 4. En la caja auxiliar, los puestos 1 y 4 de arriba.

### 2.3 Relés (bloque integrado de la caja del vano)

La tabla del manual los nombra como parte de la «PCB Fuse & Relay Box», pero no da su posición. Confianza alta en que existen. Su posición física no se pudo confirmar.

| Relé | Función | Aplica |
|---|---|---|
| Partida (Start) | Activa el motor de partida | sí |
| Principal del motor (Engine Control) | Corriente para computador, inyectores y bobinas | sí |
| Bomba de bencina 1 | Bomba del estanque | sí |
| Bomba de bencina 2 | Flex o bomba de vacío | no |
| Electroventilador (Cooling Fan) | Ventilador del radiador; la tabla nombra uno solo | sí |
| Ventilador del habitáculo (Blower) | Calefacción y aire | sí |
| Aire acondicionado (A/C) | Embrague del compresor | sí |
| Luz alta (HI) | Luz alta | sí |
| Luz baja (LO) | Luz baja | sí |
| Bocina (Horn) | Bocina | sí |
| Bocina de alarma (Burglar Alarm Horn) | Alarma | por confirmar (la SPORT trae apertura remota) |
| HAC y ESS | Partida en pendiente y señal de frenado de emergencia | no (solo con ESC) |

**Relés que la tabla nombra sin decir en qué caja van.** No entraron al JSON porque no se sabe su caja: desempañador trasero, cierre y apertura de puertas, apertura del portalón, balizas o intermitencia, neblineros delantero y trasero, luz de freno, luz de techo, y el relé ESCL (bloqueo de la columna, solo con llave inteligente, así que no aplica). Los relés «ABS/ESC Control Relay» son internos del módulo ABS.

## 3. Fusible del borne de la batería

El manual muestra la tapa del borne positivo en dos versiones. El **tipo A** lleva la etiqueta 91970-1Y000 y el **tipo B**, la 91970-1P021 o 1P022. Las dos indican un fusible **«AMS 10A»** ([OM16, 7-57 y 7-64](https://ownersmanual.kia.com/full_webhelp/TA/2016/en_GB/manual/20150625053608182_91DFJXM5.pdf)). En la foto de la pág. 7-57 se ve como un fusible pequeño con el número 10 encima. AMS es el sistema de gestión del alternador, que usa un sensor de batería. El manual lo cuenta como el cuarto tipo de fusible, el «battery fuse terminal».

- No sé si el auto chileno trae este fusible: es común en Europa y la edición general (en_RG) lo trae igual. Queda por confirmar, con confianza media.
- En el JSON lo marqué como `cartucho`, a falta de un tipo mejor. La forma exacta no está confirmada.
- El **multifusible** (125 A y 80 A) va en la caja del vano, no en el borne.

## 4. Diferencias entre fuentes, mercados y años

- **en_GB 2016, en_GB 2017 y en_RG 2016:** el texto de la sección de fusibles es igual palabra por palabra en los tres, salvo la ortografía. Las etiquetas también coinciden (91941-1Y646, 91950-1Y423, 91950-1Y442, 91940-1Y133). Las fotos de en_RG son de volante a la derecha.
- **TA 2014, antes del facelift ([RG14](https://ownersmanual.kia.com/full_pdf/TA/2014/en_RG)) frente al facelift 2016:**
  - El panel interior tenía un **IGN COIL de 15 A**. En el facelift las bobinas pasan a la caja del vano (20 A).
  - **F/FOG** era de 10 A y pasa a 15 A.
  - Los nombres de llave inteligente eran PDM2 y PDM3, en vez de PDM/2 e IG2_2.
  - **No había BRAKE SWITCH, IG1_2 ni IG2_2.**
  - IGN2 incluía el BCM.
  - En la caja del vano, la tabla de 2014 trae el IGN COIL de 20 A al final y nombra «ESP» en vez de «ESC». Los cartuchos y el multifusible son iguales.
  - [AG](https://www.autogenius.info/kia-picanto-mk2-from-2011-fuse-box-diagram/) coincide con 2014.
- **Errores en terceros:** [SMC](https://www.startmycar.com/kia/picanto/info/fusebox/2016) asigna mal varios cartuchos del vano. Pone partida en 30 A, principal del motor en 40 A y electroventilador en un mini de 15 A, cuando el manual dice IG2 40 A, E1 30 A y ventilador 40 A. Además omite el ventilador del habitáculo. [AG](https://www.autogenius.info/kia-picanto-mk2-from-2011-fuse-box-diagram/) pone «4 A» al electroventilador, otra errata. Los dos reproducen el mismo manual, así que no son fuentes independientes.
- **Inconsistencias del propio manual:**
  - FUEL PUMP 2 dice 20 A en las etiquetas y 15 A en las tablas.
  - TAIL RH repite componentes «LH».
  - La etiqueta interior tiene dos copos de nieve y la tabla un solo A/CON. No se sabe cuál de los dos es; asigné A/CON al «1» con confianza baja.
  - AMS de la caja del vano se describe como «computador del motor, motor del limpia y palanca multifunción», lo que no calza con el nombre.
- **Por mercado:** T/SIG alimenta el interruptor de balizas fuera de Europa y la palanca multifunción en Europa. En Chile vale la primera.

## 5. Qué de lo modelado hoy no coincide

1. **Multifusible en el borne positivo** (`electrical.battery_terminals`: partes internas `multifuse`, `multifuse_win`, `mf_stud`, `busbar`; y las descripciones en `research/parts.json` y `data/knowledge/electrical.json`). Es un esquema del JA. En el TA el multifusible ALT 125 A + MDPS 80 A va **dentro de la caja del vano**. En la tapa del borne solo hay, a lo más, un fusible AMS de 10 A.
2. **Panel interior** (`model/parts/electrical.py`, `_interior_fuse_panel`):
   - Hoy tiene 3 filas de 10 fusibles (30), 2 relés, un interruptor de memoria y una pinza.
   - El TA tiene **45 minifusibles** en una grilla de 5 × 11, con el **bloque de memoria al centro** (ROOM 1 + AUDIO).
   - No hay relés visibles en la tapa.
   - La **pinza** va en la caja del vano, no aquí.
   - En `data/subpiezas_nombres.json`, «Interruptor de fusible de memoria» debería ser «Fusible de memoria», porque en el TA es un bloque que se tira y no un interruptor.
3. **Caja del vano** (`_engine_fuse_box`): la forma general sirve. La descripción de `parts.json` habla de «fusibles principales, multifusible y relés» y omite los relés del **ventilador del habitáculo** y del **desempañador**. Los relés van integrados en el bloque PCB, no enchufados. Con focos de proyector falta la **caja auxiliar**.
4. **`cooling.fan`** dice «fusible 30A». En el TA el fusible del electroventilador es de **40 A**. El de 30 A es el E1, del relé principal del motor.
5. Coinciden con el TA: alternador 125 A, MDPS 80 A y limpiaparabrisas delantero 25 A. Las piezas de motor que citaban nombres de fusibles del JA («Oil Control Valve IN/EX», «Injector #1-#4», «Ignition Coil #1/#2/#3/#4») tienen su equivalente en el TA: S1, INJECTOR e IGN COIL.

## 6. Pendiente de confirmar en el auto

- Tipo de foco (normal o proyector) y si existe la caja auxiliar.
- Si la tapa del borne positivo lleva el fusible AMS.
- Qué hay en el segundo copo de nieve y en los dos cuadrados junto al bloque de memoria.
- Si están presentes POWER OUTLET, R/FOG, DRL, SAFETY P/WDW y TCU.
- Orientación física de la grilla interior: qué fila del dibujo queda arriba.
- Dónde van los relés de balizas, neblineros, cierre centralizado y desempañador.
