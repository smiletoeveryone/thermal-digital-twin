
import numpy as np
from typing import Dict, Any, List, Tuple
from tqdm import tqdm
from .physics import Heat2D
from .workload import WorkloadField
from .sensors import SensorArray
from .controller import FanController

class Experiment:
    """Orchestrates the thermal digital twin simulation experiment.

    This class integrates all simulation components:
    - Physics model for heat diffusion
    - Workload generator for heat sources
    - Virtual sensors for temperature measurement
    - PID controller for fan speed regulation

    The experiment runs a time-stepped simulation and collects logs and frames
    for analysis and visualization.

    Attributes:
        cfg: Configuration dictionary
        model: Heat2D physics simulation instance
        work: WorkloadField heat source generator
        sensors: SensorArray virtual temperature sensors
        ctrl: FanController PID fan speed controller
        log: Dictionary containing time series data
        frames: List of temperature field snapshots
    """
    def __init__(self, cfg: Dict[str, Any]):
        """Initialize the experiment with configuration.

        Args:
            cfg: Configuration dictionary containing simulation parameters
        """
        self.cfg: Dict[str, Any] = cfg
        nx: int = cfg["grid"]["nx"]
        ny: int = cfg["grid"]["ny"]
        self.model: Heat2D = Heat2D(nx=nx, ny=ny,
                            dx=cfg["grid"]["dx"], dy=cfg["grid"]["dy"],
                            dt=cfg["sim"]["dt"], alpha=cfg["phys"]["alpha"],
                            h_base=cfg["phys"]["h_base"],
                            rho_cp=cfg["phys"]["rho_cp"],
                            t_amb=cfg["phys"]["t_amb"])

        self.work: WorkloadField = WorkloadField(ny=ny, nx=nx, seed=cfg["seed"])
        self.sensors: SensorArray = SensorArray(ny=ny, nx=nx, grid=cfg["sensors"]["grid"],
                                   noise_std=cfg["sensors"]["noise_std"], seed=cfg["seed"]+1)
        self.ctrl: FanController = FanController(target_peak=cfg["control"]["target_peak"],
                                  kp=cfg["control"]["kp"], ki=cfg["control"]["ki"],
                                  kd=cfg["control"]["kd"], pwm_rate_limit=cfg["control"]["pwm_rate_limit"])

        self.log: Dict[str, List[float]] = {"t": [], "pwm": [], "peak": [], "mean": [], "p95": []}
        self.frames: List[np.ndarray] = []  # for animation

    def run(self) -> Tuple[Dict[str, List[float]], List[np.ndarray]]:
        """Run the complete simulation experiment.

        Executes the time-stepped simulation for the configured duration,
        collecting temperature data, sensor readings, and control actions.

        Returns:
            Tuple of (log_dict, frames_list) where:
            - log_dict: Dictionary with time series data
            - frames_list: List of temperature field snapshots for animation
        """
        t_end: float = self.cfg["sim"]["t_end"]
        dt: float = self.cfg["sim"]["dt"]
        steps: int = int(t_end / dt)
        traffic: float = self.cfg["traffic"]["level"]

        for k in tqdm(range(steps), desc="Simulating", unit="step"):
            t: float = k * dt
            q: np.ndarray = self.work.qdot_at(t, traffic_level=traffic)

            # Model step with current PWM
            T: np.ndarray = self.model.step(q, fan_pwm=self.ctrl.prev_pwm)

            # Sensor stats
            stats: Dict[str, float] = self.sensors.stats(T)
            peak: float = float(np.max(T))

            # Control action
            pwm: float = self.ctrl.step(peak)

            # Log & frame
            self.log["t"].append(t)
            self.log["pwm"].append(pwm)
            self.log["peak"].append(peak)
            self.log["mean"].append(stats["mean"])
            self.log["p95"].append(stats["p95"])
            self.frames.append(T.copy())

        return self.log, self.frames
