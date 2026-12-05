# Water Rocket Flight Simulator

A from-scratch numerical implementation of the physics derived earlier:
Bernoulli + adiabatic expansion (water phase) -> compressible nozzle flow
(air-only phase) -> ballistic coast (ascent + descent), integrated with RK4.

## Files

| File | What it does |
|---|---|
| `constants.py` | Physical constants (gamma, R_air, rho_water, g, ...) |
| `rocket_config.py` | `RocketConfig` dataclass -- all your design parameters in one place |
| `integrator.py` | Generic RK4 stepper + phase-integration loop (knows nothing about rockets) |
| `common.py` | Drag force + gravity helper, shared by all three phases |
| `phase_water.py` | Phase 1 physics: Bernoulli exit velocity + adiabatic air expansion |
| `phase_air.py` | Phase 2 physics: compressible (choked/unchoked) nozzle blowdown |
| `phase_coast.py` | Phase 3 physics: unpowered ballistic flight, ascent + descent |
| `simulate.py` | Chains the three phases together, handing off state at each transition |
| `plotting.py` | 4-panel flight dashboard + sweep plots |
| `optimize.py` | 1D and 2D parameter sweeps (fill fraction, nozzle diameter, pressure, ...) |
| `main.py` | Example script -- edit `build_default_config()` and run it |

## Running it

```bash
pip install numpy matplotlib
python main.py
```

Edit the numbers in `main.py`'s `build_default_config()` to match your
actual bottle volume, pump pressure, nozzle diameter, and dry mass.

## Exploring other parameters

Anything in `RocketConfig` can be swept:

```python
import numpy as np
from optimize import sweep_1d, best_from_sweep
from plotting import plot_sweep

diameters = np.linspace(0.004, 0.015, 20)   # 4mm to 15mm nozzle
values, apogees = sweep_1d(cfg, "nozzle_diameter", diameters)
best_d, best_h = best_from_sweep(values, apogees)
plot_sweep(values, apogees, xlabel="nozzle diameter (m)")
```

Or a 2D sweep (e.g. fill fraction vs pressure) with `sweep_2d` -- returns a
grid you can feed to `matplotlib`'s `contourf` or `imshow` for a heatmap.

## Modeling limitations (read this before trusting the numbers blindly)

- **Straight-line (1D) trajectory.** The whole simulation assumes the
  rocket travels in a straight line fixed at `launch_angle_deg`. This is a
  good approximation for a near-vertical launch off a guide rail/tube (the
  dominant case for pure altitude optimization) but is **not** a full 2D
  ballistic trajectory -- at low launch angles, a real rocket's path curves
  due to gravity acting across the velocity vector, which this does not
  capture.
- **Quasi-steady Bernoulli.** The water phase assumes the flow re-equilibrates
  much faster than the pressure changes -- true here, but worth knowing it's
  an assumption, not an exact solution.
- **Uniform-tank blowdown.** Phase 2 treats the gas remaining in the bottle
  as spatially uniform in pressure/temperature at every instant (a standard
  simplifying assumption for tank blowdown problems, not exact).
- **No water-phase air-mass dynamics beyond the ideal gas law**, no
  sloshing, no nozzle cavitation effects, no fin-induced drag changes with
  angle of attack, no wind.
- `discharge_coeff_water`, `discharge_coeff_air`, and `drag_coeff` are the
  three main "fudge factors" standing in for everything above. **This is
  exactly what your flight data (height-vs-time video, internal pressure
  sensor) is for** -- adjust these three numbers until the simulation
  matches your actual launches, and the gap itself is a legitimate thing to
  discuss in a write-up.

None of this is cheating or hand-waving -- every real engineering model has
assumptions like these stated explicitly. The point of building the
simulator yourself is that you know exactly what's in it.
