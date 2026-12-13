# Kia Morning TA (Picanto 2.ª generación) facelift: lo que cambia respecto del JA

Investigación del 2026-12-10. El auto es un **Kia Morning TA facelift**, versión chilena **"MORNING EX 1.2L 5MT SPORT"**, año-modelo 2017, motor Kappa 1.25 MPI (G4LA), caja manual de 5, volante a la izquierda, 5 puertas, fabricado en Corea. Hasta hoy el modelo se hizo como JA (3.ª generación, 2017+); este documento reúne lo que hay que cambiar.

Coordenadas en metros con el sistema de `model/layout.py`: x hacia atrás desde el parachoques delantero, y desde el costado izquierdo (conductor) hacia el derecho, z desde el suelo. "Izquierda" y "derecha" son las del auto. En las figuras y fotos tomadas de frente, la izquierda del auto queda a la derecha de la imagen.

Confianza:
- **alta**: fuente primaria del TA (manual del propietario TA, ficha técnica de Kia Chile de la época).
- **media**: fuente secundaria del TA, o fuente primaria del JA para algo que no cambia con la generación (mismo motor G4LA).
- **baja**: inferencia, catálogos de repuestos de terceros o fotos sin rótulo.

## Fuentes principales

| Sigla | Fuente | Qué aporta |
|---|---|---|
| **OM-TA** | [Manual del propietario Kia Morning TA, edición Europa 2016 (MY16)](https://ownersmanual.kia.com/full_webhelp/TA/2016/en_GB/index.html). El visor carga un PDF por capítulo: [cap. 2](https://ownersmanual.kia.com/full_webhelp/TA/2016/en_GB/manual/20150204023454368_32K3Q22L.pdf), [cap. 4](https://ownersmanual.kia.com/full_webhelp/TA/2016/en_GB/manual/20150204023756558_B6XBRSGE.pdf), [cap. 7](https://ownersmanual.kia.com/full_webhelp/TA/2016/en_GB/manual/20150625053608182_91DFJXM5.pdf), [cap. 8](https://ownersmanual.kia.com/full_webhelp/TA/2016/en_GB/manual/20150204024202590_KCV65VQ1.pdf) | Dimensiones, trochas por medida de neumático, presiones (las mismas de la etiqueta del auto), ampolletas, lubricantes, pauta, figura del vano motor 1.25 con volante a la izquierda. El metadato interno dice "MORNING TA 유럽일반 16MY" (Europa general). No hay edición latinoamericana en línea. |
| **CL-2015** | Ficha técnica Kia Chile, Morning, diciembre 2015, guardada en el [Internet Archive](http://web.archive.org/web/20151231100634/http://www.kia.cl:80/modelo/download/0003500012/Morning-ficha-t%C3%A9cnica.pdf) | Equipamiento de la **EX 1.2L 5MT SPORT** columna por columna |
| **CL-2016** | Ficha técnica Kia Chile, Morning, enero y abril 2016, en el [Internet Archive](http://web.archive.org/web/20161119180547/http://www.kia.cl:80/modelo/download/0003500012/Morning-Ficha-T%C3%A9cnica.pdf) | Ídem, con las versiones Non Stop |
| **KIA.CL** | Páginas del modelo en kia.cl guardadas en el Internet Archive: [2015 ("Kia Morning 2016")](http://web.archive.org/web/2015/http://www.kia.cl/modelo/morning) y [2016 ("Kia Morning 2017")](http://web.archive.org/web/2016/http://www.kia.cl/modelo/morning) | Ficha resumida de la "MORNING EX 1.2L 5MT SPORT" y precios |

Figuras clave: `research/ref_ta/manual_TA_engine_compartment.png` (OM-TA cap. 2, pág. 2-4, figuras OTA010004L/03L/05L; la de arriba a la izquierda es la "1.25 Gasoline") y `research/ref_ta/manual_TA_air_cleaner.png` (OM-TA 7-33).

Otra fuente primaria: el [catálogo Kia TA PE (facelift), Líbano, abril 2015](https://www.kia.com/content/dam/kwcms/lb/en/pdf/TA-PE-GE-LHD-low.pdf), con los voladizos.

## 1. Dimensiones (TA 5 puertas facelift)

| Dato | Valor | Fuente | Confianza |
|---|---|---|---|
| Largo | **3.595 mm** (igual al JA) | OM-TA 8-2; CL-2015 | alta |
| Ancho | **1.595 mm** (igual al JA) | OM-TA 8-2; CL-2015 | alta |
| Alto | **1.490 mm** fuera de Europa (1.480 en Europa). El JA chileno mide 1.495 | OM-TA 8-2; CL-2015 y CL-2016 dicen 1.490 | alta |
| Distancia entre ejes | **2.385 mm** (JA: 2.400) | OM-TA 8-2; CL-2015 | alta |
| Trocha delantera | 1.421 mm (155/70R13), **1.415 mm (165/60R14)**, 1.409 mm (175/50R15) | OM-TA 8-2 | alta |
| Trocha trasera | 1.424 mm (155/70R13), **1.418 mm (165/60R14)**, 1.412 mm (175/50R15) | OM-TA 8-2 | alta |
| Voladizos delantero / trasero | **700 / 510 mm** (las cifras 675/520 que circulan son del JA) | [Catálogo Kia TA PE](https://www.kia.com/content/dam/kwcms/lb/en/pdf/TA-PE-GE-LHD-low.pdf); medido en foto (§1.1) | alta |
| Despeje | 152 mm mínimo ([catálogo Kia TA PE](https://www.kia.com/content/dam/kwcms/lb/en/pdf/TA-PE-GE-LHD-low.pdf)); 142 mm ([CarExpert, Picanto Si 2017](https://www.carexpert.com.au/kia/picanto/2017/si/exterior-and-dimensions)); 152 mm ([auto-data, Morning II facelift 1.2](https://www.auto-data.net/en/kia-morning-ii-facelift-2015-1.2-86hp-57611)) | terceros | media-baja |
| Peso en orden de marcha | 940 kg (auto-data, 1.2 MT); 994 kg (CarExpert, 1.2 AT australiano). Peso bruto vehicular **1.430 kg** | CL-2015 para el PBV; terceros para la tara | alta (PBV); baja (tara) |
| Estanque | **35 L** | OM-TA 8-4; CL-2015 | alta |
| Maletero | **200 L** (JA: 255 L) | OM-TA 8-4; CL-2015 | alta |
| Neumático de serie en Chile | **165/60 R14** en todas las versiones 1.2 de 2015-2016 | CL-2015, CL-2016 | alta |

### 1.1 Voladizos

El [catálogo oficial del facelift, Kia TA PE, Líbano, abril 2015 (PDF)](https://www.kia.com/content/dam/kwcms/lb/en/pdf/TA-PE-GE-LHD-low.pdf) da **voladizo delantero 700 mm y trasero 510 mm**, con largo 3.595, alto 1.490, entre ejes 2.385, trochas 1.409/1.412 (con 175/50R15) y despeje mínimo 152 mm. Confianza **alta**.

Lo comprobé midiendo sobre `ref_ta/lateral_der_prefacelift.jpg`: entre los extremos de los parachoques y los centros de rueda la proporción del voladizo delantero es 275/(275+200) px = 0,58, es decir, 0,58 × 1.210 = 700 mm. Coincide.

En el JA el modelo usa 676 mm adelante y 519 mm atrás: **el eje delantero del TA queda 24 mm más atrás** y el trasero 9 mm más atrás.

### 1.2 Layout propuesto

| Constante | JA (actual) | TA (propuesto) | Base |
|---|---|---|---|
| `L` | 3.595 | **3.595** | OM-TA |
| `W` | 1.595 | **1.595** | OM-TA |
| `H` | 1.495 | **1.490** | OM-TA "except Europe", CL-2015 |
| `FRONT_AXLE_X` | 0.676 | **0.700** | voladizo delantero del catálogo Kia TA PE |
| `REAR_AXLE_X` | 3.076 | **3.085** | 0,700 + 2,385; deja 0,510 de voladizo trasero |
| `TRACK` | 1.40 | **1.416** | promedio de 1.415 (del.) y 1.418 (tras.) con 165/60R14 |
| `TIRE_R` | 0.2915 | **0.277** | 165/60R14: 177,8 + 0,60 × 165 = 276,8 mm |

`WHEEL_Y_LEFT` y `WHEEL_Y_RIGHT` se derivan solos (0,0895 y 1,5055). La rueda queda a 0,0895 m del costado: más afuera que en el JA (0,0975), así que los pasos de rueda deben quedar al ras de la carrocería.

## 2. Ruedas, frenos y repuesto de la EX Sport chilena

| Dato | Valor | Fuente | Confianza |
|---|---|---|---|
| Neumático | **165/60 R14 75H** | CL-2015 ("Neumáticos 165/60 R14", todas las versiones); OM-TA 8-3 | alta |
| Llanta | **Aleación de 14"**, solo en la Sport (las demás EX 1.2 de 2015 tenían acero con tapa). Ancho **5.0J × 14** según el manual para esa medida | CL-2015 ("Llantas de aleación aro 14''": solo SPORT); OM-TA 8-3 | alta |
| Presiones | 2,3 bar (33 psi, 230 kPa) adelante y atrás con carga normal; 2,5 bar (36 psi, 250 kPa) con carga máxima. Coincide con la etiqueta del pilar del auto | OM-TA 8-3 | alta |
| Torque de tuercas | 9–11 kgf·m (88–107 N·m). El JA pide 11–13 kgf·m | OM-TA 8-3 | alta |
| Repuesto | **Temporal T105/70 D14 en llanta 4T × 14**, 4,2 bar (60 psi), máx. 80 km/h. Diámetro ≈ 503 mm. El manual también contempla un kit de reparación (TMK) "si equipa". Ninguna fuente chilena dice cuál trae la Sport | OM-TA 8-3 y cap. 6 | alta para la medida; baja para que el auto chileno traiga rueda y no kit |
| Freno delantero | Disco ventilado | auto-data; manual ("Inspect disc brakes and pads") | media |
| Freno trasero | **Probablemente tambor** (≈180 mm interior según catálogos). El TA 1.25 existió con tambor o con disco según mercado (Australia: disco desde 2016). El manual dice "Rear drum brakes (if equipped)". En Chile se venden kits de tambor "Kia Morning 2012-2017". Ninguna ficha chilena lo especifica | [auto-data](https://www.auto-data.net/en/kia-morning-ii-facelift-2015-1.2-86hp-57611) ("Rear brakes: Drum"); [BMF](https://www.bmf.uk.com/kia-picanto-1.0-petrol-2013/product/drum-br-drums/brake-drum/DRM9223); [Ripley](https://simple.ripley.cl/kit-tambor-freno-kia-morning-2012-2017-mpm10003304118); OM-TA cap. 5 | media-baja: **mirar por los rayos de la llanta trasera antes de modelar** |
| ABS | **ABS + EBD de serie en la Sport** (en 2015-2016 solo la Sport y la automática lo tenían) | CL-2015, CL-2016 | alta |

## 3. Equipamiento de la EX 1.2L 5MT SPORT chilena (2015–2017)

Fuente: CL-2015 (diciembre 2015) y CL-2016 (enero 2016), columna "EX 1.2L 5MT SPORT", y el resumen de KIA.CL. Confianza **alta** salvo indicación.

| Equipo | ¿Trae? | Nota |
|---|---|---|
| Airbags | **2 frontales** | Sin laterales ni de cortina; sin airbag de rodilla |
| ABS | **Sí, ABS + EBD** | Sin ESC (no aparece en ninguna ficha chilena) |
| Techo corredizo | **Sí, "Sunroof delantero"** eléctrico (desliza e inclina; mando en la consola del techo junto a las luces de lectura, OM-TA 4-31) | Exclusivo de la Sport |
| Neblineros delanteros | **Sí** | Todas las EX 1.2 |
| Luces diurnas LED | **No consta**: la ficha no las menciona. El manual tiene un faro "Tipo A" con posición + DRL LED y un "Tipo B" con ampolleta | baja: mirar el foco |
| Espejos | Color carrocería, eléctricos, calefaccionados, **abatibles eléctricamente y con intermitente** | |
| Manillas exteriores | **Cromadas** | |
| Sensor de retroceso | **No consta** en la ficha (el manual lo trae "if equipped") | media: quitarlo del modelo salvo que se vea en el parachoques |
| Cámara de retroceso | No | |
| Radio original | Radio **CD-MP3-AUX-USB-iPod con Bluetooth**, mandos al volante. El auto tiene una **Pioneer 2-DIN no original** | |
| Aire | **Aire acondicionado manual** (no climatizador). Refrigerante R-134a | OM-TA cap. 4 |
| Acceso | "Keyless y llave": control remoto de apertura, encendido con llave (no smart key) | |
| Interior | **Interior deportivo rojo**, **pedales de aluminio**, volante y palanca de cuero | |
| Otros | Cierre centralizado, alzavidrios en las 4 puertas, computador a bordo, limpiaparabrisas trasero, asientos traseros 60/40, inmovilizador, ISOFIX | |

## 4. Vano motor del TA 1.25 con volante a la izquierda

Figura de referencia: OM-TA pág. 2-4, "1.25 Gasoline" (OTA010004L), guardada como `research/ref_ta/manual_TA_engine_compartment.png`. Ítems: 1 refrigerante, 2 tapa del radiador, 3 líquido de frenos, 4 filtro de aire, 5 varilla, 6 tapa de aceite, 7 lavaparabrisas, 8 fusibles, 9 y 10 bornes de batería, 11 varilla de ATF (solo automática).

Fotos: `research/ref_vano/commons_2012_Picanto_TA_125.jpg` (TA 1.25, tomada desde adelante a la derecha) y `commons_2016_Morning_TA_kappa.jpg`. **Ojo:** la segunda dice "KAPPA DOHC 12V": es el **1.0 de 3 cilindros**, no sirve para el motor; sí para la carrocería del vano.

**El motor es el mismo G4LA** (1.248 cc, 4 cilindros, D-CVVT: el manual TA lista "Oil Control Valve #1/#2" y "Camshaft Position Sensor #1/#2" para el G4LA, OM-TA 7-66). Por eso valen las correcciones del JA que dependen del motor: admisión delante y escape detrás, cuerpo de aceleración delante a la izquierda, alternador y compresor delante a la derecha, varilla delante, OCV, termostato en la entrada de agua, filtro de aceite delante. Lo que cambia es lo que depende de la carrocería.

| Pieza | TA 1.25 con volante a la izquierda | ¿Igual que la corrección JA? | Fuente | Confianza |
|---|---|---|---|---|
| **Caja del filtro de aire** | **Al costado izquierdo del motor, entre el motor y la batería**, alta y angosta, sobre la caja de cambios, delante del depósito de frenos. Tapa con clips arriba. Su salida (manguera corrugada con abrazadera) baja hacia adelante al cuerpo de aceleración | **No.** En el JA va encima del motor | OM-TA 2-4 ítem 4 y 7-33 (fotos OTA070010L a OTA070013L); foto TA 1.25 | alta |
| **Ducto de toma de aire** | Una pieza grande y nervada **sobre la tapa de válvulas**, de punta a punta del motor: recibe aire por el extremo derecho y entra por el costado superior de la caja del filtro (tubo redondo). Ocupa el lugar que en el modelo tiene hoy la caja del filtro del JA | **No** (en el JA el aire entra por una manguera desde el frente derecho) | OM-TA 2-4; foto TA 1.25 | media (por dónde toma aire exactamente: baja) |
| Batería | Lado izquierdo, **más hacia el guardabarros que en el JA** (entre la caja del filtro y la caja de fusibles), con el borne + adelante hacia adentro (tapa roja) | Lado sí; posición transversal no | OM-TA 2-4 ítems 9 y 10 | alta |
| Caja de fusibles del vano | **Por fuera de la batería, contra el guardabarros izquierdo**, a media profundidad (al costado de la mitad trasera de la batería). "In the engine compartment near the battery" | Casi igual que la corrección JA (por fuera de la batería), algo más atrás | OM-TA 2-4 ítem 8; 7-54 | alta |
| **Depósito de refrigerante** | **Al frente, al centro-derecha**, entre el radiador y el múltiple de admisión, bajo; la tapa queda justo detrás del travesaño superior | **No.** En el JA va a la derecha junto a la torre | OM-TA 2-4 ítem 1; foto 1.0 (`commons_2016_Morning_TA_kappa.jpg`, tapa "COOLANT") | alta |
| Tapa del radiador | Adelante a la izquierda, sobre el travesaño | Igual | OM-TA 2-4 ítem 2 | alta |
| Depósito de frenos | Cortafuego izquierdo, sobre la bomba | Igual | OM-TA 2-4 ítem 3 | alta |
| Lavaparabrisas | Boca en la esquina delantera derecha | Igual | OM-TA 2-4 ítem 7 | alta |
| Varilla de aceite | Delante del motor, mitad derecha, manija amarilla | Igual | OM-TA 2-4 ítem 5; foto TA 1.25 | alta |
| Tapa de aceite | Tapa de válvulas, extremo derecho, delante del ducto nervado | Igual | OM-TA 2-4 ítem 6 | alta |
| Cuerpo de aceleración | Cara delantera, extremo izquierdo del plenum, recibe la manguera desde la caja del filtro | Igual | OM-TA 2-4; OM-TA 7-33 | alta |
| ECM | **Sin fuente TA.** El manual cita "ECM" solo en la tabla de fusibles. Lo más probable es que siga detrás de la batería, junto al cortafuego izquierdo | Probablemente igual | inferencia | baja |
| Módulo ABS (HECU) | **Sin fuente TA.** En el JA va detrás del motor a la derecha, bajo la caja del filtro; en el TA la caja del filtro ya no está ahí, así que el HECU quedaría a la vista detrás del ducto nervado | Probablemente igual | inferencia | baja |
| Alternador, compresor, motor de partida | Cara delantera: alternador arriba a la derecha (se ve en la figura, bajo el ítem 5), compresor abajo a la derecha, partida bajo el extremo izquierdo de la admisión | Igual (motor idéntico) | OM-TA 2-4; taller JA | media |
| Termostato | Entrada de agua, cara delantera, extremo derecho | Igual (motor idéntico) | taller JA | media |
| Filtro de aceite | Cara delantera del bloque, abajo, hacia el centro | Igual (motor idéntico) | taller JA | media |
| Canister | **Sin fuente TA.** En el JA va sobre el estanque | Probablemente igual | inferencia | baja |
| Cable de embrague | **Sí, cable** (despiece 41510-1Y000 / 41510-1Y900 "Cable assy-clutch", TA con G3LA y G4LA). Sin bomba ni bombín | Igual que la corrección JA | [winparts](https://www.winparts.co.uk/drivetrain-suspension/clutches/clutch-cable/c707/clutch-cable/p1623859.html), [eBay](https://www.ebay.co.uk/itm/198296538331) | media |
| Filtro de combustible | "Maintenance free" pero con cambio a 60.000 km "Except Europe" | Igual que JA (en el estanque) | OM-TA 7-8, 7-12 | media |

## 5. Diseño exterior del TA facelift (2015–2017)

Fotos en `research/ref_ta/` (origen y licencia en su README). Las coreanas son de mercado local; lo que dice la ficha chilena manda sobre ellas.

| Elemento | Cómo es en el TA facelift | Fuente | Confianza |
|---|---|---|---|
| Parrilla | "Tiger nose" angosta y baja entre los focos, con marco cromado y el borde inferior cromado; malla de óvalos negros; logo KIA ovalado al centro. Bajo ella, en el parachoques, una **toma grande trapezoidal** con la misma malla arriba y la patente delantera al medio | `frontal_facelift.jpg`; [Racing5 2015](https://www.racing5.cl/lanzamiento-kia-le-inyecta-vida-al-morning-para-el-2015/) ("parrilla más ancha, paragolpes nuevos") | alta |
| Focos delanteros | Grandes, en forma de gota que sube hacia el capó y se mete en la aleta; el borde interior baja hasta la parrilla. Por dentro: intermitente (1), faro alto/bajo H4 (2) y luz de posición (3). El "Tipo A" trae proyector y un anillo LED de posición + DRL; el "Tipo B" es reflector con ampolleta | OM-TA 7-69 (figuras OTA075025K y OTA075042K); `frontal_facelift.jpg` | alta para la forma; baja para qué tipo lleva la Sport chilena |
| Neblineros | **Redondos, con aro cromado, dentro de un marco vertical negro** a cada lado de la toma inferior. En las versiones sin neblinero el marco lleva un reflector | `frontal_facelift.jpg`, `34_delantero_izq_facelift.jpg`, `34_delantero_der_facelift.jpg`; OM-TA 7-69 ítem 4 | alta |
| Manillas | **De tirador** (horizontales, se toman desde abajo), **cromadas** en la Sport | CL-2015; `34_delantero_der_facelift.jpg` | alta |
| Espejos | Color carrocería, con **intermitente LED en el borde inferior** de la carcasa | CL-2015 ("con señalizador"); `34_delantero_izq_facelift.jpg`; [catálogo TA PE](https://www.kia.com/content/dam/kwcms/lb/en/pdf/TA-PE-GE-LHD-low.pdf) ("LED side repeaters sculpted into the side mirrors") | alta |
| Tapa de combustible | **Aleta trasera izquierda**, redonda, entre la puerta trasera y el foco, bajo la línea de cintura, sobre el paso de rueda; medida en `lateral_izq_facelift_2016_corea.jpg`: centro en x ≈ 3,25, z ≈ 0,75, Ø ≈ 0,17 m. Palanca de apertura en el piso, a la izquierda del asiento del conductor | `lateral_izq_facelift_2016_corea.jpg`, `34_trasero_izq_facelift_tapa_combustible.jpg`; el lado derecho no la tiene (`34_trasero_der_facelift.jpg`); OM-TA 4-28 | alta para el lado; media para la posición |
| Antena | **Varilla desmontable en el techo, atrás**, al centro, justo delante del alerón | `detalle_focos_traseros_facelift.jpg`; OM-TA cap. 4 ("roof antenna... removable type") | alta |
| Tercera luz de freno | Franja roja horizontal **bajo el alerón del techo**, sobre el vidrio del portalón (no dentro del vidrio) | `detalle_focos_traseros_facelift.jpg`; catálogo TA PE ("located under the rear spoiler") | alta |
| Alerón | Alerón de techo color carrocería que sobresale sobre el vidrio trasero | `detalle_focos_traseros_facelift.jpg` | alta |
| Focos traseros | **Verticales, tipo bumerán**, en las esquinas de la carrocería, abrazando el portalón: más anchos arriba (con la zona ámbar del intermitente, arriba y hacia adentro) y angostos abajo. Algunas versiones traen LED (catálogo TA PE: "LED rear lamps") | `detalle_focos_traseros_facelift.jpg`, `trasera_facelift.jpg` | alta para la forma; baja para si la Sport chilena es LED |
| Luces del parachoques trasero | Dos lámparas verticales en molduras negras en las esquinas bajas del parachoques: roja arriba (reflector o neblinero) y transparente abajo (retroceso) | `detalle_focos_traseros_facelift.jpg` | media |
| Portalón | Vidrio grande casi plano con desempañador; limpiaparabrisas trasero con el eje abajo al centro-derecha; logo KIA en una moldura cromada con la **manilla de apertura integrada debajo**; patente trasera en el **parachoques**, no en el portalón | `detalle_focos_traseros_facelift.jpg` | alta |
| Salida de escape | **Oculta** bajo el faldón negro del parachoques trasero en las versiones normales; el silenciador va atravesado. En la versión deportiva pre-facelift con escape doble, las salidas van a la **izquierda**. Para la Sport chilena, lo más probable es salida simple oculta, al lado izquierdo | `trasera_facelift.jpg`, `detalle_escape_doble_prefacelift.jpg` | baja para el lado |
| Techo corredizo | De serie en la Sport ("Sunroof delantero"): panel de vidrio sobre los asientos delanteros. Ninguna foto de Commons lo muestra | CL-2015; OM-TA 4-31 | alta (existencia); baja (tamaño) |
| Llanta | Aleación 14" de 5 rayos dobles (el mismo diseño en el pre-facelift y en el facelift coreano de 2016) | `detalle_llanta_14_prefacelift.jpg`, `lateral_izq_facelift_2016_corea.jpg` | media (no hay foto del diseño chileno) |

Plano de 4 vistas: no hay ninguno con licencia libre. Los de pago están anotados en `ref_ta/README.md`. Para calcar el perfil, la mejor foto es `lateral_der_prefacelift.jpg` (casi perpendicular; la carrocería y el perfil son los mismos en el facelift, que solo cambió parachoques, parrilla y focos).

## 6. Datos de servicio según el manual TA

| Dato | TA (OM-TA) | JA (lo que había en `specs.md`) |
|---|---|---|
| Faro | **H4 55/60 W** (ampolleta); H7 55 W en el faro de proyector "if equipped" | H4 / HB3 |
| Intermitente delantero | PY21W | igual |
| Posición delantera | W5W (o LED en el faro Tipo A) | igual |
| Repetidor lateral (espejo) | WY5W o LED | igual |
| Neblinero delantero | **GE881 27 W o 51 W** (H27W/1, base 881) | HB4 51 W |
| Diurna (DRL) | P21W (ampolleta) o LED | P21W o LED |
| Freno y cola | P21/5W (o LED) | igual |
| Intermitente trasero | **P21W** (ámbar en el foco) | PY21W |
| Retroceso | W16W | igual |
| Neblinero trasero | P21W "if equipped" | igual |
| Tercera luz de freno | W5W (o LED) | 4× W5W |
| Patente | W5W | igual |
| Mapa / plafón / maletero | W10W / festoon 8 W / festoon 5 W | igual |
| Aceite de motor 1.25 | **3,5 L** (cambio con filtro). Recomendado **SAE 5W-20, API SM / ILSAC GF-4**; la tabla también admite 5W-30, 10W-30, 15W-40 y 20W-50 según temperatura. Kia Chile (libreta 2020) usa **Shell Helix HX7 SN 10W-40** para sus motores a gasolina | 3,5 L; 5W-20 ACEA A5/B5 (manual JA 2024) |
| Consumo de aceite admitido | hasta 1 L / 1.500 km (normal) | — |
| Aceite de caja manual | **1,9 L, API GL-4, SAE 75W/85** | 1,3–1,4 L, 70W GL-4 |
| Refrigerante | **5,1 L**, etilenglicol para radiador de aluminio | 5,5 L, base fosfato |
| Líquido de frenos/embrague | **0,7–0,8 L, DOT-3 o DOT-4** | 0,40–0,44 L DOT-4 |
| Gas de A/C | **R-134a** ("Kia Air Conditioning Systems are filled with environmentally friendly R-134a", OM-TA cap. 4). Carga en gramos: **no está en el manual TA**; ver etiqueta bajo el capó | 400 ± 25 g |
| Bujías | Cambio a **160.000 km / 120 meses** (sin plomo). Número de parte: sin fuente Kia; catálogos dan NGK **LKR6D-10E** (OE 18843-10062) o **SILKR6C10E** (OE 18844-10060) para el TA 1.25 | 150.000 km |
| Batería | **Sin fuente Kia.** Catálogos: 60 Ah para el 1.2 TA europeo con ISG; 40 Ah (Varta A13) para versiones sin ISG. Mirar la etiqueta | 40 Ah (catálogo) |
| Plumillas | Delanteras **550 mm (conductor) y 400 mm (copiloto)**, gancho. Trasera: sin dato firme (≈300–310 mm según un aviso) | 600 / 340 mm |
| Torque de tuercas | 9–11 kgf·m | 11–13 kgf·m |

Fuentes: OM-TA 8-2 a 8-6, 7-68 a 7-70; plumillas: [parts360 Bosch, Picanto TA](https://www.parts360.com.au/bosch-wiper-blade-set-for-kia-picanto-ta-5-2011-20) (550/400 mm) y [wiperblades.co.uk](https://www.wiperblades.co.uk/kia-picanto-windscreen-wiper-blades) (22"/16"); bujías: [winparts LKR6D-10E](https://www.winparts.co.uk/engine-parts-accessories/ignition/spark-plugs/c53/spark-plug-lkr6d-10e-ngk/p471047.html), [eBay SILKR6C10E](https://www.ebay.co.uk/itm/166360898106); batería: [cararac](https://cararac.com/batteries/kia/picanto.html), [baterias.com](https://baterias.com/gb/car-batteries/kia/picanto); aceite Chile: [Libreta Kia Chile 3 años](https://www.kia.com/content/dam/kwcms/cl/es/files/garantia-kia/Libreta-Garant%C3%ADa-KIA-3a%C3%B1os.pdf). Confianza: alta para lo del manual; baja para bujía, batería y plumilla trasera.

## 7. Pauta de mantención

**No encontré una pauta de Kia Chile específica del Morning TA.** La libreta chilena en línea es la de 2020 y su tabla de Morning es la del JA. Lo más cercano a primario es la pauta "Normal maintenance schedule" del OM-TA (edición Europa, con notas "Except Europe" que aplican a Chile), págs. 7-8 a 7-20. Intervalo base: **15.000 km o 12 meses**, igual que en `data/maintenance.json`.

Diferencias con `data/maintenance.json` (hecha con la libreta chilena del JA y el manual JA):

| Tarea (`id`) | `maintenance.json` (JA) | Manual TA | Qué hacer |
|---|---|---|---|
| `aceite_motor_filtro` | 15.000 km / 12 m (CL); 10.000 km para Centro y Sudamérica (manual JA) | 15.000 km / 12 m; 10.000 km solo para Medio Oriente y Brasil; severo 7.500 km / 6 m. Revisar nivel cada 500 km | Para un TA, el manual no pide 10.000 km para Chile: la variante "Centro y Sudamérica" no aplica |
| `liquido_frenos_reemplazo` | 30.000 km (CL) / 45.000 km-36 m (manual JA) | Europa: cambio cada 30.000 km / 24 m. **"Except Europe": solo inspeccionar** cada 15.000 km | Mantener 30.000 km de Kia Chile; agregar la variante TA |
| `bujias` | 150.000 km | **160.000 km / 120 meses** | Agregar variante TA |
| Holgura de válvulas | "No aplica al 1.2" | **Inspeccionar ruido de válvulas a 60.000 y 120.000 km** ("Every 95,000 km (60,000 miles) or 48 months", tal como lo imprime el manual: las cifras no cuadran entre sí) | **Tarea nueva** para el TA (inspección por ruido, no medición obligada) |
| `filtro_combustible` | 60.000 km (CL) / ninguna (manual JA) | "Maintenance free", pero **"Replace fuel filter (Except Europe)" a 60.000 y 120.000 km** | El manual TA coincide con Kia Chile: 60.000 km |
| `aceite_caja_manual` | Inspeccionar 60.000 km (CL) / ninguna (manual JA) | **Inspeccionar a 60.000 y 120.000 km**; severo: cambiar cada 120.000 km. Capacidad 1,9 L 75W/85 | Coincide con CL; corregir capacidad y grado |
| `correa_accesorios` | 30.000 km (CL) / 90.000 km y luego 30.000 (JA) | **Inspeccionar desde 30.000 km cada 30.000 km** | Coincide con CL |
| `refrigerante_reemplazo` | 210.000 km / 120 m, luego cada 30.000 / 24 m | Igual | Sin cambio |
| `sistema_refrigeracion_inspeccion` | 60.000 km / 48 m, luego cada 30.000 | Igual | Sin cambio |
| `filtro_aire_*` | Inspeccionar 15.000, cambiar 45.000 / 36 m | Igual | Sin cambio |
| `filtro_polen` | Cambiar cada 15.000 / 12 m | Igual ("if equipped") | Sin cambio |
| `frenos_pastillas_discos` | Discos y pastillas 15.000 km; tambores 30.000 | El manual TA solo nombra "disc brakes and pads" cada 15.000 km; los tambores no tienen indicador de desgaste (cap. 5) | Si el auto tiene tambor atrás: inspección de balatas en cada visita de 15.000 km (Kia Chile ya dice "aseo e inspección de pastillas y balatas") |
| `freno_mano` | 15.000 km (CL) / 30.000 (JA) | **15.000 km**; carrera 6–8 clics a 20 kg | Coincide con CL |
| `palieres_fuelles` | 15.000 (CL) / 30.000 (JA) | 30.000 km | Sin cambio |
| `rotacion_neumaticos` | 15.000 km | **12.000 km** (OM-TA 7-46) | Variante TA |
| `mangueras_vacio_pcv` | 30.000 / 24 m (manual JA) | No figura en la pauta TA | Marcar como solo JA |
| `vapores_tapa_combustible`, `lineas_combustible` | 60.000 / 48 m | Igual (60.000 y 120.000 km) | Sin cambio |
| Aditivo de combustible | — | "Except Europe": una botella cada 5.000 km o 6 meses (recomendación, no obligatoria) | Opcional |
| Plumillas, ampolletas | Datos JA | Ver §6 | Corregir medidas |

## 8. Sin fuente o sin confirmar

- **Freno trasero** de la Sport chilena (probable tambor): mirar la rueda.
- **Repuesto**: rueda temporal T105/70D14 o kit; no hay fuente chilena.
- **Luces diurnas LED** y **sensor de retroceso**: la ficha chilena no los menciona.
- **ECM, HECU (ABS) y canister** del TA: sin figura del taller TA; se asumió la posición del JA.
- **Por dónde toma aire** el ducto nervado sobre el motor.
- **Carga de gas del A/C** (gramos), **Ah de la batería**, **bujía OE**, **plumilla trasera**.
- **Pauta chilena del TA**: no está en línea; se usó el manual TA (Europa) y la libreta chilena del JA.
- **Interior del habitáculo**: revisado en [Interior del Kia Morning TA facelift: qué es de verdad](interior_ta.md). Confirmado por la ficha chilena y el manual del TA: alzavidrios eléctricos en las cuatro puertas (botón en cada puerta trasera), respaldo trasero 60/40, dos portavasos delante de la palanca, encendedor, toma de 12 V y entrada AUX/USB en la consola, sin apoyabrazos, consola de techo con dos luces de lectura y el mando del techo corredizo, viseras con espejo, bolsillo en el respaldo de los asientos delanteros, bandeja cubreequipaje y botón de balizas arriba al centro del tablero. Siguen por confirmar en el auto: de qué lado queda la parte ancha del respaldo trasero (se dibujó a la derecha), cuántos apoyacabezas traseros trae (se dibujaron dos), el dibujo y los colores del tapiz rojo (se siguió el paquete del catálogo: centro rojo, refuerzos gris claro, costados negros), el color de la franja del tablero, los parlantes (puertas delanteras sí, traseras no), las manillas de techo (se dibujaron tres), la posición de la luz de techo, el doble fondo del maletero y los cubrepisos. Las formas y medidas del tablero, la consola, los tapices y los asientos son estimadas.
- **Sistema eléctrico**: lo confirmado por el manual del TA es qué fusible y qué relé alimenta cada cosa y en qué posición de la llave funciona; está en [Fusibles y relés del Kia Morning TA](electrico_fusibles.md), [Circuitos eléctricos del motor](electrico_motor.md), [Circuitos eléctricos de carrocería y confort](electrico_carroceria.md) y [Masas, arnés, computadores y red de datos](electrico_red_masas.md). Sigue sin confirmar, porque no hay diagrama eléctrico del TA abierto:
  - El orden exacto de cada recorrido (quién da la masa a cada relé; si el computador o el inmovilizador cierra el relé de partida) y si el interruptor del embrague bloquea la partida.
  - Tipo de foco (normal o proyector), si hay caja auxiliar en el vano y si la tapa del borne positivo trae el fusible AMS de 10 A.
  - Qué hay en el segundo fusible del aire y en los puestos sin rótulo; si existen la toma de 12 V, el neblinero trasero, las luces diurnas, la alarma y el alzavidrios con antiaprisionamiento; la orientación física de la grilla del panel interior.
  - Dónde van la unidad de destellos, los relés de balizas, neblineros, cierre y desempañador, el computador de la dirección, la resistencia del ventilador y el sensor de presión del aire.
  - Las ocho masas del modelo son ubicaciones típicas de Hyundai y Kia, igual que qué piezas vuelven por cada una.
  - Si el módulo de carrocería es BCM o TACM y si lleva dentro el receptor del control remoto; la red de datos (CAN), su velocidad y el protocolo del conector de diagnóstico (se prueba con un lector ELM327).
  - Amperaje del alternador (probable 70 A), capacidad de la batería y número de velocidades del electroventilador.
- Manual de taller del TA: no encontré uno en línea abierto (kpicanto.com solo cubre el JA).
