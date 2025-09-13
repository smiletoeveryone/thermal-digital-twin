
"""
2D Heat Diffusion Physics Module

This module implements a 2D heat diffusion model with convection cooling.
It uses explicit Euler time integration and finite difference spatial discretization.
"""

import numpy as np
from typing import Optional, Union

class Heat2D:
    """2D heat diffusion solver with convection boundary conditions.

    This class implements a simple explicit Euler solver for the 2D heat equation
    with convection cooling to ambient temperature. The model includes:
    - Heat conduction within the material
    - Convective heat transfer to ambient (scaled by fan PWM)
    - Heat source terms from power dissipation

    Attributes:
        nx: Number of grid points in x-direction
        ny: Number of grid points in y-direction
        dx: Grid spacing in x-direction (m)
        dy: Grid spacing in y-direction (m)
        dt: Time step size (s)
        alpha: Thermal diffusivity (m²/s)
        h_base: Base convection coefficient (W/m²-K)
        rho_cp: Volumetric heat capacity (J/m³-K)
        t_amb: Ambient temperature (°C)
        T: Current temperature field (ny, nx) array
    """

    def __init__(self, nx: int = 80, ny: int = 80, dx: float = 1e-3, dy: float = 1e-3, dt: float = 0.05,
                 alpha: float = 1.2e-5,       # thermal diffusivity (m^2/s), tune to calibrate
                 h_base: float = 15.0,        # base convection coefficient (W/m^2-K)
                 rho_cp: float = 1.6e6,       # volumetric heat capacity (J/m^3-K)
                 t_amb: float = 25.0,         # ambient temperature
                 seed: int = 42):
        """Initialize the 2D heat diffusion model.

        Args:
            nx: Number of grid points in x-direction
            ny: Number of grid points in y-direction
            dx: Grid spacing in x-direction (m)
            dy: Grid spacing in y-direction (m)
            dt: Time step size (s)
            alpha: Thermal diffusivity (m²/s)
            h_base: Base convection coefficient (W/m²-K)
            rho_cp: Volumetric heat capacity (J/m³-K)
            t_amb: Ambient temperature (°C)
            seed: Random seed for reproducibility
        """
        self.nx: int = nx
        self.ny: int = ny
        self.dx: float = dx
        self.dy: float = dy
        self.dt: float = dt
        self.alpha: float = alpha
        self.h_base: float = h_base
        self.rho_cp: float = rho_cp
        self.t_amb: float = t_amb
        self.rng = np.random.default_rng(seed)

        self.T: np.ndarray = np.ones((ny, nx), dtype=np.float64) * t_amb

        # Precompute coefficients
        self._dx2: float = dx*dx
        self._dy2: float = dy*dy
        self._lap_coef_x: float = self.alpha * self.dt / self._dx2
        self._lap_coef_y: float = self.alpha * self.dt / self._dy2

    def step(self, qdot: np.ndarray, fan_pwm: float = 0.5, edges: str = "dirichlet") -> np.ndarray:
        """Advance one time step of the heat diffusion simulation.

        Solves the 2D heat equation using explicit Euler with 5-point stencil
        Laplacian discretization. Includes convection cooling proportional to
        fan PWM and heat source terms.

        Args:
            qdot: Heat source field (ny, nx) array in W/m³
            fan_pwm: Fan PWM value [0, 1] scaling convection coefficient
            edges: Boundary condition type ("dirichlet" or "neumann")

        Returns:
            Updated temperature field (ny, nx) array

        Raises:
            ValueError: If qdot array dimensions don't match grid
            ValueError: If fan_pwm is outside [0, 1] range
            ValueError: If edges is not a valid boundary condition
        """
        if qdot.shape != (self.ny, self.nx):
            raise ValueError(f"qdot shape {qdot.shape} doesn't match grid ({self.ny}, {self.nx})")

        if not (0.0 <= fan_pwm <= 1.0):
            raise ValueError(f"fan_pwm must be in [0, 1], got {fan_pwm}")

        if edges not in ["dirichlet", "neumann"]:
            raise ValueError(f"edges must be 'dirichlet' or 'neumann', got '{edges}'")

        ny, nx = self.T.shape
        T = self.T

        # Discrete Laplacian (5-point stencil)
        T_up    = np.roll(T, -1, axis=0)
        T_down  = np.roll(T,  1, axis=0)
        T_left  = np.roll(T,  1, axis=1)
        T_right = np.roll(T, -1, axis=1)

        lap = (T_left - 2*T + T_right) * self._lap_coef_x \
            + (T_down - 2*T + T_up)     * self._lap_coef_y

        # Convection loss term proportional to (T - T_amb)
        h = self.h_base * (0.3 + 1.7*float(np.clip(fan_pwm, 0.0, 1.0)))
        conv = - (h * (T - self.t_amb) * self.dt) / self.rho_cp

        # Heat source term
        src = (qdot * self.dt) / self.rho_cp

        T_new = T + lap + conv + src

        # Boundary conditions
        if edges == "dirichlet":
            T_new[0, :]  = self.t_amb
            T_new[-1, :] = self.t_amb
            T_new[:, 0]  = self.t_amb
            T_new[:, -1] = self.t_amb
        elif edges == "neumann":
            # zero-flux: copy neighbor
            T_new[0, :]  = T_new[1, :]
            T_new[-1, :] = T_new[-2, :]
            T_new[:, 0]  = T_new[:, 1]
            T_new[:, -1] = T_new[:, -2]

        self.T = T_new
        return T_new.copy()
