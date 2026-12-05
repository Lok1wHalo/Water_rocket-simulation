"""
Phase 3 -- unpowered flight, from burnout until landing.

State vector y = [h, v]
    h : height along the launch path (m)
    v : speed along the launch path (m/s), positive = still moving away from pad

No thrust, no mass change (everything has been expelled). This phase covers
both the rest of the ascent (while v > 0) and the fall back down (v < 0) --
drag always opposes the current direction of motion.
"""
import numpy as np

from constants import G
from common import drag_force, gravity_force_along_path


def derivatives(t, y, cfg) -> np.ndarray:
    h, v = y
    mass = cfg.dry_mass
    dv_dt = (drag_force(v, cfg) - mass * G * gravity_force_along_path(cfg)) / mass
    dh_dt = v * cfg.sin_theta
    return np.array([dh_dt, dv_dt])


def diagnostics(t, y, cfg) -> dict:
    return {
        "pressure": cfg.ambient_pressure,
        "thrust": 0.0,
        "mass": cfg.dry_mass,
        "v_exit": float("nan"),
        "phase": 3,
    }


def stop_condition(t, y, cfg) -> bool:
    h, v = y
    return h <= 0.0
