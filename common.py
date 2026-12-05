"""
Small helpers shared by every phase, so the drag/gravity formulas are
written once instead of being copy-pasted into each phase file.
"""
import math
from constants import RHO_AIR_AMBIENT


def drag_force(v: float, cfg) -> float:
    """
    Quadratic drag, opposing whatever direction the rocket is currently moving.
    Signed so it always opposes v.
    """
    return -math.copysign(1.0, v) * 0.5 * RHO_AIR_AMBIENT * cfg.drag_coeff * cfg.frontal_area * v * v


def gravity_force_along_path(cfg) -> float:
    """
    Component of gravity along the rocket's straight-line path.

    """
    return cfg.sin_theta  # multiply by mass*G where used
