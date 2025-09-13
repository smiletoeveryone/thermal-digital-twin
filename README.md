# Thermal Digital Twin

A Python-based digital twin simulation for thermal management of high-speed bus interconnects and compute modules. This project implements a 2D transient heat diffusion model with virtual sensors and closed-loop PID control for fan speed regulation.

## Features

- **2D Heat Diffusion Model**: Finite difference solver with convection cooling
- **Virtual Sensors**: Realistic temperature measurements with Gaussian noise
- **PID Controller**: Closed-loop fan speed regulation to maintain target temperatures
- **Workload Generation**: Synthetic heat patterns mimicking bus traffic and hotspots
- **Memory Chip Simulation**: Realistic DRAM operations with bank conflicts and refresh cycles
- **Advanced Animations**: Multiple animation types including thermal, operation flow, and comprehensive dashboards
- **Visualization**: Animated GIF output showing temperature evolution and memory operations
- **Configurable**: JSON-based configuration for all simulation parameters

## Installation

### Prerequisites

- Python 3.8 or higher
- pip package manager
- [Anaconda/Miniconda](https://docs.conda.io/projects/miniconda/en/latest/) (recommended)

### Option 1: Conda Environment (Recommended)

Create and activate a dedicated conda environment:

```bash
# Create new environment
conda create -n thermal_digital_twin python=3.11 -y

# Activate environment
conda activate thermal_digital_twin

# Install dependencies
pip install -r requirements.txt
```

Or recreate from environment file:

```bash
# Recreate environment from file
conda env create -f environment.yml

# Activate environment
conda activate thermal_digital_twin
```

Quick activation script:

```bash
# Make script executable (first time only)
chmod +x activate_env.sh

# Activate environment
./activate_env.sh
```

### Option 2: Virtual Environment

```bash
# Create virtual environment
python -m venv thermal_env

# Activate environment
source thermal_env/bin/activate  # On Windows: thermal_env\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### Required Packages

- `numpy`: Numerical computations and array operations
- `matplotlib`: Plotting and animation generation
- `tqdm`: Progress bar for simulation steps

## Usage

### Basic Simulation

Run the default simulation:

```bash
python main.py
```

This will:
1. Load configuration from `configs/default.json`
2. Run the thermal simulation for 15 seconds
3. Save logs to `outputs/logs.npz`
4. Generate animation as `outputs/thermal_dt_sim.gif`

### Memory-Enhanced Simulation

Run with realistic memory chip operations:

```bash
python main_enhanced.py --memory
```

This enables:
- DRAM memory bank simulation with conflicts
- Realistic heat generation from memory operations
- Advanced animations showing memory activity
- Performance metrics for memory subsystem

### Interactive Memory Demo

Explore memory chip behavior interactively:

```bash
python memory_demo.py --interactive
```

### Custom Configuration

Create your own configuration file or modify `configs/default.json`:

```json
{
  "seed": 42,
  "grid": {
    "nx": 100,
    "ny": 100,
    "dx": 0.001,
    "dy": 0.001
  },
  "phys": {
    "alpha": 1.2e-05,
    "h_base": 16.0,
    "rho_cp": 1600000.0,
    "t_amb": 25.0
  },
  "sim": {
    "dt": 0.05,
    "t_end": 20.0
  },
  "sensors": {
    "grid": 5,
    "noise_std": 0.1
  },
  "control": {
    "target_peak": 80.0,
    "kp": 0.03,
    "ki": 0.002,
    "kd": 0.01,
    "pwm_rate_limit": 0.03
  },
  "traffic": {
    "level": 1.5
  },
  "memory": {
    "num_banks": 8,
    "rows_per_bank": 32768,
    "cols_per_bank": 1024,
    "voltage": 1.2,
    "frequency": 1600000000
  }
}
```

Run with custom config:

```bash
python main_enhanced.py --config configs/my_config.json --memory
```

## Configuration Parameters

### Grid Settings
- `nx`, `ny`: Grid dimensions
- `dx`, `dy`: Grid spacing (meters)

### Physical Properties
- `alpha`: Thermal diffusivity (m²/s)
- `h_base`: Base convection coefficient (W/m²-K)
- `rho_cp`: Volumetric heat capacity (J/m³-K)
- `t_amb`: Ambient temperature (°C)

### Simulation Control
- `dt`: Time step (seconds)
- `t_end`: Simulation duration (seconds)

### Sensors
- `grid`: Number of sensors per dimension
- `noise_std`: Standard deviation of sensor noise

### Control System
- `target_peak`: Target peak temperature (°C)
- `kp`, `ki`, `kd`: PID controller gains
- `pwm_rate_limit`: Maximum PWM change per step

### Traffic/Workload
- `level`: Scaling factor for heat generation intensity

## Output Files

### Logs (`outputs/logs.npz`)
Contains time series data:
- `t`: Time stamps
- `pwm`: Fan PWM values
- `peak`: Peak temperatures
- `mean`: Mean sensor temperatures
- `p95`: 95th percentile sensor temperatures

### Animation (`outputs/thermal_dt_sim.gif`)
Animated visualization showing:
- Temperature field as a heatmap
- Time progression
- Peak temperature
- Fan PWM value

## Architecture

The project follows a modular architecture:

```
thermal_digital_twin/
├── main.py                 # Entry point
├── twin/
│   ├── physics.py         # Heat diffusion solver
│   ├── workload.py        # Heat source generation
│   ├── sensors.py         # Virtual temperature sensors
│   ├── controller.py      # PID fan controller
│   ├── experiment.py      # Simulation orchestration
│   └── viz.py            # Visualization and animation
├── configs/
│   └── default.json      # Configuration file
└── outputs/              # Generated results
```

## Troubleshooting

### Common Issues

1. **ModuleNotFoundError**: Ensure dependencies are installed
   ```bash
   pip install -r requirements.txt
   ```

2. **File not found**: Check that configuration file exists
   ```bash
   ls configs/default.json
   ```

3. **Invalid configuration**: Validate JSON syntax
   ```bash
   python -m json.tool configs/default.json
   ```

### Performance Tips

- Reduce grid size (`nx`, `ny`) for faster simulation
- Increase time step (`dt`) for coarser temporal resolution
- Reduce sensor count (`grid`) to speed up sensor readings

## Development

### Code Quality

The codebase includes:
- Type hints for better IDE support
- Comprehensive docstrings
- Input validation and error handling
- Modular design for easy extension

### Extending the Model

The architecture supports easy extension:
- Add new physics models in `physics.py`
- Implement different controllers in `controller.py`
- Create custom workloads in `workload.py`
- Add new visualization options in `viz.py`

## License

This project is provided as-is for educational and research purposes.

## Contributing

Contributions are welcome! Please ensure code includes:
- Type hints
- Docstrings
- Error handling
- Tests (when applicable)
