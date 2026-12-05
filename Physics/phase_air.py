"""
Phase 2 -- the air-only phase, after all the water has been ejected.

State vector y = [h, v, m_air, T_air]
    h, v    : same meaning as phase 1
    m_air   : mass of gas remaining in the (now fixed-volume) bottle (kg)
    T_air   : temperature of that gas (K)

Physics (compressible nozzle flow -- derived in detail separately):
    P = m_air * R_air * T_air / bottle_volume          [ideal gas law, fixed volume]

    Exit state (isentropic expansion from the tank to either the throat, if choked, or to ambient pressure, if not):
        choked:    P_e/P = (2/(gamma+1))^(gamma/(gamma-1)),  T_e = T_air*(2/(gamma+1))
        unchoked:  P_e = P_atm,  T_e = T_air*(P_e/P)^((gamma-1)/gamma)

    Exit velocity from the steady-flow energy equation:
        v_e = sqrt(2*Cp*(T_air - T_e))

    Mass flow rate:  mdot = Cd * A_e * rho_e * v_e,   rho_e = P_e/(R_air*T_e)
    Thrust (incl. pressure term, relevant only when choked since P_e != P_atm there):
        F = mdot*v_e + (P_e - P_atm)*A_e

    Tank energy balance (open system, adiabatic, derived separately):
        dT_air/dt = -mdot * R_air * T_air / (m_air * Cv_air)
        dm_air/dt = -mdot
"""
import math
import numpy as np

from constants import GAMMA_AIR, R_AIR, CV_AIR, CP_AIR, CRITICAL_PRESSURE_RATIO, G
from common import drag_force, gravity_force_along_path


def _pressure(m_air: float, T_air: float, cfg) -> float:
    return m_air * R_AIR * T_air / cfg.bottle_volume


def _exit_conditions(P: float, T_air: float, cfg):
    """Returns (P_e, T_e, choked: bool)."""
    ratio = cfg.ambient_pressure / P
    if ratio <= CRITICAL_PRESSURE_RATIO:
        T_e = T_air * (2.0 / (GAMMA_AIR + 1.0))
        P_e = P * (2.0 / (GAMMA_AIR + 1.0)) ** (GAMMA_AIR / (GAMMA_AIR - 1.0))
        return P_e, T_e, True
    else:
        P_e = cfg.ambient_pressure
        T_e = T_air * (P_e / P) ** ((GAMMA_AIR - 1.0) / GAMMA_AIR)
        return P_e, T_e, False


def _mass_flow_and_thrust(m_air: float, T_air: float, cfg):
    P = _pressure(m_air, T_air, cfg)
    if P <= cfg.ambient_pressure:
        return 0.0, 0.0, P

    P_e, T_e, choked = _exit_conditions(P, T_air, cfg)
    T_e = min(T_e, T_air)  # guard against tiny numerical overshoot
    v_e = math.sqrt(max(2.0 * CP_AIR * (T_air - T_e), 0.0))
    rho_e = P_e / (R_AIR * T_e) if T_e > 0 else 0.0
    mdot = cfg.discharge_coeff_air * cfg.nozzle_area * rho_e * v_e
    thrust = mdot * v_e + (P_e - cfg.ambient_pressure) * cfg.nozzle_area
    return mdot, thrust, P


def derivatives(t, y, cfg) -> np.ndarray:
    h, v, m_air, T_air = y
    m_air = max(m_air, 1e-9)

    mdot, thrust, _P = _mass_flow_and_thrust(m_air, T_air, cfg)

    mass = cfg.dry_mass + m_air
    dv_dt = (thrust - mass * G * gravity_force_along_path(cfg) + drag_force(v, cfg)) / mass
    dh_dt = v * cfg.sin_theta
    dm_air_dt = -mdot
    dT_air_dt = -mdot * R_AIR * T_air / (m_air * CV_AIR) if mdot > 0 else 0.0

    return np.array([dh_dt, dv_dt, dm_air_dt, dT_air_dt])


def diagnostics(t, y, cfg) -> dict:
    h, v, m_air, T_air = y
    m_air = max(m_air, 1e-9)
    mdot, thrust, P = _mass_flow_and_thrust(m_air, T_air, cfg)
    mass = cfg.dry_mass + m_air
    return {
        "pressure": P,
        "thrust": thrust,
        "mass": mass,
        "v_exit": float("nan"),
        "phase": 2,
    }


def stop_condition(t, y, cfg) -> bool:
    _, _, m_air, T_air = y
    m_air = max(m_air, 1e-9)
    P = _pressure(m_air, T_air, cfg)
    return P <= cfg.ambient_pressure * 1.001
