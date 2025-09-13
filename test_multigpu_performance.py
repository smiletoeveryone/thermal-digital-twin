#!/usr/bin/env python3
"""
Multi-GPU Performance Test Script

Tests the enhanced multi-GPU memory chip implementation
and compares performance with single-GPU version.
"""

import sys
import os
import time
import logging
from typing import Dict, Any

# Add project root to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from twin.memory_chip_gpu import MemoryChipGPU
from twin.memory_chip_multigpu import MultiGPUMemoryChip

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def benchmark_single_gpu() -> Dict[str, Any]:
    """Benchmark single-GPU implementation."""
    logger.info("🔬 Benchmarking Single-GPU Implementation")

    chip = MemoryChipGPU(num_banks=16, rows_per_bank=16384, cols_per_bank=512)
    operations = chip.generate_workload('random', intensity=5.0)

    start_time = time.time()
    processed = 0

    for i in range(0, len(operations), 100):
        batch = operations[i:i+100]
        for op in batch:
            chip.schedule_operation(op)
            processed += 1

        chip.process_operations(time.time())

        if processed % 1000 == 0:
            logger.info(f"Single-GPU: Processed {processed} operations")

    single_gpu_time = time.time() - start_time
    stats = chip.get_performance_stats()

    logger.info(".2f")
    logger.info(f"Single-GPU Stats: {stats}")

    return {
        'time': single_gpu_time,
        'operations': processed,
        'stats': stats,
        'throughput': processed / single_gpu_time
    }


def benchmark_multi_gpu() -> Dict[str, Any]:
    """Benchmark multi-GPU implementation."""
    logger.info("🔬 Benchmarking Multi-GPU Implementation")

    chip = MultiGPUMemoryChip(num_banks=16, rows_per_bank=16384, cols_per_bank=512)
    operations = chip.generate_workload('random', intensity=5.0)

    start_time = time.time()
    processed = 0

    for i in range(0, len(operations), 1000):  # Larger batches for multi-GPU
        batch = operations[i:i+1000]
        for op in batch:
            chip.schedule_operation(op)
            processed += 1

        chip.process_operations_parallel(time.time())

        if processed % 5000 == 0:
            logger.info(f"Multi-GPU: Processed {processed} operations")

    multi_gpu_time = time.time() - start_time
    stats = chip.get_performance_stats()
    chip.cleanup()

    logger.info(".2f")
    logger.info(f"Multi-GPU Stats: {stats}")

    return {
        'time': multi_gpu_time,
        'operations': processed,
        'stats': stats,
        'throughput': processed / multi_gpu_time
    }


def compare_implementations():
    """Compare single-GPU vs multi-GPU performance."""
    logger.info("🚀 Starting GPU Performance Comparison")
    logger.info("=" * 50)

    try:
        # Benchmark single GPU
        single_results = benchmark_single_gpu()

        # Small delay between tests
        time.sleep(2)

        # Benchmark multi GPU
        multi_results = benchmark_multi_gpu()

        # Calculate improvements
        time_improvement = single_results['time'] / multi_results['time']
        throughput_improvement = multi_results['throughput'] / single_results['throughput']

        logger.info("\n" + "=" * 60)
        logger.info("📊 PERFORMANCE COMPARISON RESULTS")
        logger.info("=" * 60)

        logger.info("⏱️  Execution Time:")
        logger.info(".2f")
        logger.info(".2f")
        logger.info(".2f")

        logger.info("\n⚡ Throughput (ops/sec):")
        logger.info(".0f")
        logger.info(".0f")
        logger.info(".2f")

        logger.info("\n🎯 Key Metrics:")
        logger.info(f"Bank Conflicts - Single: {single_results['stats']['bank_conflicts']}, Multi: {multi_results['stats']['bank_conflicts']}")
        logger.info(".1f")
        logger.info(".1f")

        logger.info("\n🏆 Multi-GPU Advantages:")
        if time_improvement > 1.0:
            logger.info(".1f")
        else:
            logger.info("⚠️  Multi-GPU was slower - may need optimization")

        if multi_results['stats']['num_gpus'] > 1:
            logger.info(f"✅ Successfully utilized {multi_results['stats']['num_gpus']} GPUs")
            logger.info(f"📈 GPU Utilization: {multi_results['stats']['gpu_utilization']}")

    except Exception as e:
        logger.error(f"❌ Benchmark failed: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    compare_implementations()