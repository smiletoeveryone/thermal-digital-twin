#!/bin/bash

# Configuration
SESSION_NAME="thermal_gpu_sim"
LOG_DIR="logs"
OUTPUT_DIR="outputs"
CONFIG_FILE="configs/default.json"

# Create directories
mkdir -p "$LOG_DIR"
mkdir -p "$OUTPUT_DIR"

# Generate timestamp for log files
TIMESTAMP=$(date +"%Y%m%d_%H%M%S")
LOG_FILE="$LOG_DIR/gpu_simulation_$TIMESTAMP.log"

echo "🚀 Starting GPU Thermal Digital Twin Simulation in Background"
echo "Session: $SESSION_NAME"
echo "Log file: $LOG_FILE"
echo "Output dir: $OUTPUT_DIR"
echo ""

# Activate conda environment and set CUDA path
CONDA_SETUP="conda activate thermal_digital_twin_gpu && export LD_LIBRARY_PATH=/usr/local/cuda-13.0/lib64:\$LD_LIBRARY_PATH"

# Simulation command
SIM_CMD="python main_enhanced_gpu.py --memory --log-file $LOG_FILE --background"

# Full command
FULL_CMD="$CONDA_SETUP && $SIM_CMD"

echo "Command: $FULL_CMD"
echo ""

# Check if screen session already exists
if screen -list | grep -q "$SESSION_NAME"; then
    echo "⚠️  Screen session '$SESSION_NAME' already exists."
    echo "   Use: screen -r $SESSION_NAME  (to resume)"
    echo "   Or: screen -S $SESSION_NAME -X quit  (to kill and restart)"
    exit 1
fi

# Start screen session
echo "📺 Starting screen session..."
screen -dmS "$SESSION_NAME" bash -c "$FULL_CMD"

# Wait a moment and check if session started
sleep 2

if screen -list | grep -q "$SESSION_NAME"; then
    echo "✅ Simulation started successfully in background!"
    echo "📊 To monitor progress:"
    echo "   screen -r $SESSION_NAME  (attach to session)"
    echo "   tail -f $LOG_FILE       (view logs)"
    echo "   screen -S $SESSION_NAME -X quit  (stop simulation)"
    echo ""
    echo "🎯 Simulation Details:"
    echo "   Session: $SESSION_NAME"
    echo "   PID: $(screen -ls | grep $SESSION_NAME | awk '{print $1}' | cut -d. -f1)"
    echo "   Log: $LOG_FILE"
    echo "   Output: $OUTPUT_DIR/"
else
    echo "❌ Failed to start simulation"
    exit 1
fi