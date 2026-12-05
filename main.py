"""
Numbers in `build_default_config()` are the rocket parameters (free to change)

To run, open command prompt in the folder with all the files and run 
- python main.py

All the actual physics is located in phase_water.py / phase_air.py / phase_coast.py
All the logic is located in simulate.py
"""

import numpy as np

from rocket_config import RocketConfig
from simulate import run_full_simulation
from plotting import plot_flight, plot_sweep
from optimize import sweep_1d, best_from_sweep


def build_default_config():
    return RocketConfig(
        bottle_volume=2e-3,        # m^3
        water_fill_fraction=0.4,   # fraction of the rocket filled with water at the beggining
        gauge_pressure0=2.0e5,     # starting internal pressure in Pa
        nozzle_diameter=0.02,      # m^3
        dry_mass=0.065,            # kg
        drag_coeff=0.5,      
        bottle_diameter=0.1,       # m - used for frontal area if you haven't set frontal_area directly
        launch_angle_deg=80.0,     # keep near-vertical; see common.py
    )


def main():
    cfg = build_default_config()

    result = run_full_simulation(cfg)

    print("======== FLIGHT SUMMARY ========")
    for key, val in result.summary.items():
        print(f"{key:28s}: {val:10.3f}")

    plot_flight(result, title="Water Rocket - Baseline Design", save_path="flight_baseline.png")


    fractions = np.linspace(0.10, 0.65, 23)
    values, apogees = sweep_1d(cfg, "water_fill_fraction", fractions)
    best_fraction, best_apogee = best_from_sweep(values, apogees)
    print(f"\nBest water fill fraction: {best_fraction:.3f} -> apogee of {best_apogee:.2f} m")

    plot_sweep(
        values, apogees, xlabel="water fill fraction",
        title="Apogee / water fill fraction (all else fixed)",
        save_path="sweep_fill_fraction.png",
    )


if __name__ == "__main__":
    main()
