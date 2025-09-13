# Thermal Digital Twin - Installation Guide

## Prerequisites

- Python 3.8 or higher
- pip package manager
- [Anaconda/Miniconda](https://docs.conda.io/projects/miniconda/en/latest/) (recommended)

## Installation Methods

### Method 1: Conda Environment (Recommended)

#### Create New Environment
```bash
# Create environment with Python 3.11
conda create -n thermal_digital_twin python=3.11 -y

# Activate the environment
conda activate thermal_digital_twin

# Install dependencies
pip install -r requirements.txt
```

#### Recreate from Environment File
```bash
# Create environment from specification
conda env create -f environment.yml

# Activate the environment
conda activate thermal_digital_twin
```

#### Quick Activation Script
```bash
# Make script executable (first time only)
chmod +x activate_env.sh

# Activate environment
./activate_env.sh
```

### Method 2: Virtual Environment

```bash
# Create virtual environment
python -m venv thermal_env

# Activate environment (Linux/Mac)
source thermal_env/bin/activate

# Activate environment (Windows)
# thermal_env\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### Method 3: System Python

```bash
# Install dependencies globally
pip install -r requirements.txt
```

## Required Packages

| Package | Version | Purpose |
|---------|---------|---------|
| `numpy` | >=1.20.0 | Numerical computations and array operations |
| `matplotlib` | >=3.5.0 | Plotting and animation generation |
| `tqdm` | >=4.60.0 | Progress bar for simulation steps |

## Verification

After installation, verify the setup:

```bash
# Check Python version
python --version

# Check package versions
pip list | grep -E "(numpy|matplotlib|tqdm)"

# Test the simulation
python main.py
```

Expected output:
```
Simulating: 100%|██████████████████████████████| 300/300 [00:00<00:00, 2000.00step/s]
Animation saved to: outputs/thermal_dt_sim.gif
Summary plots saved to: outputs/summary_plots.png
```

## Troubleshooting

### Common Issues

#### 1. Conda Command Not Found
```bash
# Install Miniconda
wget https://repo.anaconda.com/miniconda/Miniconda3-latest-MacOSX-x86_64.sh
bash Miniconda3-latest-MacOSX-x86_64.sh

# Or install Anaconda
# Download from: https://www.anaconda.com/products/distribution
```

#### 2. Permission Errors
```bash
# Use user installation
pip install --user -r requirements.txt

# Or use conda
conda install numpy matplotlib tqdm
```

#### 3. Package Installation Fails
```bash
# Upgrade pip
pip install --upgrade pip

# Clear pip cache
pip cache purge

# Install with no-cache
pip install --no-cache-dir -r requirements.txt
```

#### 4. Import Errors
```bash
# Check Python path
python -c "import sys; print(sys.path)"

# Verify package location
python -c "import numpy; print(numpy.__file__)"
```

### Environment Management

#### List Environments
```bash
conda env list
```

#### Remove Environment
```bash
conda env remove -n thermal_digital_twin
```

#### Update Environment
```bash
conda activate thermal_digital_twin
pip install -r requirements.txt --upgrade
```

## Development Setup

For contributors and developers:

```bash
# Clone repository
git clone <repository-url>
cd thermal_digital_twin

# Create development environment
conda create -n thermal_dev python=3.11 -y
conda activate thermal_dev

# Install development dependencies
pip install -r requirements.txt
pip install pytest pytest-cov black isort mypy

# Install in development mode
pip install -e .
```

## Platform-Specific Notes

### macOS
- Use Homebrew for system dependencies
- Consider using `conda` for better package management

### Linux
- Ensure development headers are installed
- Use system package manager for prerequisites

### Windows
- Use Anaconda for best compatibility
- Consider Windows Subsystem for Linux (WSL)

## Next Steps

After successful installation:
1. [Run your first simulation](USAGE.md)
2. [Configure simulation parameters](CONFIGURATION.md)
3. [Explore the API](API.md)