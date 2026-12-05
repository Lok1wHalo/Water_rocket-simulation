"""
A generic, physics-agnostic 4th-order Runge-Kutta stepper.

Any phase module just needs to provide a `derivatives(t, y, cfg)` function
and this will step it forward. Keeping this separate means the numerical
method and the physics can be understood (and debugged) independently.
"""
import numpy as np


def rk4_step(derivatives, t, y, dt, cfg):
    """One RK4 step. y is a numpy array (the state vector)."""
    k1 = derivatives(t, y, cfg)
    k2 = derivatives(t + dt / 2.0, y + dt / 2.0 * k1, cfg)
    k3 = derivatives(t + dt / 2.0, y + dt / 2.0 * k2, cfg)
    k4 = derivatives(t + dt, y + dt * k3, cfg)
    return y + (dt / 6.0) * (k1 + 2.0 * k2 + 2.0 * k3 + k4)


def integrate_phase(derivatives, diagnostics, y0, cfg, dt, t0, stop_condition, max_steps=2_000_000):
    """
    Step a phase forward until stop_condition(t, y, cfg) is True.

    derivatives(t, y, cfg)   -> dy/dt, as a numpy array (same shape as y)
    diagnostics(t, y, cfg)   -> dict of extra scalar values to record at this instant
                                (e.g. pressure, thrust) -- purely for plotting/analysis,
                                does not feed back into the integration itself
    stop_condition(t, y, cfg) -> bool, checked *after* each step

    Returns a dict of numpy arrays: "t", "y" (shape (N, len(y0))), and one array
    per diagnostics key.
    """
    t = t0
    y = np.array(y0, dtype=float)

    t_list = [t]
    y_list = [y.copy()]
    diag_lists = {}
    d0 = diagnostics(t, y, cfg)
    for key, val in d0.items():
        diag_lists[key] = [val]

    steps = 0
    while not stop_condition(t, y, cfg) and steps < max_steps:
        y = rk4_step(derivatives, t, y, dt, cfg)
        t += dt
        t_list.append(t)
        y_list.append(y.copy())
        d = diagnostics(t, y, cfg)
        for key, val in d.items():
            diag_lists[key].append(val)
        steps += 1

    if steps >= max_steps:
        raise RuntimeError(
            "integrate_phase hit max_steps without satisfying stop_condition -- "
            "check for a physically impossible configuration or a stop_condition bug."
        )

    result = {"t": np.array(t_list), "y": np.array(y_list)}
    for key, vals in diag_lists.items():
        result[key] = np.array(vals)
    return result
