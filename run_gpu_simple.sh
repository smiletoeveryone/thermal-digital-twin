#!/bin/bash

# Simple GPU Thermal Digital Twin Background Runner
# Uses nohup for reliable background execution

# Configuration
LOG_DIR="logs"
OUTPUT_DIR="outputs"

# Create directories
mkdir -p "$LOG_DIR"
mkdir -p "$OUTPUT_DIR"

# Generate timestamp for log files
TIMESTAMP=$(date +"%Y%m%d_%H%M%S")
LOG_FILE="$LOG_DIR/gpu_simulation_$TIMESTAMP.log"
PID_FILE="$LOG_DIR/gpu_simulation_$TIMESTAMP.pid"

echo "🚀 Starting GPU Thermal Digital Twin Simulation in Background"
echo "Log file: $LOG_FILE"
echo "PID file: $PID_FILE"
echo ""

# Check if simulation is already running
if [ -f "$PID_FILE" ]; then
    OLD_PID=$(cat "$PID_FILE")
    if ps -p "$OLD_PID" > /dev/null 2>&1; then
        echo "⚠️  Simulation already running (PID: $OLD_PID)"
        echo "   Use: kill $OLD_PID  (to stop)"
        echo "   Or: tail -f $LOG_FILE  (to monitor)"
        exit 1
    else
        echo "🧹 Cleaning up stale PID file"
        rm "$PID_FILE"
    fi
fi

# Start simulation in background
echo "🔥 Launching GPU simulation..."
nohup bash -c "
    source ~/anaconda3/etc/profile.d/conda.sh
    conda activate thermal_digital_twin_gpu
    export LD_LIBRARY_PATH=/usr/local/cuda-13.0/lib64:\$LD_LIBRARY_PATH
    python main_enhanced_gpu.py --memory --log-file $LOG_FILE --background
" > /dev/null 2>&1 &

# Get PID and save it
SIM_PID=$!
echo $SIM_PID > "$PID_FILE"

# Wait a moment and check if process started
sleep 3

if ps -p "$SIM_PID" > /dev/null 2>&1; then
    echo "✅ Simulation started successfully in background!"
    echo "📊 Monitoring:"
    echo "   PID: $SIM_PID"
    echo "   Log: tail -f $LOG_FILE"
    echo "   Stop: kill $SIM_PID"
    echo "   Status: ps -p $SIM_PID"
    echo ""
    echo "🎯 Simulation Details:"
    echo "   PID File: $PID_FILE"
    echo "   Log File: $LOG_FILE"
    echo "   Output Dir: $OUTPUT_DIR/"
    echo ""
    echo "💡 The simulation will continue running even if you close this terminal"
else
    echo "❌ Failed to start simulation"
    rm -f "$PID_FILE"
    exit 1
fi