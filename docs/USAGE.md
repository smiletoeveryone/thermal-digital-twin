# Thermal Digital Twin - Usage Guide

## Quick Start

### Basic Simulation

Run the default simulation:

```bash
python main.py
```

This command will:
1. Load configuration from `configs/default.json`
2. Run thermal simulation for 15 seconds
3. Save logs to `outputs/logs.npz`
4. Generate animation as `outputs/thermal_dt_sim.gif`
5. Generate summary plots as `outputs/summary_plots.png`

### Custom Configuration

Run with custom configuration:

```bash
python main.py --config configs/my_config.json
```

## Command Line Options

```bash
python main.py [OPTIONS]

Options:
  --config PATH    Path to configuration file (default: configs/default.json)
  --help           Show help message
```

## Output Files

### Log File (`outputs/logs.npz`)

Contains time series data saved in NumPy compressed format:

| Variable | Description | Units |
|----------|-------------|-------|
| `t` | Time stamps | seconds |
| `pwm` | Fan PWM values | 0-1 |
| `peak` | Peak temperatures | °C |
| `mean` | Mean temperatures | °C |
| `p95` | 95th percentile temperatures | °C |

Load logs in Python:
```python
import numpy as np

# Load log data
data = np.load('outputs/logs.npz')
time = data['t']
peak_temp = data['peak']
pwm_values = data['pwm']
```

### Animation (`outputs/thermal_dt_sim.gif`)

Animated GIF showing:
- Temperature field as heatmap
- Time progression
- Peak temperature
- Fan PWM value

### Summary Plots (`outputs/summary_plots.png`)

Multi-panel plot containing:
- Temperature evolution (peak, mean, 95th percentile)
- Fan PWM control signal
- Temperature distribution histogram
- Control performance analysis

## Advanced Usage

### Python API Usage

```python
from twin.experiment import Experiment
import json

# Load configuration
with open('configs/default.json', 'r') as f:
    config = json.load(f)

# Create and run experiment
exp = Experiment(config)
log, frames = exp.run()

# Access results
print(f"Simulation completed in {log['t'][-1]:.2f} seconds")
print(f"Peak temperature: {max(log['peak']):.2f}°C")
```

### Custom Workload Patterns

Modify `configs/default.json` to create custom heat patterns:

```json
{
  "traffic": {
    "level": 2.0
  }
}
```

Higher traffic levels create more intense heat patterns.

### Sensor Configuration

Adjust sensor parameters:

```json
{
  "sensors": {
    "grid": 8,
    "noise_std": 0.5
  }
}
```

- `grid`: Number of sensors per dimension (higher = more sensors)
- `noise_std`: Sensor noise standard deviation in °C

### Control Tuning

Fine-tune PID controller:

```json
{
  "control": {
    "target_peak": 75.0,
    "kp": 0.1,
    "ki": 0.01,
    "kd": 0.05,
    "pwm_rate_limit": 0.1
  }
}
```

## Performance Optimization

### Speed Optimization

For faster simulations:
- Reduce grid size (`nx`, `ny`)
- Increase time step (`dt`)
- Reduce animation frames

```json
{
  "grid": {"nx": 32, "ny": 32},
  "sim": {"dt": 0.1},
  "viz": {"fps": 10}
}
```

### Memory Optimization

For memory-constrained systems:
- Use smaller grid
- Disable animation generation
- Reduce sensor count

### Quality Optimization

For higher accuracy:
- Increase grid resolution
- Decrease time step
- Add more sensors
- Reduce noise level

## Batch Processing

Run multiple simulations:

```bash
#!/bin/bash
# Run simulations with different configurations

configs=("config1.json" "config2.json" "config3.json")

for config in "${configs[@]}"; do
    echo "Running simulation with $config..."
    python main.py --config "configs/$config"

    # Rename outputs
    mv outputs/thermal_dt_sim.gif "outputs/sim_${config%.json}.gif"
    mv outputs/summary_plots.png "outputs/plots_${config%.json}.png"
done
```

## Visualization Options

### Custom Animation

```python
from twin.viz import animate_temperature

# Custom animation parameters
gif_path = animate_temperature(
    frames=frames,
    log=log,
    out_gif_path="outputs/custom_animation.gif",
    fps=30  # Higher frame rate
)
```

### Summary Plot Customization

```python
from twin.viz import plot_summary

# Generate summary plots
plot_path = plot_summary(
    log=log,
    out_plot_path="outputs/custom_summary.png"
)
```

## Troubleshooting

### Common Issues

#### Simulation Runs Too Slowly
- Reduce grid dimensions
- Increase time step
- Check system resources

#### Memory Errors
- Reduce grid size
- Disable animation
- Close other applications

#### No Output Files Generated
- Check write permissions
- Verify output directory exists
- Check configuration file syntax

#### Animation Quality Issues
- Adjust matplotlib backend
- Update matplotlib version
- Check system graphics drivers

### Debug Mode

Enable detailed logging:

```python
import logging
logging.basicConfig(level=logging.DEBUG)

# Run simulation with debug output
exp = Experiment(config)
log, frames = exp.run()
```

## Examples

### Example 1: High-Temperature Scenario

```json
{
  "control": {
    "target_peak": 85.0
  },
  "traffic": {
    "level": 3.0
  }
}
```

### Example 2: Precise Control

```json
{
  "control": {
    "kp": 0.05,
    "ki": 0.005,
    "kd": 0.02,
    "pwm_rate_limit": 0.05
  },
  "sensors": {
    "grid": 12,
    "noise_std": 0.2
  }
}
```

### Example 3: Fast Simulation

```json
{
  "grid": {"nx": 16, "ny": 16},
  "sim": {"dt": 0.2},
  "traffic": {"level": 1.0}
}
```

## Next Steps

- [Configure simulation parameters](CONFIGURATION.md)
- [Explore the API reference](API.md)
- [Contribute to the project](../CONTRIBUTING.md)