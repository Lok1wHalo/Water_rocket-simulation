"""
RocketConfig: one place to describe a specific rocket design.
Shouldn't be a need for changing
"""
import math
from dataclasses import dataclass, field

from constants import P_ATM, T_ATM


@dataclass
class RocketConfig:
    # --- Core design parameters; change in main.py ---
    bottle_volume: float           # m^3, total internal volume of the bottle (e.g. 1.5L = 1.5e-3)
    water_fill_fraction: float     # 0-1, fraction of bottle_volume filled with water at launch
    gauge_pressure0: float         # Pa, initial pressure ABOVE atmospheric (what your pump gauge reads)
    nozzle_diameter: float         # m, the throat diameter water/air exits through
    dry_mass: float                # kg, everything except water and trapped air (bottle, fins, nose, payload)

    # --- Secondary parameters with sensible defaults; still worth tuning ---
    discharge_coeff_water: float = 0.85    # nozzle efficiency during the water (incompressible) phase
    discharge_coeff_air: float = 0.80      # nozzle efficiency during the air-only (compressible) phase
    drag_coeff: float = 0.5                # rocket's aerodynamic drag coefficient :O
    bottle_diameter: float = 0.10          # m, used to derive frontal area if frontal_area not given
    frontal_area: float = 0.0              # m^2; 0 means "derive from bottle_diameter"
    launch_angle_deg: float = 80.0         # degrees from the horizont (90 = straight up)
    ambient_temperature: float = T_ATM     # K, lets you model a hot/cold launch day
    ambient_pressure: float = P_ATM        # Pa, lets you model altitude/weather

    # --- Derived quantities; do not set by hand ---
    nozzle_area: float = field(init=False)
    water_volume0: float = field(init=False)
    air_volume0: float = field(init=False)
    P0: float = field(init=False)         
    launch_angle_rad: float = field(init=False)
    sin_theta: float = field(init=False)

    def __post_init__(self):
        if not (0.0 < self.water_fill_fraction < 1.0):
            raise ValueError("water_fill_fraction must be between 0 and 1 (exclusive)")

        if self.frontal_area <= 0.0:
            self.frontal_area = math.pi * (self.bottle_diameter / 2.0) ** 2

        self.nozzle_area = math.pi * (self.nozzle_diameter / 2.0) ** 2
        self.water_volume0 = self.bottle_volume * self.water_fill_fraction
        self.air_volume0 = self.bottle_volume - self.water_volume0
        self.P0 = self.ambient_pressure + self.gauge_pressure0
        self.launch_angle_rad = math.radians(self.launch_angle_deg)
        self.sin_theta = math.sin(self.launch_angle_rad)

    def copy_with(self, **overrides) -> "RocketConfig":
        """Convenience for parameter sweeps: cfg.copy_with(water_fill_fraction=0.4)"""
        base = {
            "bottle_volume": self.bottle_volume,
            "water_fill_fraction": self.water_fill_fraction,
            "gauge_pressure0": self.gauge_pressure0,
            "nozzle_diameter": self.nozzle_diameter,
            "dry_mass": self.dry_mass,
            "discharge_coeff_water": self.discharge_coeff_water,
            "discharge_coeff_air": self.discharge_coeff_air,
            "drag_coeff": self.drag_coeff,
            "bottle_diameter": self.bottle_diameter,
            "frontal_area": self.frontal_area,
            "launch_angle_deg": self.launch_angle_deg,
            "ambient_temperature": self.ambient_temperature,
            "ambient_pressure": self.ambient_pressure,
        }
        base.update(overrides)
        return RocketConfig(**base)
