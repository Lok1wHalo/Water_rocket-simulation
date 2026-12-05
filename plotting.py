"""
Plotting helpers. Kept separate from simulate.py so you can run simulations
in a loop without importing matplotlib every time.
"""
import matplotlib.pyplot as plt


def _mark_phase_boundaries(ax, result):
    t_water_end = result.water_result["t"][-1]
    t_air_end = result.air_result["t"][-1]
    ax.axvline(t_water_end, color="gray", linestyle="--", linewidth=0.8)
    ax.axvline(t_air_end, color="gray", linestyle=":", linewidth=0.8)


def plot_flight(result, title="Water Rocket Flight", save_path=None, show=True):
    """4-panel dashboard: height, velocity, pressure, thrust -- all vs time."""
    fig, axes = plt.subplots(2, 2, figsize=(11, 7))
    fig.suptitle(title)

    ax = axes[0, 0]
    ax.plot(result.t, result.h, color="tab:blue")
    ax.set_xlabel("time (s)")
    ax.set_ylabel("height (m)")
    ax.set_title(f"Height  (apogee = {result.summary['apogee_height_m']:.1f} m)")
    _mark_phase_boundaries(ax, result)

    ax = axes[0, 1]
    ax.plot(result.t, result.v, color="tab:orange")
    ax.axhline(0, color="black", linewidth=0.5)
    ax.set_xlabel("time (s)")
    ax.set_ylabel("velocity (m/s)")
    ax.set_title(f"Velocity  (max = {result.summary['max_speed_m_s']:.1f} m/s)")
    _mark_phase_boundaries(ax, result)

    ax = axes[1, 0]
    ax.plot(result.t, result.pressure / 1e5, color="tab:green")
    ax.set_xlabel("time (s)")
    ax.set_ylabel("pressure (bar, absolute)")
    ax.set_title("Internal pressure")
    _mark_phase_boundaries(ax, result)

    ax = axes[1, 1]
    ax.plot(result.t, result.thrust, color="tab:red")
    ax.set_xlabel("time (s)")
    ax.set_ylabel("thrust (N)")
    ax.set_title(f"Thrust  (peak = {result.summary['max_thrust_N']:.0f} N)")
    _mark_phase_boundaries(ax, result)

    fig.tight_layout()
    if save_path:
        fig.savefig(save_path, dpi=150)
    if show:
        plt.show()
    return fig


def plot_sweep(param_values, apogees, xlabel, title=None, save_path=None, show=True):
    """Simple line plot for a 1D parameter sweep (see optimize.py)."""
    fig, ax = plt.subplots(figsize=(7, 5))
    ax.plot(param_values, apogees, marker="o")
    ax.set_xlabel(xlabel)
    ax.set_ylabel("apogee height (m)")
    ax.set_title(title or f"Apogee vs {xlabel}")
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    if save_path:
        fig.savefig(save_path, dpi=150)
    if show:
        plt.show()
    return fig
