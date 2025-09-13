import os
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter
from typing import List, Dict, Any

"""
Visualization Module

This module provides functions for creating animated visualizations
of the thermal digital twin simulation results.
"""

import os
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter
from typing import List, Dict, Any

def animate_temperature(frames: List[np.ndarray], log: Dict[str, List[float]], out_gif_path: str = "outputs/thermal_dt_sim.gif", fps: int = 20) -> str:
    """Create animated GIF of temperature evolution.

    Generates a matplotlib animation showing:
    - Temperature field as a heatmap
    - Time progression
    - Peak temperature
    - Fan PWM value

    Args:
        frames: List of temperature field snapshots (ny, nx) arrays
        log: Dictionary containing time series data with keys:
            - 't': Time values
            - 'peak': Peak temperatures
            - 'pwm': Fan PWM values
        out_gif_path: Output path for the GIF file
        fps: Frames per second for the animation

    Returns:
        Path to the created GIF file

    Raises:
        OSError: If output directory creation or file writing fails
        ValueError: If frames list is empty or log data is inconsistent
        KeyError: If required keys are missing from log dictionary
    """
    if not frames:
        raise ValueError("frames list cannot be empty")

    if not all(key in log for key in ["t", "peak", "pwm"]):
        raise KeyError("log dictionary must contain 't', 'peak', and 'pwm' keys")

    if len(frames) != len(log["t"]) or len(frames) != len(log["peak"]) or len(frames) != len(log["pwm"]):
        raise ValueError("frames and log data must have the same length")

    if fps <= 0:
        raise ValueError("fps must be positive")

    os.makedirs(os.path.dirname(out_gif_path), exist_ok=True)
    fig, ax = plt.subplots(figsize=(6, 5))
    im = ax.imshow(frames[0], origin="lower")
    cbar = fig.colorbar(im, ax=ax)
    ax.set_title("Thermal Digital Twin Simulation")
    txt = ax.text(0.02, 0.98, "", transform=ax.transAxes, va="top", ha="left")

    def update(i: int):
        im.set_data(frames[i])
        peak = log["peak"][i]
        pwm = log["pwm"][i]
        t = log["t"][i]
        txt.set_text(f"t={t:5.2f}s  peak={peak:5.2f}  PWM={pwm:4.2f}")
        return [im, txt]

    anim = FuncAnimation(fig, update, frames=len(frames), interval=1000/fps, blit=True)
    anim.save(out_gif_path, writer=PillowWriter(fps=fps))
    plt.close(fig)
    return out_gif_path

def plot_summary(log: Dict[str, List[float]], out_plot_path: str = "outputs/summary_plots.png") -> str:
    """Create summary plots of simulation results.

    Generates a multi-panel plot showing:
    - Temperature evolution (peak, mean, p95)
    - Fan PWM control signal
    - Temperature statistics over time

    Args:
        log: Dictionary containing time series data
        out_plot_path: Output path for the plot image

    Returns:
        Path to the created plot file

    Raises:
        OSError: If output directory creation or file writing fails
        KeyError: If required keys are missing from log dictionary
    """
    required_keys = ["t", "peak", "mean", "p95", "pwm"]
    if not all(key in log for key in required_keys):
        raise KeyError(f"log dictionary must contain keys: {required_keys}")

    os.makedirs(os.path.dirname(out_plot_path), exist_ok=True)

    fig, axes = plt.subplots(2, 2, figsize=(12, 8))
    fig.suptitle("Thermal Digital Twin Simulation Summary", fontsize=14)

    t = np.array(log["t"])
    peak = np.array(log["peak"])
    mean = np.array(log["mean"])
    p95 = np.array(log["p95"])
    pwm = np.array(log["pwm"])

    # Temperature evolution
    axes[0, 0].plot(t, peak, 'r-', label='Peak', linewidth=2)
    axes[0, 0].plot(t, mean, 'b-', label='Mean')
    axes[0, 0].plot(t, p95, 'g-', label='95th percentile')
    axes[0, 0].set_xlabel('Time (s)')
    axes[0, 0].set_ylabel('Temperature (°C)')
    axes[0, 0].set_title('Temperature Evolution')
    axes[0, 0].legend()
    axes[0, 0].grid(True, alpha=0.3)

    # Fan PWM
    axes[0, 1].plot(t, pwm, 'k-', linewidth=2)
    axes[0, 1].set_xlabel('Time (s)')
    axes[0, 1].set_ylabel('Fan PWM')
    axes[0, 1].set_title('Fan Control Signal')
    axes[0, 1].set_ylim(0, 1.1)
    axes[0, 1].grid(True, alpha=0.3)

    # Temperature distribution
    axes[1, 0].hist(peak, bins=30, alpha=0.7, color='red', edgecolor='black')
    axes[1, 0].axvline(np.mean(peak), color='blue', linestyle='--', label=f'Mean: {np.mean(peak):.1f}°C')
    axes[1, 0].set_xlabel('Peak Temperature (°C)')
    axes[1, 0].set_ylabel('Frequency')
    axes[1, 0].set_title('Peak Temperature Distribution')
    axes[1, 0].legend()
    axes[1, 0].grid(True, alpha=0.3)

    # Control performance
    temp_error = peak - np.mean(peak[-len(peak)//4:])  # Error relative to final steady state
    axes[1, 1].plot(t, temp_error, 'purple', linewidth=1.5)
    axes[1, 1].set_xlabel('Time (s)')
    axes[1, 1].set_ylabel('Temperature Deviation (°C)')
    axes[1, 1].set_title('Control Performance')
    axes[1, 1].grid(True, alpha=0.3)

    plt.tight_layout()
    plt.savefig(out_plot_path, dpi=150, bbox_inches='tight')
    plt.close(fig)
    return out_plot_path
