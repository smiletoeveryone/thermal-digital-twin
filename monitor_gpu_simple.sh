#!/bin/bash

# Simple GPU Simulation Monitor
# Works with nohup background processes

LOG_DIR="logs"
OUTPUT_DIR="outputs"

echo "🔍 GPU Thermal Digital Twin Monitor"
echo "=================================="

# Find latest PID file
LATEST_PID_FILE=$(ls -t "$LOG_DIR"/gpu_simulation_*.pid 2>/dev/null | head -1)

if [ -z "$LATEST_PID_FILE" ]; then
    echo "❌ No active simulation found"
    echo "   Start one with: ./run_gpu_simple.sh"
    exit 1
fi

# Get PID and log file
SIM_PID=$(cat "$LATEST_PID_FILE")
LOG_FILE="${LATEST_PID_FILE%.pid}.log"

echo "📊 Simulation Status:"
echo "   PID: $SIM_PID"
echo "   Log: $LOG_FILE"
echo ""

# Check if process is running
if ps -p "$SIM_PID" > /dev/null 2>&1; then
    echo "✅ Simulation is RUNNING"
    echo ""
    echo "📈 Recent Activity:"
    echo "-------------------"
    tail -20 "$LOG_FILE" 2>/dev/null || echo "   No log entries yet"
    echo ""
    echo "💡 Commands:"
    echo "   Monitor logs: tail -f $LOG_FILE"
    echo "   Stop simulation: kill $SIM_PID"
    echo "   View outputs: ls -la $OUTPUT_DIR/"
else
    echo "❌ Simulation is NOT RUNNING"
    echo "   Process $SIM_PID not found"
    echo ""
    echo "📋 Last Log Entries:"
    echo "--------------------"
    tail -10 "$LOG_FILE" 2>/dev/null || echo "   No log file found"
    echo ""
    echo "🧹 Cleaning up..."
    rm -f "$LATEST_PID_FILE"
fi

echo ""
echo "🔧 GPU Status:"
nvidia-smi --query-gpu=name,memory.used,memory.total,temperature.gpu --format=csv,noheader,nounits 2>/dev/null || echo "   nvidia-smi not available"