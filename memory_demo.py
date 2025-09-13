#!/usr/bin/env python3
"""
Memory Chip Simulation Demo

This script demonstrates the memory chip simulation with thermal animation.
It shows realistic memory operations, heat generation, and animated visualizations.
"""

import sys
import os
import time
import numpy as np
from typing import Dict, List, Any

# Add the twin directory to the path
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

try:
    from twin.memory_chip import MemoryChip, MemoryOperation
    from twin.memory_animation import MemoryChipAnimator
except ImportError as e:
    print(f"Import error: {e}")
    print("Please ensure all required packages are installed:")
    print("pip install numpy matplotlib pillow")
    sys.exit(1)


def run_memory_simulation_demo():
    """Run a comprehensive memory chip simulation demo."""
    print("🚀 Starting Memory Chip Simulation Demo")
    print("=" * 50)

    # Initialize memory chip
    print("📦 Initializing memory chip...")
    memory_chip = MemoryChip(
        num_banks=8,
        rows_per_bank=8192,  # Smaller for demo
        cols_per_bank=512,
        chip_temp=25.0,
        voltage=1.2,
        frequency=1600e6
    )

    # Initialize animator
    animator = MemoryChipAnimator(memory_chip)

    # Simulation parameters
    simulation_time = 10.0  # seconds
    time_step = 0.1  # seconds
    total_steps = int(simulation_time / time_step)

    print(f"🎯 Simulation parameters:")
    print(f"   - Duration: {simulation_time}s")
    print(f"   - Time steps: {total_steps}")
    print(f"   - Memory banks: {memory_chip.num_banks}")
    print(f"   - Chip size: {memory_chip.rows_per_bank}x{memory_chip.cols_per_bank}")

    # Data collection for animation
    heat_maps = []
    operations_history = []
    temperatures = []
    performance_data = []
    bank_stats_history = []

    print("\n🔥 Running thermal simulation...")

    # Main simulation loop
    for step in range(total_steps):
        current_time = step * time_step

        # Generate workload based on simulation phase
        if step < total_steps * 0.3:
            # Phase 1: Light random workload
            workload = memory_chip.generate_workload('random', intensity=0.5)
        elif step < total_steps * 0.6:
            # Phase 2: Heavy sequential workload
            workload = memory_chip.generate_workload('sequential', intensity=1.5)
        elif step < total_steps * 0.8:
            # Phase 3: Streaming workload
            workload = memory_chip.generate_workload('streaming', intensity=2.0)
        else:
            # Phase 4: Cache miss pattern
            workload = memory_chip.generate_workload('cache_miss', intensity=1.0)

        # Schedule operations
        for op in workload:
            memory_chip.schedule_operation(op)

        # Process operations
        completed_ops = memory_chip.process_operations(current_time)

        # Collect data for animation
        heat_maps.append(memory_chip.get_heat_map().copy())
        operations_history.append(completed_ops.copy())
        temperatures.append(memory_chip.chip_temp)

        # Collect performance data
        perf_stats = memory_chip.get_performance_stats()
        performance_data.append(perf_stats.copy())

        # Collect bank statistics
        bank_stats = []
        for bank in memory_chip.banks:
            bank_stats.append({
                'bank_id': bank.bank_id,
                'access_count': bank.access_count,
                'active_row': bank.active_row,
                'last_access': bank.last_access
            })
        bank_stats_history.append(bank_stats)

        # Progress update
        if step % 10 == 0:
            progress = (step + 1) / total_steps * 100
            temp = memory_chip.chip_temp
            ops = len(completed_ops)
            print(".1f"
                  ".1f"
                  f"Ops: {ops}")

    print("\n📊 Simulation completed!")
    print("📈 Final Statistics:")
    final_stats = memory_chip.get_performance_stats()
    print(f"   - Total operations: {final_stats['total_operations']}")
    print(f"   - Read operations: {final_stats['read_operations']}")
    print(f"   - Write operations: {final_stats['write_operations']}")
    print(f"   - Bank conflicts: {final_stats['bank_conflicts']}")
    print(".1f")
    print(".1f")

    # Create animation data structure
    simulation_data = {
        'heat_maps': heat_maps,
        'operations': operations_history,
        'temperatures': temperatures,
        'performance': performance_data,
        'bank_stats': bank_stats_history
    }

    print("\n🎬 Creating animations...")

    # Create thermal animation
    print("   - Creating thermal distribution animation...")
    try:
        thermal_gif = animator.create_thermal_animation(
            heat_maps, operations_history,
            save_path="outputs/memory_thermal_demo.gif",
            duration=8.0
        )
        print(f"   ✅ Thermal animation saved: {thermal_gif}")
    except Exception as e:
        print(f"   ❌ Thermal animation failed: {e}")

    # Create operation flow animation
    print("   - Creating operation flow animation...")
    try:
        flow_gif = animator.create_operation_flow_animation(
            operations_history,
            save_path="outputs/memory_operations_demo.gif",
            duration=6.0
        )
        print(f"   ✅ Operation flow animation saved: {flow_gif}")
    except Exception as e:
        print(f"   ❌ Operation flow animation failed: {e}")

    # Create comprehensive dashboard
    print("   - Creating comprehensive dashboard...")
    try:
        dashboard_gif = animator.create_comprehensive_dashboard(
            simulation_data,
            save_path="outputs/memory_dashboard_demo.gif",
            duration=12.0
        )
        print(f"   ✅ Dashboard animation saved: {dashboard_gif}")
    except Exception as e:
        print(f"   ❌ Dashboard animation failed: {e}")

    print("\n🎉 Demo completed successfully!")
    print("📁 Output files:")
    print("   - outputs/memory_thermal_demo.gif")
    print("   - outputs/memory_operations_demo.gif")
    print("   - outputs/memory_dashboard_demo.gif")

    return simulation_data


def run_interactive_demo():
    """Run an interactive memory chip demo."""
    print("🎮 Interactive Memory Chip Demo")
    print("=" * 40)

    memory_chip = MemoryChip(num_banks=4, rows_per_bank=4096, cols_per_bank=256)

    print("Available workload patterns:")
    print("1. Random access")
    print("2. Sequential access")
    print("3. Streaming workload")
    print("4. Cache miss pattern")
    print("5. Bank conflict test")

    while True:
        try:
            choice = input("\nSelect pattern (1-5) or 'q' to quit: ").strip()

            if choice.lower() == 'q':
                break

            pattern_map = {
                '1': 'random',
                '2': 'sequential',
                '3': 'streaming',
                '4': 'cache_miss',
                '5': 'bank_conflict'
            }

            if choice in pattern_map:
                pattern = pattern_map[choice]
                intensity = float(input("Enter intensity (0.1-3.0): ").strip() or "1.0")

                print(f"\n🔄 Running {pattern} workload (intensity: {intensity})...")

                # Generate and process workload
                workload = memory_chip.generate_workload(pattern, intensity)

                for op in workload:
                    memory_chip.schedule_operation(op)

                completed = memory_chip.process_operations(time.time())

                # Show results
                stats = memory_chip.get_performance_stats()
                print("📊 Results:")
                print(f"   Operations completed: {len(completed)}")
                print(".1f")
                print(f"   Bank conflicts: {stats['bank_conflicts']}")

            else:
                print("❌ Invalid choice. Please select 1-5.")

        except KeyboardInterrupt:
            print("\n👋 Goodbye!")
            break
        except Exception as e:
            print(f"❌ Error: {e}")


def main():
    """Main demo function."""
    print("🧠 Memory Chip Thermal Simulation Demo")
    print("=" * 50)

    if len(sys.argv) > 1 and sys.argv[1] == "--interactive":
        run_interactive_demo()
    else:
        # Create outputs directory if it doesn't exist
        os.makedirs("outputs", exist_ok=True)

        # Run full simulation demo
        simulation_data = run_memory_simulation_demo()

        print("\n💡 Tips:")
        print("   - Open the generated GIF files to see the animations")
        print("   - Try different workload patterns for varied thermal behavior")
        print("   - Use --interactive flag for real-time experimentation")


if __name__ == "__main__":
    main()