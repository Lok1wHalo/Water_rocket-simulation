"""
Phase 1 -- the water phase.

State vector y = [h, v, V_water]
    h       : height along the launch path (m)
    v       : speed along the launch path (m/s)
    V_water : remaining water volume in the bottle (m^3)

Physics (derived in detail separately -- summary here):
    V_air(t)  = bottle_volume - V_water(t)
    P(t)      = P0 * (air_volume0 / V_air(t)) ** gamma          [adiabatic expansion]
    v_e(t)    = Cd * sqrt(2*(P(t) - P_atm)/rho_water)           [Bernoulli]
    dV_water/dt = -A_e * v_e                                   [continuity]
    F_thrust  = rho_water * A_e * v_e^2 = 2*A_e*(P - P_atm)     [momentum flux]
"""
import math
import numpy as np

from constants import GAMMA_AIR, RHO_WATER, G
from common import drag_force, gravity_force_along_path


def _pressure(V_water: float, cfg) -> float:
    V_air = cfg.bottle_volume - V_water
    return cfg.P0 * (cfg.air_volume0 / V_air) ** GAMMA_AIR


def _exit_velocity(P: float, cfg) -> float:
    delta = P - cfg.ambient_pressure
    if delta <= 0.0:
        return 0.0
    return cfg.discharge_coeff_water * math.sqrt(2.0 * delta / RHO_WATER)


def _current_mass(V_water: float, cfg, m_air0: float) -> float:
    return cfg.dry_mass + m_air0 + RHO_WATER * V_water


def derivatives(t, y, cfg, m_air0: float) -> np.ndarray:
    h, v, V_water = y
    V_water = max(V_water, 0.0)

    P = _pressure(V_water, cfg)
    v_e = _exit_velocity(P, cfg)

    thrust = RHO_WATER * cfg.nozzle_area * v_e * v_e
    mass = _current_mass(V_water, cfg, m_air0)

    dV_water_dt = -cfg.nozzle_area * v_e
    dv_dt = (thrust - mass * G * gravity_force_along_path(cfg) + drag_force(v, cfg)) / mass
    dh_dt = v * cfg.sin_theta

    return np.array([dh_dt, dv_dt, dV_water_dt])


def diagnostics(t, y, cfg, m_air0: float) -> dict:
    h, v, V_water = y
    V_water = max(V_water, 0.0)
    P = _pressure(V_water, cfg)
    v_e = _exit_velocity(P, cfg)
    thrust = RHO_WATER * cfg.nozzle_area * v_e * v_e
    mass = _current_mass(V_water, cfg, m_air0)
    return {
        "pressure": P,
        "thrust": thrust,
        "mass": mass,
        "v_exit": v_e,
        "phase": 1,
    }


def stop_condition(t, y, cfg) -> bool:
    _, _, V_water = y
    return V_water <= 0.0
