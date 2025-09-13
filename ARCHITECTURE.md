# Thermal Digital Twin – Project Architecture

## 1. Overview
This project implements a **Digital Twin for thermal management** of high-speed bus interconnects and compute modules.  
It simulates **2D transient heat diffusion** under time-varying workloads, integrates **virtual sensors**, and applies a **closed-loop control policy** (PID-like fan controller).  
The system outputs **time series logs** and a **GIF animation** of the temperature field evolution.

---

## 2. High-Level Architecture
```mermaid
flowchart TD
    A[Workload Generator] --> B[Heat Diffusion Model]
    B --> C[Virtual Sensors]
    C --> D[Controller]
    D -->|Fan PWM| B
    B --> E[Animation + Logs]
```

- **Workload Generator**: models traffic bursts & hotspots → converts to heat source fields.  
- **Heat Diffusion Model**: physics-based 2D grid solver (finite difference + convection cooling).  
- **Virtual Sensors**: sample noisy measurements from the grid.  
- **Controller**: regulates fan speed to keep peak temperature below threshold.  
- **Outputs**: logs (temperature statistics, PWM) and GIF visualization.  

---

## 3. Module Breakdown
### 3.1 Core Simulation
- **`twin/physics.py`**
  - `Heat2D`: explicit solver for heat equation with convection boundary conditions.
  - Inputs: power density field, fan PWM.
  - Outputs: next-step temperature grid.

- **`twin/workload.py`**
  - `WorkloadField`: generates synthetic spatiotemporal heat sources.
  - Models: bus lanes (striped heat), hotspots (chips, VRMs), background heat.

### 3.2 Digital Twin Components
- **`twin/sensors.py`**
  - `SensorArray`: coarse grid of virtual sensors.
  - Adds Gaussian noise to emulate real sensor drift.

- **`twin/controller.py`**
  - `FanController`: PID-like with integral, derivative terms and rate limits.
  - Outputs fan PWM in [0.1–1.0] based on peak sensor temperature.

### 3.3 Orchestration
- **`twin/experiment.py`**
  - `Experiment`: integrates physics, workload, sensors, and controller.
  - Manages time stepping, data logging, and frame storage.

- **`twin/viz.py`**
  - `animate_temperature`: creates GIF animation from simulation frames.
  - Annotates time, peak temperature, and fan PWM.

---

## 4. Configuration & Outputs
- **Configuration** (`configs/default.json`)
  - Grid resolution: `nx`, `ny`, `dx`, `dy`
  - Physics parameters: diffusivity `alpha`, base convection coefficient `h_base`, ambient temperature `t_amb`
  - Simulation: time step `dt`, total runtime `t_end`
  - Sensors: grid density, noise
  - Control: target peak, PID gains, PWM rate limit
  - Traffic: workload intensity

- **Outputs** (`outputs/`)
  - `logs.npz`: time series arrays (`t`, `pwm`, `peak`, `mean`, `p95`)
  - `thermal_dt_sim.gif`: animated heatmap of the temperature field

---

## 5. Data Flow
```mermaid
sequenceDiagram
    participant W as Workload
    participant H as Heat2D Physics
    participant S as Sensors
    participant C as Controller
    participant O as Outputs

    loop Each Time Step
        W->>H: qdot(t)
        H->>H: Advance Δt
        H->>S: Provide temperature grid
        S->>C: Sensor stats (mean, max, p95)
        C->>H: PWM fan command
        H->>O: Save frame/log
    end
```

---

## 6. Extensibility
- **Physics fidelity**:  
  - Extend to 3D models, multi-layer PCB/package conduction.  
  - Replace with CFD solver surrogate models.  
- **Controller**:  
  - Upgrade PID to MPC (Model Predictive Control) or RL agent.  
- **Calibration**:  
  - Parameter fitting against real sensor data (Bayesian calibration).  
- **Visualization**:  
  - Replace Matplotlib GIF with Plotly dashboards or Grafana integration.  
- **Deployment**:  
  - Wrap as a REST API for online monitoring.  

---

## 7. Development Roadmap
1. ✅ MVP: 2D heat diffusion + PID control + animation (current).  
2. 🔄 Add support for **A/B scenario testing** (different fan curves / workloads).  
3. 📊 Integrate **KPI reporting** (throttling events, energy metrics, ROI).  
4. ☁️ Package into a **SaaS platform** with a dashboard and API.  
