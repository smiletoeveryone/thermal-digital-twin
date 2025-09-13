#!/usr/bin/env python3
"""
GPU-Accelerated Enhanced Thermal Digital Twin with Memory Chip Simulation

This script runs the thermal digital twin simulation with GPU acceleration
for maximum performance and optional memory chip integration.
Supports background execution with logging.
"""

import sys
import os
import json
import argparse
import time
import logging
from typing import Dict, Any, Optional
from datetime import datetime

# Add the twin directory to the path
sys.path.append(os.path.join(os.path.dirname(__file__), 'twin'))

try:
    from twin.memory_experiment_gpu import MemoryEnhancedExperimentGPU
    from twin.viz import animate_temperature, plot_summary
    from twin.memory_animation import MemoryChipAnimator
except ImportError as e:
    print(f"❌ Import error: {e}")
    print("Please ensure all required packages are installed:")
    print("pip install cupy-cuda13x numpy matplotlib tqdm pillow")
    sys.exit(1)


def setup_logging(log_file: str = None, verbose: bool = True) -> logging.Logger:
    """Setup logging for the simulation."""
    logger = logging.getLogger('thermal_digital_twin_gpu')
    logger.setLevel(logging.INFO)

    # Remove existing handlers
    for handler in logger.handlers[:]:
        logger.removeHandler(handler)

    # Console handler
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO if verbose else logging.WARNING)
    console_formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
    console_handler.setFormatter(console_formatter)
    logger.addHandler(console_handler)

    # File handler (if log file specified)
    if log_file:
        os.makedirs(os.path.dirname(log_file), exist_ok=True)
        file_handler = logging.FileHandler(log_file)
        file_handler.setLevel(logging.INFO)
        file_formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
        file_handler.setFormatter(file_formatter)
        logger.addHandler(file_handler)

    return logger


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


def run_basic_simulation(config: Dict[str, Any], output_dir: str = "outputs",
                        use_gpu: bool = True, gpu_device: int = 0) -> None:
    """Run the basic thermal simulation with optional GPU acceleration."""
    device_type = "GPU" if use_gpu else "CPU"
    print(f"🔥 Running Basic Thermal Digital Twin Simulation ({device_type})")
    print("=" * 55)

    # Initialize and run experiment
    exp = MemoryEnhancedExperimentGPU(config, use_gpu=use_gpu, gpu_device=gpu_device)
    log, frames, _ = exp.run()  # Unpack 3 values, ignore memory_log for basic simulation

    # Generate outputs
    os.makedirs(output_dir, exist_ok=True)

    print("\n🎬 Generating visualizations...")
    animate_temperature(frames, log, f"{output_dir}/thermal_simulation_gpu.gif")
    plot_summary(log, f"{output_dir}/thermal_summary_gpu.png")

    # Print summary
    print("\n📊 Simulation Summary:")
    print(f"   Duration: {log['t'][-1]:.2f} seconds")
    print(f"   Peak temperature: {max(log['peak']):.2f}°C")
    print(f"   Average temperature: {sum(log['mean'])/len(log['mean']):.2f}°C")
    print(f"   Final PWM: {log['pwm'][-1]:.3f}")

    print("\n✅ Basic simulation completed!")
    print(f"   Animation: {output_dir}/thermal_simulation_gpu.gif")
    print(f"   Summary plot: {output_dir}/thermal_summary_gpu.png")


def run_memory_enhanced_simulation(config: Dict[str, Any], output_dir: str = "outputs",
                                  use_gpu: bool = True, gpu_device: int = 0) -> None:
    """Run the memory-enhanced thermal simulation with GPU acceleration."""
    device_type = "GPU" if use_gpu else "CPU"
    print(f"🧠 Running Memory-Enhanced Thermal Digital Twin Simulation ({device_type})")
    print("=" * 75)

    # Enhance config with memory settings
    config = enhance_config_with_memory(config)

    # Initialize and run enhanced experiment
    exp = MemoryEnhancedExperimentGPU(config, use_gpu=use_gpu, gpu_device=gpu_device)
    thermal_log, frames, memory_log = exp.run()

    # Generate outputs
    os.makedirs(output_dir, exist_ok=True)

    print("\n🎬 Generating visualizations...")
    # Basic thermal animation
    animate_temperature(frames, thermal_log, f"{output_dir}/memory_enhanced_thermal_gpu.gif")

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
            save_path=f"{output_dir}/memory_chip_thermal_gpu.gif",
            duration=6.0
        )
        print(f"   ✅ Memory chip thermal animation: {output_dir}/memory_chip_thermal_gpu.gif")
    except Exception as e:
        print(f"   ⚠️  Memory animation failed: {e}")

    # Generate summary plots
    plot_summary(thermal_log, f"{output_dir}/memory_enhanced_summary_gpu.png")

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
    print(f"   Thermal animation: {output_dir}/memory_enhanced_thermal_gpu.gif")
    print(f"   Summary plot: {output_dir}/memory_enhanced_summary_gpu.png")


def benchmark_gpu_vs_cpu(config: Dict[str, Any], output_dir: str = "outputs") -> None:
    """Benchmark GPU vs CPU performance."""
    print("🏁 Running GPU vs CPU Performance Benchmark")
    print("=" * 50)

    # Test configurations
    configs = [
        ("CPU", False, 0),
        ("GPU-0", True, 0),
        ("GPU-1", True, 1),
        ("GPU-2", True, 2)
    ]

    results = []

    for name, use_gpu, gpu_device in configs:
        try:
            print(f"\n🔬 Testing {name}...")
            start_time = time.time()

            # Run simulation
            exp = MemoryEnhancedExperimentGPU(config, use_gpu=use_gpu, gpu_device=gpu_device)
            thermal_log, _, _ = exp.run()  # Unpack 3 values, ignore frames and memory_log for benchmark

            end_time = time.time()
            duration = end_time - start_time

            results.append({
                'name': name,
                'duration': duration,
                'steps': len(thermal_log['t']),
                'steps_per_second': len(thermal_log['t']) / duration
            })

            print(".2f")
            print(".0f")

        except Exception as e:
            print(f"   ❌ {name} failed: {e}")
            results.append({
                'name': name,
                'duration': float('inf'),
                'steps': 0,
                'steps_per_second': 0
            })

    # Print comparison
    print("\n📊 Performance Comparison:")
    print("-" * 50)
    print("<12")
    print("-" * 50)

    baseline = None
    for result in results:
        if result['name'] == 'CPU':
            baseline = result['steps_per_second']
            print("<12")
            break

    if baseline:
        for result in results:
            if result['name'] != 'CPU' and result['steps_per_second'] > 0:
                speedup = result['steps_per_second'] / baseline
                print("<12")

    print("\n✅ Benchmark completed!")


def main():
    """Main function with argument parsing."""
    parser = argparse.ArgumentParser(
        description="GPU-Accelerated Thermal Digital Twin Simulation with Memory Chip Integration",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Run basic simulation on GPU
  python main_enhanced_gpu.py

  # Run memory-enhanced simulation on GPU
  python main_enhanced_gpu.py --memory

  # Run on specific GPU device
  python main_enhanced_gpu.py --memory --gpu-device 1

  # Run CPU version for comparison
  python main_enhanced_gpu.py --memory --cpu

  # Performance benchmark
  python main_enhanced_gpu.py --benchmark

  # Custom configuration
  python main_enhanced_gpu.py --config my_config.json --memory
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
        "--gpu-device", "-g",
        type=int,
        default=0,
        help="GPU device ID to use (default: 0)"
    )

    parser.add_argument(
        "--cpu",
        action="store_true",
        help="Force CPU execution instead of GPU"
    )

    parser.add_argument(
        "--benchmark", "-b",
        action="store_true",
        help="Run performance benchmark comparing GPU vs CPU"
    )

    parser.add_argument(
        "--quiet", "-q",
        action="store_true",
        help="Reduce output verbosity"
    )

    parser.add_argument(
        "--log-file", "-l",
        help="Path to log file for background execution"
    )

    parser.add_argument(
        "--background", "-bg",
        action="store_true",
        help="Run in background mode (implies --quiet)"
    )

    args = parser.parse_args()

    # Setup logging
    logger = setup_logging(args.log_file, not args.quiet)

    # Load configuration
    config = load_config(args.config)

    # Determine execution mode
    use_gpu = not args.cpu
    gpu_device = args.gpu_device if use_gpu else 0

    if not args.quiet:
        device_info = f"GPU-{gpu_device}" if use_gpu else "CPU"
        logger.info("🚀 GPU-Accelerated Thermal Digital Twin Simulator v2.1")
        logger.info("=" * 55)
        logger.info(f"Configuration: {args.config}")
        logger.info(f"Memory integration: {'Enabled' if args.memory else 'Disabled'}")
        logger.info(f"Execution mode: {device_info}")
        logger.info(f"Output directory: {args.output}")
        if args.log_file:
            logger.info(f"Log file: {args.log_file}")
        if args.background:
            logger.info("Background mode: Enabled")
        logger.info("")

    # Log start time
    start_time = time.time()
    logger.info(f"Simulation started at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

    try:
        # Run appropriate mode
        if args.benchmark:
            benchmark_gpu_vs_cpu(config, args.output)
        elif args.memory:
            run_memory_enhanced_simulation(config, args.output, use_gpu, gpu_device)
        else:
            run_basic_simulation(config, args.output, use_gpu, gpu_device)

        # Log completion
        end_time = time.time()
        duration = end_time - start_time
        logger.info(".2f")
        logger.info(f"Simulation completed successfully at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

        if not args.quiet and not args.benchmark:
            logger.info("\n🎉 Simulation completed successfully!")
            logger.info(f"📁 Check the '{args.output}' directory for results")

    except Exception as e:
        logger.error(f"Simulation failed: {e}")
        if args.log_file:
            logger.error(f"Check log file for details: {args.log_file}")
        raise


if __name__ == "__main__":
    main()