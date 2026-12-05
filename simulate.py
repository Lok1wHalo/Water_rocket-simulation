"""
Chains phase_water -> phase_air -> phase_coast into one continuous flight,
handing off (h, v, and the trapped-air state) at each transition.
"""
from dataclasses import dataclass
import numpy as np

from constants import R_AIR, GAMMA_AIR
from integrator import integrate_phase
import phase_water
import phase_air
import phase_coast


@dataclass
class SimulationResult:
    t: np.ndarray
    h: np.ndarray
    v: np.ndarray
    pressure: np.ndarray
    thrust: np.ndarray
    mass: np.ndarray
    phase: np.ndarray
    water_result: dict
    air_result: dict
    coast_result: dict
    summary: dict


def run_phase_water(cfg, dt=1e-4):
    T0 = cfg.ambient_temperature
    m_air0 = cfg.P0 * cfg.air_volume0 / (R_AIR * T0)
    y0 = [0.0, 0.0, cfg.water_volume0]

    result = integrate_phase(
        derivatives=lambda t, y, c: phase_water.derivatives(t, y, c, m_air0),
        diagnostics=lambda t, y, c: phase_water.diagnostics(t, y, c, m_air0),
        y0=y0, cfg=cfg, dt=dt, t0=0.0,
        stop_condition=phase_water.stop_condition,
    )
    result["m_air0"] = m_air0
    return result


def run_phase_air(cfg, water_result, dt=2e-4):
    h_end, v_end, _V_water_end = water_result["y"][-1]
    m_air0 = water_result["m_air0"]
    P_final_water_phase = water_result["pressure"][-1]
    T0 = cfg.ambient_temperature

    # Isentropic T-P relation, continuing from where phase 1 left off.
    T_handoff = T0 * (P_final_water_phase / cfg.P0) ** ((GAMMA_AIR - 1.0) / GAMMA_AIR)
    y0 = [h_end, v_end, m_air0, T_handoff]
    t0 = water_result["t"][-1]

    return integrate_phase(
        derivatives=phase_air.derivatives,
        diagnostics=phase_air.diagnostics,
        y0=y0, cfg=cfg, dt=dt, t0=t0,
        stop_condition=phase_air.stop_condition,
    )


def run_phase_coast(cfg, air_result, dt=2e-3):
    h_end, v_end, _m_air_end, _T_end = air_result["y"][-1]
    y0 = [h_end, v_end]
    t0 = air_result["t"][-1]

    return integrate_phase(
        derivatives=phase_coast.derivatives,
        diagnostics=phase_coast.diagnostics,
        y0=y0, cfg=cfg, dt=dt, t0=t0,
        stop_condition=phase_coast.stop_condition,
    )


def run_full_simulation(cfg, dt_water=1e-4, dt_air=2e-4, dt_coast=2e-3) -> SimulationResult:
    water_result = run_phase_water(cfg, dt=dt_water)
    air_result = run_phase_air(cfg, water_result, dt=dt_air)
    coast_result = run_phase_coast(cfg, air_result, dt=dt_coast)

    t = np.concatenate([water_result["t"], air_result["t"], coast_result["t"]])
    h = np.concatenate([water_result["y"][:, 0], air_result["y"][:, 0], coast_result["y"][:, 0]])
    v = np.concatenate([water_result["y"][:, 1], air_result["y"][:, 1], coast_result["y"][:, 1]])
    pressure = np.concatenate([water_result["pressure"], air_result["pressure"], coast_result["pressure"]])
    thrust = np.concatenate([water_result["thrust"], air_result["thrust"], coast_result["thrust"]])
    mass = np.concatenate([water_result["mass"], air_result["mass"], coast_result["mass"]])
    phase = np.concatenate([water_result["phase"], air_result["phase"], coast_result["phase"]])

    apogee_idx = int(np.argmax(h))
    summary = {
        "apogee_height_m": float(h[apogee_idx]),
        "apogee_time_s": float(t[apogee_idx]),
        "water_burnout_time_s": float(water_result["t"][-1]),
        "air_burnout_time_s": float(air_result["t"][-1]),
        "total_flight_time_s": float(coast_result["t"][-1]),
        "landing_speed_m_s": float(abs(coast_result["y"][-1][1])),
        "max_speed_m_s": float(np.max(np.abs(v))),
        "max_thrust_N": float(np.nanmax(thrust)),
        "max_acceleration_g": float(np.nanmax(thrust) / cfg.dry_mass / 9.80665),
    }

    return SimulationResult(
        t=t, h=h, v=v, pressure=pressure, thrust=thrust, mass=mass, phase=phase,
        water_result=water_result, air_result=air_result, coast_result=coast_result,
        summary=summary,
    )
