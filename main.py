
"""
Thermal Digital Twin Simulation Main Entry Point

This module provides the main entry point for running the thermal digital twin simulation.
It loads configuration, runs the experiment, and generates outputs including logs and animation.
"""

import json
import os
from typing import Dict, Any
import numpy as np
from twin.experiment import Experiment
from twin.viz import animate_temperature, plot_summary

def main(cfg_path: str = "configs/default.json") -> None:
    """Run the thermal digital twin simulation.

    Loads configuration from JSON file, runs the simulation experiment,
    saves logs to NPZ file, and creates an animated GIF of the temperature evolution.

    Args:
        cfg_path: Path to the JSON configuration file. Defaults to "configs/default.json".

    Raises:
        FileNotFoundError: If the configuration file is not found.
        json.JSONDecodeError: If the configuration file contains invalid JSON.
        OSError: If there are issues creating output directories or saving files.
    """
    try:
        # Validate configuration file exists
        if not os.path.exists(cfg_path):
            raise FileNotFoundError(f"Configuration file not found: {cfg_path}")

        # Load and validate configuration
        with open(cfg_path, "r") as f:
            cfg: Dict[str, Any] = json.load(f)

        # Basic configuration validation
        required_keys = ["grid", "phys", "sim", "sensors", "control", "traffic"]
        for key in required_keys:
            if key not in cfg:
                raise ValueError(f"Missing required configuration section: {key}")

        # Validate grid parameters
        grid = cfg["grid"]
        if grid["nx"] <= 0 or grid["ny"] <= 0:
            raise ValueError("Grid dimensions must be positive")
        if grid["dx"] <= 0 or grid["dy"] <= 0:
            raise ValueError("Grid spacing must be positive")

        # Validate simulation parameters
        sim = cfg["sim"]
        if sim["dt"] <= 0:
            raise ValueError("Time step must be positive")
        if sim["t_end"] <= 0:
            raise ValueError("Simulation end time must be positive")

        exp = Experiment(cfg)
        log, frames = exp.run()

        # Save logs
        os.makedirs("outputs", exist_ok=True)
        np.savez("outputs/logs.npz", **log)

        # Create animation
        gif_path = animate_temperature(frames, log, out_gif_path="outputs/thermal_dt_sim.gif", fps=20)
        print("Animation saved to:", gif_path)

        # Create summary plots
        plot_path = plot_summary(log, out_plot_path="outputs/summary_plots.png")
        print("Summary plots saved to:", plot_path)

    except FileNotFoundError as e:
        print(f"Error: {e}")
        print("Please ensure the configuration file exists.")
        raise
    except json.JSONDecodeError as e:
        print(f"Error: Invalid JSON in configuration file: {e}")
        print("Please check the configuration file format.")
        raise
    except ValueError as e:
        print(f"Error: Invalid configuration: {e}")
        print("Please check the configuration parameters.")
        raise
    except OSError as e:
        print(f"Error: File system error: {e}")
        print("Please check file permissions and disk space.")
        raise
    except Exception as e:
        print(f"Unexpected error: {e}")
        raise

if __name__ == "__main__":
    main()
