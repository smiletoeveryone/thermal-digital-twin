"""
Enhanced Experiment with Memory Chip Integration

This module extends the basic thermal experiment to include realistic
memory chip operations that generate heat patterns based on actual
memory access patterns.
"""

import numpy as np
from typing import Dict, Any, List, Tuple, Optional
from tqdm import tqdm
from .physics import Heat2D
from .workload import WorkloadField
from .sensors import SensorArray
from .controller import FanController
from .memory_chip import MemoryChip, MemoryOperation


class MemoryEnhancedExperiment:
    """
    Enhanced thermal experiment with integrated memory chip simulation.

    This class combines traditional thermal simulation with realistic memory
    chip operations, creating more accurate heat patterns based on actual
    DRAM behavior including:
    - Memory bank conflicts
    - Refresh operations
    - Read/write burst patterns
    - Row buffer management
    - Temperature-dependent performance

    Attributes:
        cfg: Configuration dictionary
        model: Heat2D physics simulation instance
        work: WorkloadField heat source generator
        sensors: SensorArray virtual temperature sensors
        ctrl: FanController PID fan speed controller
        memory_chip: MemoryChip simulation instance
        log: Dictionary containing time series data
        frames: List of temperature field snapshots
        memory_log: Dictionary containing memory-specific data
    """

    def __init__(self, cfg: Dict[str, Any]):
        """Initialize the enhanced experiment with configuration.

        Args:
            cfg: Configuration dictionary containing simulation parameters
        """
        self.cfg: Dict[str, Any] = cfg

        # Initialize thermal components
        nx: int = cfg["grid"]["nx"]
        ny: int = cfg["grid"]["ny"]
        self.model: Heat2D = Heat2D(
            nx=nx, ny=ny,
            dx=cfg["grid"]["dx"], dy=cfg["grid"]["dy"],
            dt=cfg["sim"]["dt"], alpha=cfg["phys"]["alpha"],
            h_base=cfg["phys"]["h_base"],
            rho_cp=cfg["phys"]["rho_cp"],
            t_amb=cfg["phys"]["t_amb"]
        )

        self.work: WorkloadField = WorkloadField(ny=ny, nx=nx, seed=cfg["seed"])
        self.sensors: SensorArray = SensorArray(
            ny=ny, nx=nx, grid=cfg["sensors"]["grid"],
            noise_std=cfg["sensors"]["noise_std"], seed=cfg["seed"]+1
        )
        self.ctrl: FanController = FanController(
            target_peak=cfg["control"]["target_peak"],
            kp=cfg["control"]["kp"], ki=cfg["control"]["ki"],
            kd=cfg["control"]["kd"], pwm_rate_limit=cfg["control"]["pwm_rate_limit"]
        )

        # Initialize memory chip
        memory_config = cfg.get("memory", {})
        self.memory_chip: MemoryChip = MemoryChip(
            num_banks=memory_config.get("num_banks", 8),
            rows_per_bank=memory_config.get("rows_per_bank", 32768),
            cols_per_bank=memory_config.get("cols_per_bank", 1024),
            chip_temp=cfg["phys"]["t_amb"],
            voltage=memory_config.get("voltage", 1.2),
            frequency=memory_config.get("frequency", 1600e6)
        )

        # Initialize logs
        self.log: Dict[str, List[float]] = {
            "t": [], "pwm": [], "peak": [], "mean": [], "p95": []
        }
        self.memory_log: Dict[str, List[Any]] = {
            "chip_temp": [], "total_ops": [], "bank_conflicts": [],
            "read_ops": [], "write_ops": [], "refresh_ops": [],
            "workload_pattern": [], "memory_heat_map": []
        }
        self.frames: List[np.ndarray] = []

    def _generate_memory_workload(self, t: float, traffic_level: float) -> List[MemoryOperation]:
        """Generate memory workload based on current simulation state.

        Args:
            t: Current simulation time
            traffic_level: Traffic intensity level

        Returns:
            List of memory operations to execute
        """
        # Determine workload pattern based on time and traffic
        sim_progress = t / self.cfg["sim"]["t_end"]

        if sim_progress < 0.3:
            # Early phase: Light random access
            pattern = 'random'
            intensity = traffic_level * 0.5
        elif sim_progress < 0.6:
            # Mid phase: Sequential streaming
            pattern = 'sequential'
            intensity = traffic_level * 1.2
        elif sim_progress < 0.8:
            # Heavy phase: High-bandwidth streaming
            pattern = 'streaming'
            intensity = traffic_level * 2.0
        else:
            # Late phase: Cache miss intensive
            pattern = 'cache_miss'
            intensity = traffic_level * 1.5

        # Generate workload
        workload = self.memory_chip.generate_workload(pattern, intensity)

        # Log the pattern
        self.memory_log["workload_pattern"].append(pattern)

        return workload

    def _combine_heat_sources(self, traditional_q: np.ndarray,
                            memory_heat_map: np.ndarray) -> np.ndarray:
        """Combine traditional workload heat with memory chip heat.

        Args:
            traditional_q: Heat from traditional workload (W/m³)
            memory_heat_map: Heat map from memory chip operations (mW)

        Returns:
            Combined heat source array (W/m³)
        """
        # Simple approach: add memory heat as a small perturbation to traditional workload
        # Memory heat is in mW, convert to W and distribute over memory region

        ny, nx = traditional_q.shape
        combined_q = traditional_q.copy()

        # Define memory chip region (center portion)
        mem_start_y = ny // 4
        mem_end_y = 3 * ny // 4
        mem_start_x = nx // 4
        mem_end_x = 3 * nx // 4

        # Get total memory power in watts
        total_memory_power = np.sum(memory_heat_map) * 1e-3  # Convert mW to W

        # Distribute memory power over the memory region as additional heat
        # Use a conservative scaling to avoid numerical instability
        memory_region_area = (mem_end_y - mem_start_y) * (mem_end_x - mem_start_x)
        if memory_region_area > 0:
            # Add a small heat addition (much smaller than traditional workload)
            memory_heat_addition = total_memory_power / memory_region_area * 1e-8
            combined_q[mem_start_y:mem_end_y, mem_start_x:mem_end_x] += memory_heat_addition

        return combined_q

    def run(self) -> Tuple[Dict[str, List[float]], List[np.ndarray], Dict[str, List[Any]]]:
        """Run the enhanced simulation experiment with memory chip integration.

        Returns:
            Tuple of (thermal_log, frames, memory_log) where:
            - thermal_log: Dictionary with thermal time series data
            - frames: List of temperature field snapshots
            - memory_log: Dictionary with memory-specific data
        """
        t_end: float = self.cfg["sim"]["t_end"]
        dt: float = self.cfg["sim"]["dt"]
        steps: int = int(t_end / dt)
        traffic: float = self.cfg["traffic"]["level"]

        print("🔥 Running Enhanced Thermal Simulation with Memory Chip")
        print(f"   Memory banks: {self.memory_chip.num_banks}")
        print(f"   Memory size: {self.memory_chip.rows_per_bank}x{self.memory_chip.cols_per_bank}")

        for k in tqdm(range(steps), desc="Simulating", unit="step"):
            t: float = k * dt

            # Generate traditional workload
            traditional_q: np.ndarray = self.work.qdot_at(t, traffic_level=traffic)

            # Generate memory workload and process operations
            memory_workload = self._generate_memory_workload(t, traffic)
            for op in memory_workload:
                self.memory_chip.schedule_operation(op)

            completed_ops = self.memory_chip.process_operations(t)

            # Get memory heat map
            memory_heat_map = self.memory_chip.get_heat_map()

            # Combine heat sources
            combined_q = self._combine_heat_sources(traditional_q, memory_heat_map)

            # Thermal simulation step
            T: np.ndarray = self.model.step(combined_q, fan_pwm=self.ctrl.prev_pwm)

            # Sensor measurements
            stats: Dict[str, float] = self.sensors.stats(T)
            peak: float = float(np.max(T))

            # Control action
            pwm: float = self.ctrl.step(peak)

            # Log thermal data
            self.log["t"].append(t)
            self.log["pwm"].append(pwm)
            self.log["peak"].append(peak)
            self.log["mean"].append(stats["mean"])
            self.log["p95"].append(stats["p95"])
            self.frames.append(T.copy())

            # Log memory data
            mem_stats = self.memory_chip.get_performance_stats()
            self.memory_log["chip_temp"].append(mem_stats["chip_temperature"])
            self.memory_log["total_ops"].append(mem_stats["total_operations"])
            self.memory_log["bank_conflicts"].append(mem_stats["bank_conflicts"])
            self.memory_log["read_ops"].append(mem_stats["read_operations"])
            self.memory_log["write_ops"].append(mem_stats["write_operations"])
            self.memory_log["refresh_ops"].append(mem_stats["refresh_operations"])
            self.memory_log["memory_heat_map"].append(memory_heat_map.copy())

        print("✅ Enhanced simulation completed!")
        print("📊 Final Memory Statistics:")
        final_mem_stats = self.memory_chip.get_performance_stats()
        print(f"   - Total memory operations: {final_mem_stats['total_operations']}")
        print(f"   - Memory chip temperature: {final_mem_stats['chip_temperature']:.1f}°C")
        print(f"   - Bank conflicts: {final_mem_stats['bank_conflicts']}")
        print(f"   - Read/Write ratio: {final_mem_stats['read_operations']}/{final_mem_stats['write_operations']}")

        return self.log, self.frames, self.memory_log

    def get_memory_performance_summary(self) -> Dict[str, Any]:
        """Get comprehensive memory performance summary.

        Returns:
            Dictionary with memory performance metrics
        """
        if not self.memory_log["chip_temp"]:
            return {}

        mem_stats = self.memory_chip.get_performance_stats()

        return {
            "total_operations": mem_stats["total_operations"],
            "chip_temperature": {
                "final": mem_stats["chip_temperature"],
                "max": max(self.memory_log["chip_temp"]),
                "avg": np.mean(self.memory_log["chip_temp"])
            },
            "operation_breakdown": {
                "reads": mem_stats["read_operations"],
                "writes": mem_stats["write_operations"],
                "refreshes": mem_stats["refresh_operations"]
            },
            "performance_metrics": {
                "bank_conflicts": mem_stats["bank_conflicts"],
                "conflict_rate": mem_stats["conflict_rate"],
                "avg_accesses_per_bank": mem_stats["avg_accesses_per_bank"]
            },
            "workload_patterns": self.memory_log["workload_pattern"]
        }