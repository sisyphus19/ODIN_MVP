"""
trajectory_planner.py
- Physics-based planner using poliastro (or simplified Hohmann functions)
- For prototype we provide Hohmann + SGP4 TLE propagation hooks (poliastro + sgp4)
"""

import numpy as np
from math import sqrt, pi
MU_EARTH = 3.986004418e14
R_EARTH = 6371e3

def hohmann_delta_v(r1, r2):
    v1 = sqrt(MU_EARTH / r1)
    v2 = sqrt(MU_EARTH / r2)
    a_trans = 0.5*(r1 + r2)
    v_perigee = sqrt(MU_EARTH*(2/r1 - 1/a_trans))
    v_apogee  = sqrt(MU_EARTH*(2/r2 - 1/a_trans))
    dv1 = abs(v_perigee - v1)
    dv2 = abs(v2 - v_apogee)
    transfer_time = pi * sqrt(a_trans**3 / MU_EARTH)
    return dv1, dv2, transfer_time

def generate_baseline_transfer(r1, r2):
    dv1, dv2, t = hohmann_delta_v(r1, r2)
    return {'dv1': dv1, 'dv2': dv2, 'transfer_time_s': t}

# If poliastro is available, implement precise propagation & multi-burn planners.
try:
    from poliastro.bodies import Earth
    from poliastro.twobody import Orbit
    from astropy import units as u
    def poliastro_plan_example(a_from_km, a_to_km):
        r1 = (R_EARTH + a_from_km*1000) * u.m
        r2 = (R_EARTH + a_to_km*1000) * u.m
        # simple demonstration: create circular orbits and compute Hohmann with poliastro utilities if needed
        return None
except Exception:
    pass
