# Migración JA → TA (Kia Morning TA facelift 1.25 MPI)

`layout.py` ya está en TA. Reglas generales:

- Eje delantero `x` 0.676 → **0.700**; todo lo solidario al motor, al eje delantero y al cortafuego se corre **+0.024 en x** (incluido `FIREWALL_X` 0.98 → **1.004**). Eje trasero 3.076 → **3.085** (+0.009).
- `TIRE_R` 0.2915 → **0.277** (centro de rueda 14,5 mm más bajo); `TRACK` 1.40 → **1.416** (`WHEEL_Y_LEFT/RIGHT` 0.0895 / 1.5055: cada rueda 8 mm más afuera). `H` 1.490. `GROUND_CLEARANCE` 0.152.
- Alturas del motor y la caja sin cambio; `differential_axis.z` 0.30 → **0.28** (palieres casi horizontales con la rueda nueva).
- Motor: **admisión adelante** (`intake_ports.x` 0.594), **escape atrás** (`exhaust_ports.x` 0.820).
- Volúmenes nuevos en `ENVELOPES` (usar `layout.bounds(id)`): airbox, ducto nervado, múltiples, catalizador, alternador, compresor, depósito de refrigerante, caja de fusibles, ECM, ABS. Las piezas de lado derecho se obtienen con `layout.mirror(p)`.
- Claves eliminadas: `airbox` (ahora `ENVELOPES["intake.air_filter_box"]` + `airbox_outlet` / `airbox_duct_inlet`), `engine_underside_rear_z` (ahora `crankcase_relief`). Formato nuevo: `throttle_body`, `catalytic_converter`, `purge_valve`, `oil_filter`.

## intake_fuel_exhaust

- Quitar las constantes fijas (`CAT_X/Y`, `PLENUM_*`, `THROTTLE`, `RAIL_*`, `BOOSTER_PORT`, `AIRBOX_*`, `TB_HOSE_Y`) y leerlas de `layout`.
- `intake.intake_manifold`: rehacer adelante. Plenum `intake_plenum` (x 0.468–0.540, z 0.45–0.56); runners de plástico que suben desde el plenum a `intake_ports` (cara 0.594, z 0.632), ancho por runner ±`intake_runner_half_width_y`. Dejar libre el hueco entre los runners 3 y 4 (y 0.945–0.975) para la varilla de aceite, y el lado derecho ≤ y 1.020 (alternador).
- `fuel.rail_injectors`: `fuel_rail` (x 0.574, z 0.684), inyectores hacia los runners delanteros.
- `intake.throttle_body`: brida en el extremo izquierdo del plenum (`throttle_body.flange_center`), boca hacia arriba-izquierda (`inlet_center`). TPS en `tps_housing`.
- `intake.air_filter_box`: caja alta y angosta al costado izquierdo (`ENVELOPES["intake.air_filter_box"]`), tapa con clips sobre `airbox_lid_z`, salida baja delantera `airbox_outlet`, entrada del ducto `airbox_duct_inlet`. `intake.air_filter` dentro.
- `intake.air_intake_duct` (pieza nueva): ducto nervado sobre la tapa de válvulas (`ENVELOPES["intake.air_intake_duct"]`), boca en `air_intake_duct_mouth`. Debe quedar detrás de la tapa de aceite (x ≥ 0.672) y sobre las bobinas (`coil_top_z` 0.785).
- `intake.intake_duct`: manguera corrugada corta por `intake_hose` (r `intake_hose_r`). Ya no existe el recorrido desde el frente derecho.
- `intake.pcv_hoses`: de `pcv_valve_port` (tapa de válvulas, adelante) a `pcv_plenum_nipple`.
- `fuel.purge_control_valve`: `purge_valve`, delante del plenum.
- `exhaust.manifold`: atrás (`ENVELOPES["exhaust.manifold"]`, cara `exhaust_ports`), colector en `exhaust_collector_outlet`, con pantalla térmica.
- `exhaust.catalytic_converter`: cilindro inclinado de `catalytic_converter.inlet` a `.outlet` (r 0.058), entre el bloque y el cortafuego, por encima de la cremallera.
- `exhaust.front_pipe`: sigue `front_pipe` (pasa **sobre** la cremallera y el travesaño del subchasis y baja al túnel); r `front_pipe_r`. Sondas O2 en `o2_upstream_boss` y `o2_downstream_boss`.
- Estanque y silenciador: sin cambio de layout (revisar la salida contra el parachoques TA del agente de carrocería). `fuel.evap_canister` en `evap_canister`.

## cooling_hvac

- `cooling.thermostat`: ya no va en el extremo izquierdo. Va en la entrada de agua, cara delantera derecha: `thermostat_housing` sobre `water_inlet_pad` (el bloque ya trae el resalte), manguera hacia adelante entre alternador y compresor (`hose_dir`, r `hose_nipple_r`).
- Extremo izquierdo de la culata: solo carcasa de salida con sensor ECT en `coolant_outlet` (centro 0.744; borrar `THERMO_C`, `THERMO_OUT`, `ECT_BOSS`, `THERMO_HEATER_X` y recalcular desde la clave). No debe pasar de y 0.665 (airbox).
- `cooling.coolant_reservoir`: de (0.38, 0.45) al frente centro-derecha `ENVELOPES["cooling.coolant_reservoir"]`, tapa en `coolant_reservoir_cap`; reenrutar la manguera al cuello del radiador (`RES_NIP`).
- `cooling.water_pump`: `pulley_water_pump` (x 0.674); `WP_C`, `WP_ARM`, `WP_INLET` +0.024 en x; `TIMING_FACE_Y` = `timing_cover_face_y`.
- `hvac.compressor`: tamaño real (Ø ≈ 104 mm, cuerpo y 0.970–1.130) en `ac_compressor_body` / `pulley_ac_compressor` (x 0.522, el actual Ø 82 es chico). Puertos `PORT_D/PORT_S` hacia adelante.
- `cooling.hoses`, `hvac.refrigerant_lines`: rehacer recorridos (superior desde `coolant_outlet`, inferior a `thermostat_housing`). Lo que va en el cortafuego (`TXV`, `SUCTION_END`, `LIQUID_END`, calefactor) +0.024 en x.
- Radiador, condensador y ventilador: sin cambio (van en la carrocería). HVAC de cabina: solo lo pegado al cortafuego +0.024.

## drivetrain_steering

- Caja: `CASE_C`, `O`, `MOUNT_SEAT`, `STARTER_SEAT` +0.024 en x (leer `starter_seat` y `engine_mount_left`). Diferencial a `differential_axis` (0.784, **0.28**); palieres a rueda (0.700, 0.0895/1.5055, 0.277). Junta interior derecha r ≤ `inner_joint_max_r` (0.042): el cárter deja `crankcase_relief` (r 0.048) libre.
- Campana: r `gearbox_bell_r`; dejar libre el frente-arriba (cuerpo de aceleración, manguera de admisión, motor de partida) y no pasar z 0.58 bajo el airbox.
- **Embrague de cable**: quitar `transmission.clutch_master_cylinder` y `transmission.clutch_slave_cylinder` (y el bombín/horquilla hidráulica). Agregar palanca de desembrague en `clutch_release_lever` y cable `transmission.clutch_cable` por `clutch_cable_route` (soporte en `clutch_cable_bracket`, paso del cortafuego `clutch_cable_firewall`, pedal en y `clutch_pedal_y`, r `clutch_cable_r`).
- Cables de cambios: paso por `shift_cables_firewall` (era `CABLE_PASS` 0.98); torre de palancas en `gearbox_shift_levers`.
- Dirección: cremallera `steering_rack` (eje x 0.924; tubo r 0.025 y nada sobre z 0.335 entre los soportes, por el tubo de escape); `column_lower_joint` x 0.971; ojos `steering_arm_eye_left/right` (x 0.834, y 0.207/1.388, z 0.2405). `steering_wheel_center` y `column_upper_joint` sin cambio.

## chassis

- Suspensión delantera: `STRUT_P0/P1`, `BALL`, `STEER_EYE`, `LINK_TOP`, `LINK_LOW`/`BAR_END` → claves `front_strut_lower_left`, `front_strut_top_left`, `front_ball_joint_left`, `steering_arm_eye_left`, `stabilizer_link_*_left` (derecha con `layout.mirror`). `BAR_X`, `CROSS_X` → `stabilizer_bar`, `subframe_crossmember` (+0.024).
- Suspensión trasera +0.009 en x y lo que cuelga del eje 14,5 mm más abajo: `rear_beam_pivot_left`, `rear_beam_x`, `rear_spring_left`, `rear_shock_low_left`, `rear_shock_top_left`. Rueda de repuesto T105/70D14 (Ø 0.503) en el piso del maletero.
- `brakes.master_cylinder_booster`: sigue a `FIREWALL_X` (ya sale solo); `VAC_END` → final de `booster_vacuum_route` (la manguera nace en `booster_vacuum_nipple`, plenum delantero, y pasa bajo y detrás del airbox).
- `brakes.fluid_reservoir`: a `brake_fluid_reservoir`; **quitar `clutch_nipple`** (embrague de cable).
- `brakes.abs_module`: `ABS_C` → `abs_module` (y 1.16, detrás del motor a la derecha, bajo el ducto nervado).

## electrical

- `electrical.battery`: lee `ENVELOPES["electrical.battery"]` (ahora y 0.195–0.405, x 0.4525–0.6275, delante de la torre). Bornes en `battery_terminal_pos` (adelante, adentro, tapa roja) y `battery_terminal_neg`; `TERM_Y` fijo (0.395) debe salir de ahí. Rehacer `_ground_straps` (`lug1`, `g0`, `g1`) contra la caja +0.024.
- `electrical.engine_fuse_box`: por fuera de la batería, contra el guardabarros (`ENVELOPES["electrical.engine_fuse_box"]`).
- `electronics.ecm`: de (0.573, 0.599) a `ENVELOPES["electronics.ecm"]` (detrás de la torre izquierda, bajo el torpedo; posición sin fuente TA).
- `electrical.alternator`: tamaño real (Ø 120 mm, cuerpo y 1.025–1.130, el actual mide 4 cm) en `alternator_body` / `pulley_alternator` (x 0.520, `width` = ancho de correa).
- `electrical.starter_motor`: `starter_seat` (x 0.569); queda bajo el cuerpo de aceleración, no lo toca.
- Sensores: MAP en `map_sensor_boss`, TPS en `tps_housing`, O2 en `o2_*_boss`, detonación en `knock_sensor_boss` (cara delantera), CMP en `cmp_sensor_intake/exhaust` (extremo izquierdo de la culata), OCV en `ocv_intake` (adelante) y `ocv_exhaust` (atrás), presión de aceite en `oil_pressure_switch`, ECT en `coolant_outlet`. Rehacer el arnés del motor hacia adelante; pasa entre el airbox y la batería.
- Interruptor de embrague: pedal en y `clutch_pedal_y`. Quitar `electronics.rear_camera` y `rear_parking_sensors` (correcciones TA). Antenas/ABS de rueda: usar `WHEEL_Y_*`, `TIRE_R`, ejes nuevos.

## body_misc y lighting

- Bisagras del capó, plumillas y faros dependen de la carrocería TA (`body_v2`). Revisar que nada del vano pase de `hood_z` (el airbox llega a z 0.875 y el ducto nervado a 0.872).
