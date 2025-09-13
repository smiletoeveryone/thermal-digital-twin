"""
GPU-Accelerated Enhanced Experiment with Memory Chip Integration

This module extends the basic thermal experiment to include GPU-accelerated
memory chip operations for maximum performance.
"""

import numpy as np
import cupy as cp
from typing import Dict, Any, List, Tuple, Optional
from tqdm import tqdm
from .physics_gpu import Heat2DGPU
from .workload import WorkloadField
from .sensors import SensorArray
from .controller import FanController
from .memory_chip_gpu import MemoryChipGPU, MemoryOperation


class MemoryEnhancedExperimentGPU:
    """
    GPU-accelerated enhanced thermal experiment with integrated memory chip simulation.

    This class combines GPU-accelerated thermal simulation with realistic memory
    chip operations, creating more accurate heat patterns based on actual
    DRAM behavior including:
    - Memory bank conflicts
    - Refresh operations
    - Read/write burst patterns
    - Row buffer management
    - Temperature-dependent performance

    All major computations are performed on GPU for maximum performance.

    Attributes:
        cfg: Configuration dictionary
        model: Heat2DGPU physics simulation instance
        work: WorkloadField heat source generator
        sensors: SensorArray virtual temperature sensors
        ctrl: FanController PID fan speed controller
        memory_chip: MemoryChipGPU simulation instance
        log: Dictionary containing time series data
        frames: List of temperature field snapshots
        memory_log: Dictionary containing memory-specific data
        use_gpu: Whether to use GPU acceleration
    """

    def __init__(self, cfg: Dict[str, Any], use_gpu: bool = True, gpu_device: int = 0):
        """Initialize the GPU-accelerated enhanced experiment.

        Args:
            cfg: Configuration dictionary containing simulation parameters
            use_gpu: Whether to use GPU acceleration
            gpu_device: GPU device ID to use
        """
        self.cfg: Dict[str, Any] = cfg
        self.use_gpu = use_gpu
        self.gpu_device = gpu_device

        if use_gpu:
            with cp.cuda.Device(gpu_device):
                self._initialize_gpu_components(cfg)
        else:
            self._initialize_cpu_components(cfg)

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

    def _initialize_gpu_components(self, cfg: Dict[str, Any]):
        """Initialize GPU-accelerated components."""
        nx: int = cfg["grid"]["nx"]
        ny: int = cfg["grid"]["ny"]

        self.model: Heat2DGPU = Heat2DGPU(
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
        self.memory_chip: MemoryChipGPU = MemoryChipGPU(
            num_banks=memory_config.get("num_banks", 8),
            rows_per_bank=memory_config.get("rows_per_bank", 32768),
            cols_per_bank=memory_config.get("cols_per_bank", 1024),
            chip_temp=cfg["phys"]["t_amb"],
            voltage=memory_config.get("voltage", 1.2),
            frequency=memory_config.get("frequency", 1600e6)
        )

    def _initialize_cpu_components(self, cfg: Dict[str, Any]):
        """Initialize CPU components for comparison."""
        from .physics import Heat2D
        from .memory_chip import MemoryChip

        nx: int = cfg["grid"]["nx"]
        ny: int = cfg["grid"]["ny"]

        self.model = Heat2D(
            nx=nx, ny=ny,
            dx=cfg["grid"]["dx"], dy=cfg["grid"]["dy"],
            dt=cfg["sim"]["dt"], alpha=cfg["phys"]["alpha"],
            h_base=cfg["phys"]["h_base"],
            rho_cp=cfg["phys"]["rho_cp"],
            t_amb=cfg["phys"]["t_amb"]
        )

        self.work = WorkloadField(ny=ny, nx=nx, seed=cfg["seed"])
        self.sensors = SensorArray(
            ny=ny, nx=nx, grid=cfg["sensors"]["grid"],
            noise_std=cfg["sensors"]["noise_std"], seed=cfg["seed"]+1
        )
        self.ctrl = FanController(
            target_peak=cfg["control"]["target_peak"],
            kp=cfg["control"]["kp"], ki=cfg["control"]["ki"],
            kd=cfg["control"]["kd"], pwm_rate_limit=cfg["control"]["pwm_rate_limit"]
        )

        # Initialize memory chip
        memory_config = cfg.get("memory", {})
        self.memory_chip = MemoryChip(
            num_banks=memory_config.get("num_banks", 8),
            rows_per_bank=memory_config.get("rows_per_bank", 32768),
            cols_per_bank=memory_config.get("cols_per_bank", 1024),
            chip_temp=cfg["phys"]["t_amb"],
            voltage=memory_config.get("voltage", 1.2),
            frequency=memory_config.get("frequency", 1600e6)
        )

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
        # Memory heat map is in milliwatts (mW), convert to watts (W)
        memory_heat_watts = memory_heat_map * 1e-3

        # Convert power (W) to volumetric heat flux (W/m³)
        # Use a more realistic approach: distribute memory heat over the memory region
        # without extreme scaling that causes numerical instability

        ny, nx = traditional_q.shape
        combined_q = traditional_q.copy()

        # Define memory chip region (center portion)
        mem_start_y = ny // 4
        mem_end_y = 3 * ny // 4
        mem_start_x = nx // 4
        mem_end_x = 3 * nx // 4

        # Calculate memory region area in physical units
        dx = self.cfg["grid"]["dx"]  # meters
        dy = self.cfg["grid"]["dy"]  # meters
        memory_area = (mem_end_y - mem_start_y) * (mem_end_x - mem_start_x) * dx * dy  # m²

        # Assume memory chip thickness of 1mm (more realistic for thermal modeling)
        memory_thickness = 1e-3  # m
        memory_volume = memory_area * memory_thickness  # m³

        # Get total memory power
        total_memory_power = np.sum(memory_heat_watts)  # Total power in watts

        # Convert to average volumetric heat flux over memory region
        if memory_volume > 0:
            memory_heat_flux_avg = total_memory_power / memory_volume
        else:
            memory_heat_flux_avg = 0

        # Apply uniform heat flux to memory region
        # Scale down to reasonable levels to avoid numerical instability
        scaling_factor = 1e-6  # Empirical scaling to match traditional heat levels
        combined_q[mem_start_y:mem_end_y, mem_start_x:mem_end_x] += memory_heat_flux_avg * scaling_factor

        return combined_q

    def run(self) -> Tuple[Dict[str, List[float]], List[np.ndarray], Dict[str, List[Any]]]:
        """Run the GPU-accelerated enhanced simulation experiment.

        Returns:
            Tuple of (thermal_log, frames, memory_log) where:
            - thermal_log: Dictionary with thermal time series data
            - frames: List of temperature field snapshots
            - memory_log: Dictionary with memory-specific data
        """
        import time
        import logging
        
        # Set up logging
        logging.basicConfig(
            filename=f'simulation_log_{int(time.time())}.txt',
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s'
        )
        
        t_end: float = self.cfg["sim"]["t_end"]
        dt: float = self.cfg["sim"]["dt"]
        steps: int = int(t_end / dt)
        traffic: float = self.cfg["traffic"]["level"]

        device_info = f"GPU {self.gpu_device}" if self.use_gpu else "CPU"
        print(f"🔥 Running Enhanced Thermal Simulation with Memory Chip ({device_info})")
        print(f"   Memory banks: {self.memory_chip.num_banks}")
        print(f"   Memory size: {self.memory_chip.rows_per_bank}x{self.memory_chip.cols_per_bank}")
        print(f"   Total steps: {steps}")
        print(f"   Simulation time: {t_end} seconds")
        
        logging.info(f"Starting simulation: {steps} steps, {t_end}s total time")
        
        start_time = time.time()
        last_log_time = start_time
        last_checkpoint_time = start_time
        
        try:
            for k in tqdm(range(steps), desc="Simulating", unit="step"):
                t: float = k * dt
                
                # Periodic detailed logging every 1000 steps
                if k % 1000 == 0 and k > 0:
                    current_time = time.time()
                    elapsed = current_time - start_time
                    steps_per_sec = k / elapsed
                    
                    # Log thermal stats
                    if self.log["peak"]:
                        current_peak = self.log["peak"][-1]
                        current_mean = self.log["mean"][-1]
                        current_pwm = self.log["pwm"][-1]
                        
                        print(f"\n📊 Progress: Step {k}/{steps} ({k/steps*100:.1f}%)")
                        print(f"   Time elapsed: {elapsed:.1f}s")
                        print(f"   Performance: {steps_per_sec:.2f} steps/sec")
                        print(f"   Peak temp: {current_peak:.2f}°C")
                        print(f"   Mean temp: {current_mean:.2f}°C")
                        print(f"   Fan PWM: {current_pwm:.3f}")
                        
                        # Memory stats
                        if self.memory_log["chip_temp"]:
                            mem_temp = self.memory_log["chip_temp"][-1]
                            total_ops = self.memory_log["total_ops"][-1]
                            print(f"   Memory temp: {mem_temp:.2f}°C")
                            print(f"   Total ops: {total_ops}")
                        
                        logging.info(f"Step {k}: Peak={current_peak:.2f}°C, Mean={current_mean:.2f}°C, "
                                   f"MemTemp={mem_temp:.2f}°C, Ops={total_ops}, Performance={steps_per_sec:.2f} steps/sec")
                    
                    # Checkpoint save every 5000 steps
                    if k % 5000 == 0:
                        checkpoint_elapsed = current_time - last_checkpoint_time
                        print(f"💾 Checkpoint at step {k} (took {checkpoint_elapsed:.1f}s)")
                        self._save_checkpoint(k)
                        last_checkpoint_time = current_time
                
                # Generate traditional workload
                traditional_q: np.ndarray = self.work.qdot_at(t, traffic_level=traffic)

                # Generate memory workload and process operations
                memory_workload = self._generate_memory_workload(t, traffic)
                for op in memory_workload:
                    self.memory_chip.schedule_operation(op)

                completed_ops = self.memory_chip.process_operations(t)

                # Get memory heat map
                if self.use_gpu:
                    memory_heat_map = self.memory_chip.get_heat_map_cpu()  # Convert to CPU for combination
                else:
                    memory_heat_map = self.memory_chip.get_heat_map()

                # Combine heat sources
                combined_q = self._combine_heat_sources(traditional_q, memory_heat_map)

                # Thermal simulation step
                if self.use_gpu:
                    T_gpu = self.model.step(combined_q, fan_pwm=self.ctrl.prev_pwm)
                    T = self.model.get_temperature_cpu()  # Convert to CPU for sensors
                else:
                    T = self.model.step(combined_q, fan_pwm=self.ctrl.prev_pwm)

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

        except Exception as e:
            logging.error(f"Simulation failed at step {k}: {str(e)}")
            print(f"\n❌ Simulation failed at step {k}: {str(e)}")
            # Save partial results
            self._save_checkpoint(k, error=True)
            raise
        
        total_time = time.time() - start_time
        print(f"\n✅ Enhanced simulation completed in {total_time:.1f} seconds!")
        print(".2f")
        logging.info(f"Simulation completed successfully in {total_time:.1f}s")
        
        print("📊 Final Memory Statistics:")
        final_mem_stats = self.memory_chip.get_performance_stats()
        print(f"   - Total memory operations: {final_mem_stats['total_operations']}")
        print(f"   - Memory chip temperature: {final_mem_stats['chip_temperature']:.1f}°C")
        print(f"   - Bank conflicts: {final_mem_stats['bank_conflicts']}")
        print(f"   - Read/Write ratio: {final_mem_stats['read_operations']}/{final_mem_stats['write_operations']}")

        return self.log, self.frames, self.memory_log

    def _save_checkpoint(self, step: int, error: bool = False) -> None:
        """Save simulation checkpoint for recovery.
        
        Args:
            step: Current simulation step
            error: Whether this is an error checkpoint
        """
        import pickle
        import os
        
        checkpoint_dir = "checkpoints"
        os.makedirs(checkpoint_dir, exist_ok=True)
        
        checkpoint_data = {
            "step": step,
            "log": self.log,
            "memory_log": self.memory_log,
            "frames": self.frames,
            "error": error
        }
        
        filename = f"{checkpoint_dir}/checkpoint_step_{step}{'_error' if error else ''}.pkl"
        with open(filename, 'wb') as f:
            pickle.dump(checkpoint_data, f)
        
        print(f"💾 Checkpoint saved: {filename}")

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
