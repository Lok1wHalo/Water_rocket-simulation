"""
Parameter sweeps: run the simulator many times, varying one (or two)
parameters, to see how apogee height responds. This is the numerical
stand-in for the analytic optimization discussed in the physics writeup --
the ODEs don't have a closed form, so this is how you actually find optima.
"""
import numpy as np
from simulate import run_full_simulation


def sweep_1d(base_cfg, param_name, values, **sim_kwargs):
    """
    Vary one RocketConfig field across `values`, return (values, apogees).
    """
    apogees = []
    for val in values:
        cfg = base_cfg.copy_with(**{param_name: val})
        result = run_full_simulation(cfg, **sim_kwargs)
        apogees.append(result.summary["apogee_height_m"])
    return np.array(values), np.array(apogees)


def sweep_2d(base_cfg, param_x_name, values_x, param_y_name, values_y, **sim_kwargs):
    """
    Vary two parameters over a grid. Returns (values_x, values_y, apogee_grid)
    where apogee_grid[i, j] corresponds to (values_x[i], values_y[j]).
    Useful for e.g. fill_fraction vs nozzle_diameter heatmaps.
    """
    grid = np.zeros((len(values_x), len(values_y)))
    for i, vx in enumerate(values_x):
        for j, vy in enumerate(values_y):
            cfg = base_cfg.copy_with(**{param_x_name: vx, param_y_name: vy})
            result = run_full_simulation(cfg, **sim_kwargs)
            grid[i, j] = result.summary["apogee_height_m"]
    return np.array(values_x), np.array(values_y), grid


def best_from_sweep(values, apogees):
    """Returns (best_value, best_apogee) from a 1D sweep."""
    idx = int(np.argmax(apogees))
    return values[idx], apogees[idx]
