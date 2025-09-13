
"""
Workload Generation Module

This module generates spatiotemporal heat source patterns representing
bus traffic and component activity in high-speed interconnects.
"""

import numpy as np
from typing import List, Tuple

class WorkloadField:
    """Generates time-varying heat maps representing bus/SoC activity.

    This class creates synthetic heat source patterns that simulate:
    - High-speed bus lanes with traffic bursts
    - Hotspot components (chips, VRMs) with pulsing activity
    - Background heat from idle components

    The heat sources are designed to mimic real-world thermal patterns
    in computing systems with time-varying workloads.

    Attributes:
        ny: Grid height in pixels
        nx: Grid width in pixels
        bus_mask: Static mask for bus lane locations
        hotspots: List of (y, x, radius) tuples for hotspot locations
    """
    def __init__(self, ny: int = 80, nx: int = 80, seed: int = 7):
        self.ny: int = ny
        self.nx: int = nx
        self.rng = np.random.default_rng(seed)

        # Define static stripes to mimic high-traffic buses/lanes
        self.bus_mask: np.ndarray = np.zeros((ny, nx), dtype=np.float64)
        stripes: List[int] = [int(nx*0.25), int(nx*0.5), int(nx*0.75)]
        for s in stripes:
            self.bus_mask[:, max(0, s-2):min(nx, s+2)] = 1.0  # 4-pixel vertical lanes

        # Hot modules (chips/VRMs)
        self.hotspots: List[Tuple[int, int, int]] = [(int(ny*0.3), int(nx*0.3), 5),
                         (int(ny*0.7), int(nx*0.6), 6)]  # (y, x, radius)

    def qdot_at(self, t: float, traffic_level: float = 1.0) -> np.ndarray:
        """
        Return power density field for time t (sec).
        traffic_level scales the overall intensity.
        """
        base: float = 2.5e5 * traffic_level  # baseline W/m^3-like
        field: np.ndarray = np.zeros((self.ny, self.nx), dtype=np.float64)

        # Buses pulse in waves (simulate congestion bursts)
        wave: float = 0.5 + 0.5*np.sin(2*np.pi*(0.03*t))
        field += base * (0.4 + 0.6*wave) * self.bus_mask

        # Hotspots with independent pulses
        for (yy, xx, rr) in self.hotspots:
            y, x = np.ogrid[:self.ny, :self.nx]
            mask = (y-yy)**2 + (x-xx)**2 <= rr*rr
            pulse = 0.7 + 0.3*np.sin(2*np.pi*(0.05*t + 0.2*xx))
            field[mask] += base * 1.2 * pulse

        # Low-level background
        field += base * 0.05

        return field
