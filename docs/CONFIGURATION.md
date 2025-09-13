# Thermal Digital Twin - Configuration Guide

## Configuration File Structure

The simulation is configured using JSON files. The default configuration is located at `configs/default.json`.

```json
{
  "grid": {...},
  "phys": {...},
  "sim": {...},
  "sensors": {...},
  "control": {...},
  "traffic": {...},
  "seed": 42
}
```

## Grid Settings

Defines the spatial discretization of the simulation domain.

```json
{
  "grid": {
    "nx": 64,
    "ny": 64,
    "dx": 0.001,
    "dy": 0.001
  }
}
```

| Parameter | Description | Units | Default |
|-----------|-------------|-------|---------|
| `nx` | Number of grid points in x-direction | - | 64 |
| `ny` | Number of grid points in y-direction | - | 64 |
| `dx` | Grid spacing in x-direction | meters | 0.001 |
| `dy` | Grid spacing in y-direction | meters | 0.001 |

**Guidelines:**
- Higher resolution (larger `nx`, `ny`) increases accuracy but slows simulation
- Typical range: 32-128 for `nx`/`ny`
- `dx` and `dy` should be equal for square grids

## Physical Properties

Defines thermal and material properties.

```json
{
  "phys": {
    "alpha": 8.5e-5,
    "h_base": 10.0,
    "rho_cp": 1.6e6,
    "t_amb": 25.0
  }
}
```

| Parameter | Description | Units | Default | Typical Range |
|-----------|-------------|-------|---------|---------------|
| `alpha` | Thermal diffusivity | m²/s | 8.5e-5 | 1e-6 to 1e-3 |
| `h_base` | Base convection coefficient | W/m²K | 10.0 | 5-50 |
| `rho_cp` | Volumetric heat capacity | J/m³K | 1.6e6 | 1e5 to 1e7 |
| `t_amb` | Ambient temperature | °C | 25.0 | 15-35 |

**Material Examples:**
- Silicon: `alpha = 8.8e-5`, `rho_cp = 1.6e6`
- Copper: `alpha = 1.1e-4`, `rho_cp = 3.4e6`
- Air: `alpha = 2.2e-5`, `rho_cp = 1.2e3`

## Simulation Control

Defines time stepping and duration.

```json
{
  "sim": {
    "dt": 0.05,
    "t_end": 15.0
  }
}
```

| Parameter | Description | Units | Default | Typical Range |
|-----------|-------------|-------|---------|---------------|
| `dt` | Time step size | seconds | 0.05 | 0.01-0.2 |
| `t_end` | Simulation end time | seconds | 15.0 | 1-60 |

**Stability Considerations:**
- Smaller `dt` increases accuracy but slows simulation
- Maximum stable `dt` depends on `alpha`, `dx`, `dy`
- Rule of thumb: `dt ≤ dx²/(4*alpha)`

## Sensors

Configures virtual temperature sensors.

```json
{
  "sensors": {
    "grid": 8,
    "noise_std": 0.5
  }
}
```

| Parameter | Description | Units | Default | Typical Range |
|-----------|-------------|-------|---------|---------------|
| `grid` | Sensors per dimension | - | 8 | 4-16 |
| `noise_std` | Sensor noise standard deviation | °C | 0.5 | 0.1-2.0 |

**Sensor Layout:**
- Sensors arranged in uniform grid
- Total sensors = `grid` × `grid`
- Positioned at grid intersections

## Control System

PID controller configuration for fan speed regulation.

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

| Parameter | Description | Units | Default | Typical Range |
|-----------|-------------|-------|---------|---------------|
| `target_peak` | Target peak temperature | °C | 75.0 | 50-90 |
| `kp` | Proportional gain | - | 0.1 | 0.01-1.0 |
| `ki` | Integral gain | - | 0.01 | 0.001-0.1 |
| `kd` | Derivative gain | - | 0.05 | 0.001-0.5 |
| `pwm_rate_limit` | PWM rate limit | 1/s | 0.1 | 0.01-1.0 |

**PID Tuning Guidelines:**
- Start with `kp=0.1`, `ki=0.01`, `kd=0.05`
- Increase `kp` for faster response
- Increase `ki` to eliminate steady-state error
- Increase `kd` to reduce oscillations
- Adjust `pwm_rate_limit` based on fan capabilities

## Traffic/Workload

Configures heat generation patterns.

```json
{
  "traffic": {
    "level": 1.0
  }
}
```

| Parameter | Description | Units | Default | Typical Range |
|-----------|-------------|-------|---------|---------------|
| `level` | Heat generation intensity | - | 1.0 | 0.1-5.0 |

**Traffic Patterns:**
- `level = 1.0`: Baseline traffic
- Higher values create more intense hotspots
- Affects peak temperatures and control requirements

## Random Seed

Controls randomness in the simulation.

```json
{
  "seed": 42
}
```

| Parameter | Description | Default | Notes |
|-----------|-------------|---------|-------|
| `seed` | Random number seed | 42 | Use different seeds for different runs |

**Reproducibility:**
- Same seed produces identical results
- Change seed for statistical analysis
- Set to `null` for truly random behavior

## Configuration Examples

### High-Resolution Simulation

```json
{
  "grid": {
    "nx": 128,
    "ny": 128,
    "dx": 0.0005,
    "dy": 0.0005
  },
  "sim": {
    "dt": 0.02,
    "t_end": 30.0
  },
  "sensors": {
    "grid": 12,
    "noise_std": 0.2
  }
}
```

### Fast Simulation

```json
{
  "grid": {
    "nx": 32,
    "ny": 32,
    "dx": 0.002,
    "dy": 0.002
  },
  "sim": {
    "dt": 0.1,
    "t_end": 10.0
  },
  "sensors": {
    "grid": 4,
    "noise_std": 1.0
  }
}
```

### High-Temperature Scenario

```json
{
  "control": {
    "target_peak": 85.0,
    "kp": 0.15,
    "ki": 0.02,
    "kd": 0.08
  },
  "traffic": {
    "level": 3.0
  },
  "phys": {
    "t_amb": 35.0
  }
}
```

### Low-Noise Precision Control

```json
{
  "sensors": {
    "grid": 16,
    "noise_std": 0.1
  },
  "control": {
    "target_peak": 70.0,
    "kp": 0.08,
    "ki": 0.005,
    "kd": 0.03,
    "pwm_rate_limit": 0.05
  }
}
```

## Validation

The configuration is validated at runtime. Common validation errors:

### Grid Validation
- `nx`, `ny` must be positive integers
- `dx`, `dy` must be positive numbers

### Physics Validation
- `alpha` must be positive
- `h_base` must be non-negative
- `rho_cp` must be positive

### Simulation Validation
- `dt` must be positive
- `t_end` must be positive
- Stability condition: `dt ≤ dx²/(4*alpha)`

### Control Validation
- PID gains must be non-negative
- `target_peak` should be reasonable for the material
- `pwm_rate_limit` should be positive

## Configuration File Management

### Creating Custom Configurations

1. Copy `configs/default.json` to `configs/my_config.json`
2. Modify parameters as needed
3. Validate by running: `python main.py --config configs/my_config.json`

### Configuration Templates

Save common configurations for different scenarios:

```
configs/
├── default.json      # Standard configuration
├── fast.json         # Quick simulations
├── accurate.json     # High-precision runs
├── high_temp.json    # Elevated temperature scenarios
└── debug.json        # Debugging configurations
```

### Environment-Specific Configurations

Adapt configurations for different computing environments:

```json
// High-performance workstation
{
  "grid": {"nx": 256, "ny": 256},
  "sim": {"dt": 0.01}
}
```

```json
// Laptop computer
{
  "grid": {"nx": 64, "ny": 64},
  "sim": {"dt": 0.05}
}
```

## Advanced Configuration

### Custom Material Properties

Define properties for specific materials:

```json
{
  "phys": {
    "alpha": 1.43e-5,    // Aluminum
    "rho_cp": 2.4e6,     // Aluminum
    "h_base": 25.0       // Enhanced cooling
  }
}
```

### Multi-Zone Control

Configure different control zones:

```json
{
  "control": {
    "target_peak": 75.0,
    "zones": [
      {"name": "cpu", "target": 70.0},
      {"name": "gpu", "target": 80.0}
    ]
  }
}
```

### Time-Varying Parameters

For advanced scenarios with changing conditions:

```json
{
  "sim": {
    "dt": 0.05,
    "t_end": 60.0,
    "schedule": [
      {"time": 0, "traffic": 1.0},
      {"time": 30, "traffic": 3.0}
    ]
  }
}
```

## Troubleshooting Configuration Issues

### Configuration Loading Errors

**Problem:** `FileNotFoundError`
**Solution:** Check file path and permissions

**Problem:** `JSONDecodeError`
**Solution:** Validate JSON syntax

### Runtime Validation Errors

**Problem:** Invalid parameter values
**Solution:** Check parameter ranges in documentation

**Problem:** Stability issues
**Solution:** Reduce `dt` or increase grid spacing

### Performance Issues

**Problem:** Simulation too slow
**Solution:** Reduce grid size or increase `dt`

**Problem:** Memory errors
**Solution:** Reduce grid dimensions

## Next Steps

- [Run your first simulation](USAGE.md)
- [Explore the API](API.md)
- [Contribute improvements](../CONTRIBUTING.md)