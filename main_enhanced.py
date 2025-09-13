#!/usr/bin/env python3
"""
Enhanced Thermal Digital Twin with Memory Chip Simulation

This script runs the thermal digital twin simulation with optional
memory chip integration for more realistic heat patterns.
"""

import sys
import os
import json
import argparse
from typing import Dict, Any, Optional

# Add the twin directory to the path
sys.path.append(os.path.join(os.path.dirname(__file__), 'twin'))

try:
    from twin.experiment import Experiment
    from twin.memory_experiment import MemoryEnhancedExperiment
    from twin.viz import animate_temperature, plot_summary
    from twin.memory_animation import MemoryChipAnimator
except ImportError as e:
    print(f"❌ Import error: {e}")
    print("Please ensure all required packages are installed:")
    print("pip install numpy matplotlib tqdm pillow")
    sys.exit(1)


def load_config(config_path: str) -> Dict[str, Any]:
    """Load configuration from JSON file."""
    try:
        with open(config_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        print(f"❌ Configuration file not found: {config_path}")
        sys.exit(1)
    except json.JSONDecodeError as e:
        print(f"❌ Invalid JSON in configuration file: {e}")
        sys.exit(1)


def enhance_config_with_memory(config: Dict[str, Any]) -> Dict[str, Any]:
    """Add default memory configuration to existing config."""
    if "memory" not in config:
        config["memory"] = {
            "num_banks": 8,
            "rows_per_bank": 32768,
            "cols_per_bank": 1024,
            "voltage": 1.2,
            "frequency": 1600000000  # 1.6 GHz
        }

    return config


def run_basic_simulation(config: Dict[str, Any], output_dir: str = "outputs") -> None:
    """Run the basic thermal simulation."""
    print("🔥 Running Basic Thermal Digital Twin Simulation")
    print("=" * 55)

    # Initialize and run experiment
    exp = Experiment(config)
    log, frames = exp.run()

    # Generate outputs
    os.makedirs(output_dir, exist_ok=True)

    print("\n🎬 Generating visualizations...")
    animate_temperature(frames, log, f"{output_dir}/thermal_simulation.gif")
    plot_summary(log, f"{output_dir}/thermal_summary.png")

    # Print summary
    print("\n📊 Simulation Summary:")
    print(f"   Duration: {log['t'][-1]:.2f} seconds")
    print(f"   Peak temperature: {max(log['peak']):.2f}°C")
    print(f"   Average temperature: {sum(log['mean'])/len(log['mean']):.2f}°C")
    print(f"   Final PWM: {log['pwm'][-1]:.3f}")

    print("\n✅ Basic simulation completed!")
    print(f"   Animation: {output_dir}/thermal_simulation.gif")
    print(f"   Summary plot: {output_dir}/thermal_summary.png")


def run_memory_enhanced_simulation(config: Dict[str, Any], output_dir: str = "outputs") -> None:
    """Run the memory-enhanced thermal simulation."""
    print("🧠 Running Memory-Enhanced Thermal Digital Twin Simulation")
    print("=" * 65)

    # Enhance config with memory settings
    config = enhance_config_with_memory(config)

    # Initialize and run enhanced experiment
    exp = MemoryEnhancedExperiment(config)
    thermal_log, frames, memory_log = exp.run()

    # Generate outputs
    os.makedirs(output_dir, exist_ok=True)

    print("\n🎬 Generating visualizations...")
    # Basic thermal animation
    animate_temperature(frames, thermal_log, f"{output_dir}/memory_enhanced_thermal.gif")

    # Memory-specific visualizations
    memory_animator = MemoryChipAnimator(exp.memory_chip)

    # Create memory thermal animation
    heat_maps = memory_log["memory_heat_map"]
    operations_history = []  # Would need to reconstruct from memory operations

    # For demo, create simplified operations history
    operations_history = [[] for _ in heat_maps]  # Placeholder

    try:
        memory_animator.create_thermal_animation(
            heat_maps, operations_history,
            save_path=f"{output_dir}/memory_chip_thermal.gif",
            duration=6.0
        )
        print(f"   ✅ Memory chip thermal animation: {output_dir}/memory_chip_thermal.gif")
    except Exception as e:
        print(f"   ⚠️  Memory animation failed: {e}")

    # Generate summary plots
    plot_summary(thermal_log, f"{output_dir}/memory_enhanced_summary.png")

    # Print comprehensive summary
    print("\n📊 Simulation Summary:")
    print(f"   Duration: {thermal_log['t'][-1]:.2f} seconds")
    print(f"   Peak temperature: {max(thermal_log['peak']):.2f}°C")
    print(f"   Average temperature: {sum(thermal_log['mean'])/len(thermal_log['mean']):.2f}°C")
    print(f"   Final PWM: {thermal_log['pwm'][-1]:.3f}")

    # Memory performance summary
    mem_summary = exp.get_memory_performance_summary()
    if mem_summary:
        print("\n🧠 Memory Performance:")
        print(f"   Total operations: {mem_summary['total_operations']}")
        print(".1f")
        print(f"   Bank conflicts: {mem_summary['performance_metrics']['bank_conflicts']}")
        print(f"   Read operations: {mem_summary['operation_breakdown']['reads']}")
        print(f"   Write operations: {mem_summary['operation_breakdown']['writes']}")

    print("\n✅ Memory-enhanced simulation completed!")
    print(f"   Thermal animation: {output_dir}/memory_enhanced_thermal.gif")
    print(f"   Summary plot: {output_dir}/memory_enhanced_summary.png")


def main():
    """Main function with argument parsing."""
    parser = argparse.ArgumentParser(
        description="Thermal Digital Twin Simulation with Memory Chip Integration",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Run basic simulation
  python main_enhanced.py

  # Run memory-enhanced simulation
  python main_enhanced.py --memory

  # Use custom configuration
  python main_enhanced.py --config my_config.json --memory

  # Specify output directory
  python main_enhanced.py --output results --memory
        """
    )

    parser.add_argument(
        "--config", "-c",
        default="configs/default.json",
        help="Path to configuration file (default: configs/default.json)"
    )

    parser.add_argument(
        "--memory", "-m",
        action="store_true",
        help="Enable memory chip simulation integration"
    )

    parser.add_argument(
        "--output", "-o",
        default="outputs",
        help="Output directory for results (default: outputs)"
    )

    parser.add_argument(
        "--quiet", "-q",
        action="store_true",
        help="Reduce output verbosity"
    )

    args = parser.parse_args()

    # Load configuration
    config = load_config(args.config)

    if not args.quiet:
        print("🚀 Thermal Digital Twin Simulator v2.0")
        print("=" * 40)
        print(f"Configuration: {args.config}")
        print(f"Memory integration: {'Enabled' if args.memory else 'Disabled'}")
        print(f"Output directory: {args.output}")
        print()

    # Run appropriate simulation
    if args.memory:
        run_memory_enhanced_simulation(config, args.output)
    else:
        run_basic_simulation(config, args.output)

    if not args.quiet:
        print("\n🎉 Simulation completed successfully!")
        print(f"📁 Check the '{args.output}' directory for results")


if __name__ == "__main__":
    main()