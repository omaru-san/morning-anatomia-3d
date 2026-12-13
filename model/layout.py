import json
from pathlib import Path

L, W, H = 3.595, 1.595, 1.490
FRONT_AXLE_X, REAR_AXLE_X = 0.700, 3.085
TRACK = 1.416
TIRE_R = 0.277
WHEEL_Y_LEFT, WHEEL_Y_RIGHT = W / 2 - TRACK / 2, W / 2 + TRACK / 2
FIREWALL_X = 1.004
FLOOR_Z = 0.20
GROUND_CLEARANCE = 0.152
DRIVER_Y = 0.27 * W

HOOD_LINE = [(0.0, 0.55), (0.05, 0.68), (0.15, 0.76), (0.50, 0.88), (0.85, 0.97)]

_PARTS = {}


def _collect(node):
    if isinstance(node, dict):
        if "id" in node and "posicion_aprox" in node:
            _PARTS[node["id"]] = node
        else:
            for v in node.values():
                _collect(v)
    elif isinstance(node, list):
        for v in node:
            _collect(v)


_collect(json.loads((Path(__file__).parent.parent / "research" / "parts.json").read_text()))


def parts(system=None):
    return {k: v for k, v in _PARTS.items() if system is None or k.split(".")[0] == system}


def info(part_id):
    return _PARTS[part_id]


def pos(part_id):
    p = _PARTS[part_id]["posicion_aprox"]
    return (p["x"] * L, p["y"] * W, p["z"] * H)


def hood_z(x):
    for (x0, z0), (x1, z1) in zip(HOOD_LINE, HOOD_LINE[1:]):
        if x0 <= x <= x1:
            return z0 + (z1 - z0) * (x - x0) / (x1 - x0)
    return HOOD_LINE[-1][1]


def _env(x, y, z):
    return {"center": ((x[0] + x[1]) / 2, (y[0] + y[1]) / 2, (z[0] + z[1]) / 2),
            "size": (x[1] - x[0], y[1] - y[0], z[1] - z[0])}


def bounds(key):
    e = ENVELOPES[key]
    lo = tuple(c - s / 2 for c, s in zip(e["center"], e["size"]))
    hi = tuple(c + s / 2 for c, s in zip(e["center"], e["size"]))
    return lo, hi


def mirror(p):
    return (p[0], W - p[1], p[2])


ENVELOPES = {
    "engine.block": _env((0.582, 0.832), (0.695, 1.157), (0.198, 0.790)),
    "transmission.gearbox": _env((0.544, 0.904), (0.310, 0.690), (0.175, 0.580)),
    "cooling.radiator": {"center": (0.25, 0.7975, 0.49), "size": (0.03, 0.55, 0.38)},
    "cooling.coolant_reservoir": _env((0.330, 0.430), (0.930, 1.080), (0.500, 0.680)),
    "electrical.battery": _env((0.4525, 0.6275), (0.195, 0.405), (0.620, 0.820)),
    "electrical.engine_fuse_box": _env((0.525, 0.645), (0.095, 0.185), (0.655, 0.825)),
    "electrical.alternator": _env((0.460, 0.580), (1.025, 1.160), (0.500, 0.620)),
    "hvac.compressor": _env((0.470, 0.577), (0.970, 1.165), (0.340, 0.450)),
    "electronics.ecm": _env((0.880, 0.990), (0.130, 0.290), (0.700, 0.745)),
    "brakes.abs_module": _env((0.840, 0.950), (1.095, 1.310), (0.580, 0.680)),
    "intake.air_filter_box": _env((0.585, 0.785), (0.455, 0.660), (0.610, 0.875)),
    "intake.air_intake_duct": _env((0.672, 0.830), (0.660, 1.090), (0.795, 0.872)),
    "intake.intake_manifold": _env((0.468, 0.604), (0.705, 1.020), (0.450, 0.665)),
    "exhaust.manifold": _env((0.820, 0.915), (0.735, 1.030), (0.500, 0.665)),
    "exhaust.catalytic_converter": _env((0.810, 0.985), (0.817, 0.933), (0.345, 0.545)),
    "fuel.tank": {"center": (2.53, 0.80, 0.25), "size": (0.50, 0.66, 0.12)},
}

PRIORITY = ["wheel_brake", "engine", "drivetrain_steering", "chassis", "intake_fuel_exhaust",
            "cooling_hvac", "electrical", "body_misc", "lighting", "interior"]

INTERIOR = {
    "cover_alpha": 0.5,
    "headliner": {"drop": 0.088, "thickness": 0.006, "alpha": 0.3, "x": (1.66, 3.10), "lamp_drop": 0.090},
    "seat_front": {"y": DRIVER_Y, "x": (1.68, 2.15), "width": 0.47, "recline_deg": 18},
    "seat_rear": {"x": (2.33, 2.808), "y": (0.335, W - 0.335), "back_x": 2.895, "back_slope": 0.30,
                  "back_z": (0.49, 0.985), "split": 0.6},
    "dash": {"y": (0.15, W - 0.15), "top_z": 1.03, "crown": 0.05, "brow_x": 1.415, "fascia_x": 1.445,
             "fascia_lean": 0.04, "lower_z": 0.60,
             "cluster": {"y": (0.25, 0.61), "z": 0.885},
             "column": {"y": (0.35, 0.57), "z": (0.66, 0.885)},
             "fuse": {"y": 0.25, "z": 0.672},
             "stack": {"y": (0.665, 0.93), "z": 0.77},
             "glove": {"y": (1.00, 1.40), "z": (0.615, 0.80)},
             "airbag_lid": {"x": (1.235, 1.40), "y": (1.00, 1.33)}},
    "console": {"half_width": 0.085, "x": (1.37, 2.085), "floor_z": 0.285,
                "shifter": {"x": (1.44, 1.61), "half_width": 0.065},
                "brake_slot": {"x": (1.64, 2.045), "half_width": 0.03}},
    "door_trim": {"inset": 0.105, "thickness": 0.012, "bottom_z": 0.375, "front_x": (1.47, 2.085),
                  "rear_x": (2.235, 2.98), "rear_margin": 0.05},
    "door_handle_inner": {"front": (1.62, 0.80), "rear": (2.38, 0.84), "inset": 0.087},
    "regulator": {"inset": 0.062, "front": (1.80, 0.68), "rear": (2.47, 0.72)},
    "floor": {"z": 0.215, "thickness": 0.006, "x": (1.085, 2.30), "edge_y": 0.115, "toe_x": 1.16, "toe_slope": 1.6,
              "heel_x": 2.17, "console_hole_x": (1.37, 2.18),
              "front_hole_y": (0.69, 0.92), "cable_hole": {"x": 2.10, "half_width": 0.18}},
    "mirror": {"glass_x": 1.555, "head": (1.607, 1.292)},
}

INTERFACES = {
    "crank_axis": {"x": 0.707, "z": 0.37},
    "block_front_face_x": 0.594,
    "block_rear_face_x": 0.820,
    "block_left_face_y": 0.695,
    "block_right_face_y": 1.155,
    "timing_cover_face_y": 1.120,
    "belt_plane_y": 1.146,
    "belt_width_y": (1.135, 1.157),
    "pulley_crank": {"center": (0.707, 1.146, 0.37), "r": 0.058},
    "pulley_water_pump": {"center": (0.674, 1.146, 0.548), "r": 0.050},
    "pulley_alternator": {"center": (0.520, 1.146, 0.560), "r": 0.029, "width": 0.022},
    "pulley_ac_compressor": {"center": (0.522, 1.146, 0.395), "r": 0.055},
    "alternator_body": {"axis_xz": (0.520, 0.560), "y": (1.025, 1.130), "r": 0.060},
    "ac_compressor_body": {"axis_xz": (0.522, 0.395), "y": (0.970, 1.130), "r": 0.052},
    "intake_ports": {"x": 0.594, "z": 0.632, "y": (0.7725, 0.8475, 0.9225, 0.9975)},
    "exhaust_ports": {"x": 0.820, "z": 0.612, "y": (0.7725, 0.8475, 0.9225, 0.9975)},
    "intake_plenum": {"x": (0.468, 0.540), "y": (0.705, 1.020), "z": (0.450, 0.560)},
    "intake_runner_half_width_y": 0.022,
    "fuel_rail": {"x": 0.574, "z": 0.684, "y": (0.745, 1.020), "r": 0.011},
    "throttle_body": {"flange_center": (0.503, 0.705, 0.520), "inlet_center": (0.515, 0.662, 0.572),
                      "bore_r": 0.024, "body_r": 0.040},
    "tps_housing": {"x": (0.470, 0.495), "y": (0.668, 0.695), "z": (0.520, 0.570)},
    "map_sensor_boss": (0.480, 0.810, 0.560),
    "purge_valve": {"center": (0.455, 0.765, 0.530), "r": 0.020},
    "pcv_valve_port": {"point": (0.613, 0.760, 0.740), "dir": (-1.0, 0.0, 0.0)},
    "pcv_plenum_nipple": (0.500, 0.735, 0.560),
    "booster_vacuum_nipple": (0.515, 0.700, 0.562),
    "booster_vacuum_route": ((0.515, 0.700, 0.562), (0.600, 0.675, 0.595), (0.800, 0.640, 0.598),
                             (0.840, 0.560, 0.700), (0.852, 0.501, 0.765)),
    "knock_sensor_boss": {"point": (0.590, 0.885, 0.452), "dir": (-1.0, 0.0, 0.0)},
    "cmp_sensor_intake": {"point": (0.668, 0.695, 0.640), "dir": (0.0, -1.0, 0.0)},
    "cmp_sensor_exhaust": {"point": (0.778, 0.695, 0.640), "dir": (0.0, -1.0, 0.0)},
    "exhaust_collector_outlet": (0.872, 0.875, 0.540),
    "catalytic_converter": {"inlet": (0.872, 0.875, 0.540), "outlet": (0.925, 0.875, 0.385), "r": 0.058},
    "front_pipe": ((0.925, 0.875, 0.385), (0.945, 0.872, 0.362), (1.020, 0.862, 0.345),
                   (1.120, 0.850, 0.300), (1.300, 0.830, 0.235)),
    "front_pipe_r": 0.022,
    "o2_upstream_boss": {"point": (0.885, 0.900, 0.620), "dir": (0.35, 0.0, 0.94)},
    "o2_downstream_boss": {"point": (1.060, 0.858, 0.345), "dir": (0.0, -0.7, 0.7)},
    "coolant_outlet": {"center": (0.744, 0.687, 0.632), "face_y": 0.695},
    "water_inlet_pad": {"center": (0.588, 1.075, 0.472), "r": 0.026},
    "thermostat_housing": {"face_x": 0.588, "center": (0.566, 1.075, 0.472), "r": 0.025,
                           "hose_dir": (-1.0, 0.0, 0.0), "hose_nipple_r": 0.015},
    "coolant_reservoir_cap": (0.380, 1.000, 0.700),
    "oil_filter": {"base": (0.584, 0.900, 0.395), "axis": (-1.0, 0.0, -0.45), "r": 0.034, "length": 0.093},
    "oil_pressure_switch": (0.584, 0.830, 0.420),
    "dipstick_ring": (0.545, 0.960, 0.766),
    "dipstick_tube_base": (0.586, 0.958, 0.415),
    "oil_filler_cap": (0.639, 1.005, 0.766),
    "ocv_intake": {"face_x": 0.602, "y": 1.052, "z": 0.650, "dir": (-1.0, 0.0, 0.0)},
    "ocv_exhaust": {"face_x": 0.812, "y": 1.052, "z": 0.650, "dir": (1.0, 0.0, 0.0)},
    "coil_top_z": 0.785,
    "sump_deep": {"x": (0.582, 0.731), "y": (0.752, 1.033), "z_bottom": 0.21},
    "crankcase_relief": {"axis_xz": (0.817, 0.262), "r": 0.072, "y": (0.695, 1.075)},
    "engine_mount_right": {"y": (1.16, 1.235), "center": (0.724, 1.1975, 0.672)},
    "engine_mount_left": {"x": (0.724, 0.804), "y": (0.344, 0.40), "z": (0.62, 0.71), "base_z": 0.52},
    "engine_torque_rod_y": 0.915,
    "torque_rod_eyes": {"engine": (0.856, 0.915, 0.336), "subframe": (0.906, 0.915, 0.252)},
    "starter_seat": {"face_y": 0.640, "axis_x": 0.580, "axis_z": 0.420},
    "gearbox_bell_r": 0.165,
    "block_bell_flange": {"r": 0.160, "y": (0.695, 0.719)},
    "differential_axis": {"x": 0.817, "z": 0.262},
    "inner_joint_left": (0.817, 0.442, 0.262),
    "inner_joint_right": (0.817, 0.765, 0.262),
    "inner_joint_max_r": 0.042,
    "clutch_release_lever": {"pivot": (0.684, 0.600, 0.555), "cable_eye": (0.716, 0.565, 0.565)},
    "clutch_cable_bracket": (0.752, 0.500, 0.575),
    "clutch_cable_route": ((0.752, 0.500, 0.575), (0.800, 0.430, 0.595), (0.845, 0.330, 0.600),
                           (0.900, 0.290, 0.600), (1.004, 0.290, 0.600)),
    "clutch_cable_firewall": (1.004, 0.290, 0.600),
    "shift_cables_firewall": (1.004, 0.570, 0.500),
    "gearbox_shift_levers": {"center": (0.864, 0.400, 0.565), "size": (0.064, 0.050, 0.030)},
    "clutch_pedal_y": 0.335,
    "clutch_cable_r": 0.0045,
    "airbox_outlet": {"center": (0.585, 0.590, 0.650), "dir": (-1.0, 0.0, -0.3), "r": 0.032},
    "airbox_duct_inlet": {"center": (0.735, 0.660, 0.835), "dir": (0.0, 1.0, 0.0), "r": 0.035},
    "airbox_bottom_z": 0.610,
    "airbox_lid_z": 0.800,
    "intake_hose": ((0.585, 0.590, 0.650), (0.545, 0.592, 0.630), (0.515, 0.620, 0.605),
                    (0.515, 0.662, 0.572)),
    "intake_hose_r": 0.032,
    "air_intake_duct_mouth": {"center": (0.760, 1.090, 0.830), "dir": (0.0, 1.0, 0.0), "r": 0.035},
    "battery_terminal_pos": (0.487, 0.372, 0.828),
    "battery_terminal_neg": (0.598, 0.372, 0.828),
    "battery_tray_z": 0.620,
    "evap_canister": {"center": (2.45, 1.08, 0.35)},
    "steering_arm_eye_left": (0.834, 0.207, 0.2405),
    "steering_arm_eye_right": (0.834, 1.388, 0.2405),
    "steering_wheel_center": (1.655, 0.431, 0.925),
    "steering_rack": {"axis_x": 0.924, "axis_z": 0.305, "x": (0.858, 0.990), "y": (0.28, 1.31), "z": (0.2255, 0.40),
                      "mounts_y": (0.52, 1.06), "tube_r": 0.025, "max_z_center": 0.335},
    "column_lower_joint": (0.971, 0.43, 0.406),
    "column_upper_joint": (1.252, 0.431, 0.664),
    "column_tilt_deg": 33,
    "brake_pedal_y": 0.485,
    "accelerator_pedal_y": 0.590,
    "pedal_box": {
        "pivot": {"x": 1.085, "z": 0.780},
        "brake_arm_y": 0.431,
        "clutch_pad": (1.245, 0.335, 0.412),
        "brake_pad": (1.255, 0.485, 0.400),
        "brake_pushrod_clevis": (1.095, 0.431, 0.710),
        "clutch_cable_hook": (1.083, 0.335, 0.845),
        "clutch_cable_stop": (1.036, 0.335, 0.845),
        "stop_switch_contact": (1.102, 0.431, 0.745),
        "clutch_switch_contact": (1.102, 0.335, 0.745),
        "accelerator_pivot": (1.038, 0.590, 0.600),
        "accelerator_pad": {"top": (1.165, 0.590, 0.385), "bottom": (1.250, 0.590, 0.245)},
        "aps_connector": (1.030, 0.562, 0.640),
        "floor_z": 0.196,
    },
    "brake_booster": {"x": (0.854, 1.004), "y": 0.431, "z": 0.71, "r": 0.115},
    "brake_fluid_reservoir": (0.824, 0.455, 0.770),
    "abs_module": (0.895, 1.160, 0.630),
    "subframe_crossmember": {"x": (0.894, 1.009), "z": (0.18, 0.2225)},
    "stabilizer_bar": {"x": 0.954, "z": 0.1665},
    "front_ball_joint_left": (0.700, 0.167, 0.1855),
    "front_strut_lower_left": (0.712, 0.204, 0.3455),
    "front_strut_top_left": (0.736, 0.261, 0.830),
    "front_strut_tower_r": 0.095,
    "stabilizer_link_top_left": (0.766, 0.250, 0.4755),
    "stabilizer_link_low_left": (0.789, 0.248, 0.172),
    "rear_beam_pivot_left": (2.629, 0.235, 0.330),
    "rear_beam_x": 2.889,
    "rear_spring_left": (3.019, 0.322, 0.2955),
    "rear_shock_low_left": (3.179, 0.272, 0.2605),
    "rear_shock_top_left": (3.194, 0.272, 0.620),
}
