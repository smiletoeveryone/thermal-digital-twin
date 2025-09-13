
"""
Virtual Sensors Module

This module implements virtual temperature sensors that sample the
temperature field with realistic noise characteristics.
"""

import numpy as np
from typing import List, Tuple, Dict

class SensorArray:
    """Virtual sensors reading local temperatures with Gaussian noise.

    This class simulates a grid of temperature sensors that:
    - Sample local temperatures at discrete grid locations
    - Add Gaussian noise to emulate real sensor characteristics
    - Provide statistical summaries (mean, max, percentiles)

    Attributes:
        ny: Grid height
        nx: Grid width
        noise_std: Standard deviation of sensor noise
        sites: List of (y, x) sensor locations
    """

    def __init__(self, ny: int = 80, nx: int = 80, grid: int = 4, noise_std: float = 0.15, seed: int = 123):
        """Initialize the sensor array.

        Args:
            ny: Grid height
            nx: Grid width
            grid: Number of sensors per dimension (grid x grid total sensors)
            noise_std: Standard deviation of Gaussian noise added to readings
            seed: Random seed for reproducible noise
        """
        self.ny: int = ny
        self.nx: int = nx
        self.noise_std: float = noise_std
        self.rng = np.random.default_rng(seed)

        # Place sensors on a coarse grid
        ys: np.ndarray = np.linspace(2, ny-3, grid, dtype=int)
        xs: np.ndarray = np.linspace(2, nx-3, grid, dtype=int)
        self.sites: List[Tuple[int, int]] = [(int(y), int(x)) for y in ys for x in xs]

    def read(self, T: np.ndarray) -> np.ndarray:
        """Read temperatures from all sensors with noise.

        Args:
            T: Temperature field (ny, nx) array

        Returns:
            Array of sensor readings with added noise
        """
        vals: List[float] = []
        for (y, x) in self.sites:
            vals.append(T[y, x] + self.rng.normal(0.0, self.noise_std))
        return np.array(vals, dtype=np.float64)

    def stats(self, T: np.ndarray) -> Dict[str, float]:
        """Compute statistical summary of sensor readings.

        Args:
            T: Temperature field (ny, nx) array

        Returns:
            Dictionary with statistical measures:
            - mean: Average sensor temperature
            - max: Maximum sensor temperature
            - min: Minimum sensor temperature
            - p95: 95th percentile sensor temperature
        """
        vals: np.ndarray = self.read(T)
        return {
            "mean": float(np.mean(vals)),
            "max":  float(np.max(vals)),
            "min":  float(np.min(vals)),
            "p95":  float(np.quantile(vals, 0.95)),
        }
