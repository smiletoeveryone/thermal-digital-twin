#!/bin/bash
"""
GPU Thermal Digital Twin Monitor

This script monitors the status of background GPU simulations.
"""

SESSION_NAME="thermal_gpu_sim"
LOG_DIR="logs"

echo "📊 GPU Thermal Digital Twin Monitor"
echo "===================================="

# Check screen sessions
echo "📺 Screen Sessions:"
screen -list | grep -E "(thermal|$SESSION_NAME)" || echo "   No thermal simulation sessions found"

echo ""

# Check recent log files
echo "📝 Recent Log Files:"
if [ -d "$LOG_DIR" ]; then
    ls -la "$LOG_DIR"/*.log 2>/dev/null | head -5 || echo "   No log files found"
else
    echo "   Log directory not found"
fi

echo ""

# Check GPU usage
echo "🎮 GPU Status:"
nvidia-smi --query-gpu=name,memory.used,memory.total,utilization.gpu --format=csv,noheader,nounits || echo "   nvidia-smi not available"

echo ""

# Check running processes
echo "⚙️  Running Processes:"
ps aux | grep -E "(python.*gpu|thermal)" | grep -v grep || echo "   No thermal simulation processes found"

echo ""

# Show disk usage
echo "💾 Disk Usage:"
df -h . | tail -1

echo ""

# Show simulation status if log exists
if [ -d "$LOG_DIR" ]; then
    LATEST_LOG=$(ls -t "$LOG_DIR"/*.log 2>/dev/null | head -1)
    if [ -n "$LATEST_LOG" ]; then
        echo "📈 Latest Simulation Status:"
        echo "   Log file: $LATEST_LOG"
        echo "   Last 5 lines:"
        tail -5 "$LATEST_LOG" | sed 's/^/   /'
    fi
fi

echo ""
echo "💡 Commands:"
echo "   ./run_gpu_background.sh    (start new simulation)"
echo "   screen -r $SESSION_NAME    (attach to running simulation)"
echo "   screen -S $SESSION_NAME -X quit  (stop simulation)"
echo "   tail -f $LATEST_LOG        (monitor logs)"