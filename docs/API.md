# Thermal Digital Twin - API Reference

## Core Classes

### Experiment

Main class for orchestrating thermal simulations.

#### Constructor

```python
Experiment(cfg: Dict[str, Any])
```

**Parameters:**
- `cfg`: Configuration dictionary

**Example:**
```python
from twin.experiment import Experiment
import json

with open('configs/default.json', 'r') as f:
    config = json.load(f)

exp = Experiment(config)
```

#### Methods

##### run()

Execute the complete simulation experiment.

```python
run() -> Tuple[Dict[str, List[float]], List[np.ndarray]]
```

**Returns:**
- `log`: Dictionary containing time series data
- `frames`: List of temperature field snapshots

**Example:**
```python
log, frames = exp.run()

print(f"Simulation time: {log['t'][-1]:.2f}s")
print(f"Peak temperature: {max(log['peak']):.2f}°C")
```

### Heat2D

Physics model implementing 2D heat diffusion with convection cooling.

#### Constructor

```python
Heat2D(nx: int, ny: int, dx: float, dy: float, dt: float,
       alpha: float, h_base: float, rho_cp: float, t_amb: float)
```

**Parameters:**
- `nx`: Grid points in x-direction
- `ny`: Grid points in y-direction
- `dx`: Grid spacing in x-direction (m)
- `dy`: Grid spacing in y-direction (m)
- `dt`: Time step (s)
- `alpha`: Thermal diffusivity (m²/s)
- `h_base`: Base convection coefficient (W/m²K)
- `rho_cp`: Volumetric heat capacity (J/m³K)
- `t_amb`: Ambient temperature (°C)

#### Methods

##### step()

Advance simulation by one time step.

```python
step(q: np.ndarray, fan_pwm: float) -> np.ndarray
```

**Parameters:**
- `q`: Heat source array (W/m³)
- `fan_pwm`: Fan PWM value (0-1)

**Returns:**
- Temperature field array

**Example:**
```python
# Create heat source
q = np.zeros((ny, nx))
q[ny//2, nx//2] = 1e6  # Heat source at center

# Step simulation
T = model.step(q, fan_pwm=0.5)
```

### WorkloadField

Generates spatiotemporal heat source patterns.

#### Constructor

```python
WorkloadField(ny: int, nx: int, seed: int = 42)
```

**Parameters:**
- `ny`: Grid points in y-direction
- `nx`: Grid points in x-direction
- `seed`: Random seed for reproducibility

#### Methods

##### qdot_at()

Generate heat source pattern at given time.

```python
qdot_at(t: float, traffic_level: float = 1.0) -> np.ndarray
```

**Parameters:**
- `t`: Time (s)
- `traffic_level`: Scaling factor for heat generation

**Returns:**
- Heat source array (W/m³)

**Example:**
```python
workload = WorkloadField(ny=64, nx=64)
q = workload.qdot_at(t=5.0, traffic_level=2.0)
```

### SensorArray

Virtual temperature sensors with noise.

#### Constructor

```python
SensorArray(ny: int, nx: int, grid: int, noise_std: float, seed: int = 42)
```

**Parameters:**
- `ny`: Grid points in y-direction
- `nx`: Grid points in x-direction
- `grid`: Number of sensors per dimension
- `noise_std`: Sensor noise standard deviation (°C)
- `seed`: Random seed

#### Methods

##### read()

Read temperatures from all sensors.

```python
read(T: np.ndarray) -> np.ndarray
```

**Parameters:**
- `T`: Temperature field array

**Returns:**
- Sensor readings array

**Example:**
```python
sensors = SensorArray(ny=64, nx=64, grid=8, noise_std=0.5)
readings = sensors.read(T)
print(f"Average sensor reading: {np.mean(readings):.2f}°C")
```

##### stats()

Compute statistics of sensor readings.

```python
stats(T: np.ndarray) -> Dict[str, float]
```

**Parameters:**
- `T`: Temperature field array

**Returns:**
- Dictionary with 'mean', 'std', 'min', 'max', 'p95' statistics

**Example:**
```python
stats = sensors.stats(T)
print(f"Peak temperature: {stats['max']:.2f}°C")
print(f"95th percentile: {stats['p95']:.2f}°C")
```

### FanController

PID controller for fan speed regulation.

#### Constructor

```python
FanController(target_peak: float, kp: float, ki: float, kd: float,
              pwm_rate_limit: float = 0.1)
```

**Parameters:**
- `target_peak`: Target peak temperature (°C)
- `kp`: Proportional gain
- `ki`: Integral gain
- `kd`: Derivative gain
- `pwm_rate_limit`: Maximum PWM change per second

#### Methods

##### step()

Compute control action based on current temperature.

```python
step(peak_temp: float) -> float
```

**Parameters:**
- `peak_temp`: Current peak temperature (°C)

**Returns:**
- PWM value (0-1)

**Example:**
```python
controller = FanController(target_peak=75.0, kp=0.1, ki=0.01, kd=0.05)
pwm = controller.step(peak_temp=80.0)
print(f"Fan PWM: {pwm:.3f}")
```

## Visualization Functions

### animate_temperature()

Create animated GIF of temperature evolution.

```python
animate_temperature(frames: List[np.ndarray], log: Dict[str, List[float]],
                   out_gif_path: str = "outputs/thermal_dt_sim.gif",
                   fps: int = 20) -> str
```

**Parameters:**
- `frames`: List of temperature field snapshots
- `log`: Dictionary with time series data
- `out_gif_path`: Output GIF file path
- `fps`: Frames per second

**Returns:**
- Path to created GIF file

**Example:**
```python
from twin.viz import animate_temperature

gif_path = animate_temperature(frames, log, fps=30)
print(f"Animation saved: {gif_path}")
```

### plot_summary()

Create summary plots of simulation results.

```python
plot_summary(log: Dict[str, List[float]],
            out_plot_path: str = "outputs/summary_plots.png") -> str
```

**Parameters:**
- `log`: Dictionary with time series data
- `out_plot_path`: Output plot file path

**Returns:**
- Path to created plot file

**Example:**
```python
from twin.viz import plot_summary

plot_path = plot_summary(log)
print(f"Summary plots saved: {plot_path}")
```

## Utility Functions

### Configuration Loading

```python
import json

def load_config(config_path: str) -> Dict[str, Any]:
    """Load configuration from JSON file."""
    with open(config_path, 'r', encoding='utf-8') as f:
        return json.load(f)

# Usage
config = load_config('configs/default.json')
```

### Log Analysis

```python
import numpy as np

def analyze_simulation(log: Dict[str, List[float]]) -> Dict[str, float]:
    """Analyze simulation results."""
    t = np.array(log['t'])
    peak = np.array(log['peak'])
    pwm = np.array(log['pwm'])

    return {
        'duration': t[-1] - t[0],
        'max_temp': np.max(peak),
        'avg_temp': np.mean(peak),
        'temp_std': np.std(peak),
        'avg_pwm': np.mean(pwm),
        'pwm_variation': np.std(pwm)
    }

# Usage
analysis = analyze_simulation(log)
print(f"Maximum temperature: {analysis['max_temp']:.2f}°C")
```

## Error Handling

All classes include comprehensive error handling:

### ValueError
Raised for invalid parameter values:
```python
# Invalid grid dimensions
Heat2D(nx=-1, ny=64, ...)  # Raises ValueError
```

### KeyError
Raised for missing configuration keys:
```python
# Missing required config
Experiment({})  # Raises KeyError
```

### OSError
Raised for file system errors:
```python
# Permission denied
animate_temperature(frames, log, "/root/output.gif")  # May raise OSError
```

## Type Hints

All functions and methods include comprehensive type hints:

```python
from typing import Dict, List, Any, Tuple, Optional
import numpy as np

def process_data(data: Dict[str, List[float]],
                threshold: Optional[float] = None) -> Tuple[np.ndarray, Dict[str, float]]:
    # Function implementation
    pass
```

## Examples

### Complete Simulation Script

```python
#!/usr/bin/env python3
"""
Complete thermal digital twin simulation example.
"""

import json
from twin.experiment import Experiment
from twin.viz import animate_temperature, plot_summary

def main():
    # Load configuration
    with open('configs/default.json', 'r') as f:
        config = json.load(f)

    # Create and run experiment
    exp = Experiment(config)
    log, frames = exp.run()

    # Generate outputs
    animate_temperature(frames, log)
    plot_summary(log)

    # Print summary
    print("Simulation completed!")
    print(f"Duration: {log['t'][-1]:.2f} seconds")
    print(f"Peak temperature: {max(log['peak']):.2f}°C")
    print(f"Average PWM: {sum(log['pwm'])/len(log['pwm']):.3f}")

if __name__ == "__main__":
    main()
```

### Custom Configuration Builder

```python
from twin.experiment import Experiment
from twin.viz import animate_temperature

def create_custom_config(base_config: Dict[str, Any],
                        target_temp: float = 75.0,
                        grid_size: int = 64) -> Dict[str, Any]:
    """Create custom configuration."""
    config = base_config.copy()

    # Update grid
    config['grid']['nx'] = grid_size
    config['grid']['ny'] = grid_size

    # Update control
    config['control']['target_peak'] = target_temp

    return config

# Usage
base_config = load_config('configs/default.json')
custom_config = create_custom_config(base_config, target_temp=70.0, grid_size=128)

exp = Experiment(custom_config)
log, frames = exp.run()
animate_temperature(frames, log, "outputs/custom_simulation.gif")
```

## Performance Considerations

### Memory Usage
- Grid size directly affects memory consumption
- Large animations require significant RAM
- Consider using smaller grids for memory-constrained systems

### Computation Time
- Simulation time scales with grid size and time steps
- PID control adds minimal computational overhead
- Visualization is typically the most time-consuming step

### Optimization Tips
```python
# Fast simulation
config = {
    'grid': {'nx': 32, 'ny': 32},
    'sim': {'dt': 0.1},
    'sensors': {'grid': 4}
}

# High accuracy
config = {
    'grid': {'nx': 128, 'ny': 128},
    'sim': {'dt': 0.01},
    'sensors': {'grid': 16, 'noise_std': 0.1}
}
```

## Thread Safety

The simulation classes are not thread-safe. For parallel execution:

```python
import multiprocessing as mp

def run_simulation(config):
    exp = Experiment(config)
    return exp.run()

# Parallel execution
configs = [config1, config2, config3]
with mp.Pool() as pool:
    results = pool.map(run_simulation, configs)
```

## Extensibility

### Custom Physics Models

```python
class CustomHeatModel:
    def __init__(self, config):
        self.config = config

    def step(self, q, fan_pwm):
        # Custom physics implementation
        return custom_heat_equation(q, fan_pwm, self.config)
```

### Custom Controllers

```python
class AdvancedController:
    def __init__(self, config):
        self.setpoint = config['target_peak']
        self.history = []

    def step(self, temperature):
        # Advanced control algorithm
        self.history.append(temperature)
        return advanced_control_algorithm(temperature, self.history)
```

## Version Compatibility

- **Python**: 3.8+
- **NumPy**: 1.20+
- **Matplotlib**: 3.5+
- **Pillow**: Compatible with Matplotlib

## See Also

- [Installation Guide](INSTALLATION.md)
- [Usage Guide](USAGE.md)
- [Configuration Guide](CONFIGURATION.md)
- [Contributing Guidelines](../CONTRIBUTING.md)