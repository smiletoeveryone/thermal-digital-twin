#!/bin/bash
# Thermal Digital Twin Environment Setup Script

echo "Activating Thermal Digital Twin environment..."
conda activate thermal_digital_twin

if [ $? -eq 0 ]; then
    echo "✅ Environment activated successfully!"
    echo "Python version: $(python --version)"
    echo "Current directory: $(pwd)"
    echo ""
    echo "Available commands:"
    echo "  python main.py              - Run the simulation"
    echo "  python -m pytest tests/     - Run tests (if available)"
    echo "  conda deactivate           - Deactivate environment"
else
    echo "❌ Failed to activate environment. Please check conda installation."
fi