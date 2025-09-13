#!/usr/bin/env python3
"""
GPU-Accelerated Enhanced Thermal Digital Twin with Memory Chip Simulation

This script runs the thermal digital twin simulation with GPU acceleration
for improved performance on large-scale simulations.
"""

import sys
import os
import json
import argparse
from typing import Dict, Any, Optional

# Add the twin directory to the path
sys.path.append(os.path.join(os.path.dirname(__file__), 'twin'))

try:
    import torch
    from twin.memory_experiment_gpu import GPUEnhancedExperiment
    from twin.viz import animate_temperature, plot_summary
except ImportError as e:
    print(f"❌ Import error: {e}")
    print("Please ensure all required packages are installed:")
    print("pip install numpy matplotlib tqdm torch")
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


def run_gpu_enhanced_simulation(config: Dict[str, Any], output_dir: str = "outputs",
                               force_cpu: bool = False) -> None:
    """Run the GPU-enhanced thermal simulation."""
    print("🚀 Running GPU-Enhanced Thermal Digital Twin Simulation")
    print("=" * 65)

    # Check GPU availability
    gpu_available = torch.cuda.is_available() and not force_cpu
    if gpu_available:
        print(f"🎮 GPU Available: {torch.cuda.get_device_name()}")
        print(f"   CUDA Version: {torch.version.cuda}")
        print(f"   GPU Memory: {torch.cuda.get_device_properties(0).total_memory / 1024**3:.1f} GB")
    else:
        print("💻 Using CPU (GPU not available or disabled)")

    # Initialize and run GPU-enhanced experiment
    exp = GPUEnhancedExperiment(config, force_cpu=force_cpu)
    thermal_log, frames, memory_log = exp.run()

    # Generate outputs
    os.makedirs(output_dir, exist_ok=True)

    print("\n🎬 Generating visualizations...")
    # Basic thermal animation
    animate_temperature(frames, thermal_log, f"{output_dir}/gpu_enhanced_thermal.gif")

    # Generate summary plots
    plot_summary(thermal_log, f"{output_dir}/gpu_enhanced_summary.png")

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

    # Performance stats
    perf_stats = exp.get_performance_stats()
    if perf_stats:
        print("\n⚡ Performance Statistics:")
        if perf_stats.get('simulation_stats', {}).get('step_times'):
            step_times = perf_stats['simulation_stats']['step_times']
            avg_time = sum(step_times) / len(step_times)
            print(".4f")
            print(".2f")

        if perf_stats.get('memory_usage') and 'gpu_memory_allocated_mb' in perf_stats['memory_usage']:
            print(".1f")

    print("\n✅ GPU-enhanced simulation completed!")
    print(f"   Thermal animation: {output_dir}/gpu_enhanced_thermal.gif")
    print(f"   Summary plot: {output_dir}/gpu_enhanced_summary.png")


def main():
    """Main function with argument parsing."""
    parser = argparse.ArgumentParser(
        description="GPU-Accelerated Thermal Digital Twin Simulation with Memory Chip Integration",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Run GPU-enhanced simulation (auto-detect GPU)
  python main_gpu.py

  # Force CPU usage
  python main_gpu.py --cpu

  # Use custom configuration
  python main_gpu.py --config my_config.json

  # Specify output directory
  python main_gpu.py --output gpu_results

  # Run with memory integration
  python main_gpu.py --memory
        """
    )

    parser.add_argument(
        "--config", "-c",
        default="configs/default.json",
        help="Path to configuration file (default: configs/default.json)"
    )

    parser.add_argument(
        "--cpu", "--force-cpu",
        action="store_true",
        help="Force CPU usage even if GPU is available"
    )

    parser.add_argument(
        "--output", "-o",
        default="outputs",
        help="Output directory for results (default: outputs)"
    )

    parser.add_argument(
        "--memory", "-m",
        action="store_true",
        help="Enable memory chip simulation integration (always enabled for GPU version)"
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
        print("🚀 GPU-Accelerated Thermal Digital Twin Simulator v2.1")
        print("=" * 55)
        print(f"Configuration: {args.config}")
        print(f"Force CPU: {args.cpu}")
        print(f"Output directory: {args.output}")
        print()

    # Run GPU-enhanced simulation
    run_gpu_enhanced_simulation(config, args.output, args.cpu)

    if not args.quiet:
        print("\n🎉 GPU simulation completed successfully!")
        print(f"📁 Check the '{args.output}' directory for results")


if __name__ == "__main__":
    main()