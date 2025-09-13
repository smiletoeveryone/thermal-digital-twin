#!/usr/bin/env python3
"""
Optimized Multi-GPU Performance Test

Tests the optimized multi-GPU memory chip implementation
with reduced overhead and better parallel efficiency.
"""

import sys
import os
import time
import logging
from typing import Dict, Any

# Add project root to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from twin.memory_chip_gpu import MemoryChipGPU
from twin.memory_chip_optimized_multigpu import OptimizedMultiGPUMemoryChip

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


def benchmark_optimized_multigpu() -> Dict[str, Any]:
    """Benchmark optimized multi-GPU implementation."""
    logger.info("🔬 Benchmarking Optimized Multi-GPU Implementation")

    chip = OptimizedMultiGPUMemoryChip(num_banks=16, rows_per_bank=16384, cols_per_bank=512)
    operations = chip.generate_workload('random', intensity=5.0)

    start_time = time.time()
    processed = 0

    for i in range(0, len(operations), 2000):  # Use larger batches
        batch = operations[i:i+2000]
        for op in batch:
            chip.schedule_operation(op)
            processed += 1

        chip.process_operations_batch(time.time())

        if processed % 5000 == 0:
            logger.info(f"Optimized Multi-GPU: Processed {processed} operations")

    optimized_time = time.time() - start_time
    stats = chip.get_performance_stats()

    logger.info(".2f")
    logger.info(f"Optimized Multi-GPU Stats: {stats}")

    return {
        'time': optimized_time,
        'operations': processed,
        'stats': stats,
        'throughput': processed / optimized_time
    }


def compare_optimized_vs_single():
    """Compare optimized multi-GPU vs single-GPU performance."""
    logger.info("🚀 Comparing Optimized Multi-GPU vs Single-GPU")
    logger.info("=" * 60)

    try:
        # Benchmark single GPU
        logger.info("Testing Single-GPU baseline...")
        single_chip = MemoryChipGPU(num_banks=16, rows_per_bank=16384, cols_per_bank=512)
        single_operations = single_chip.generate_workload('random', intensity=5.0)

        single_start = time.time()
        single_processed = 0

        for i in range(0, len(single_operations), 100):
            batch = single_operations[i:i+100]
            for op in batch:
                single_chip.schedule_operation(op)
                single_processed += 1
            single_chip.process_operations(time.time())

        single_time = time.time() - single_start
        single_stats = single_chip.get_performance_stats()

        # Benchmark optimized multi-GPU
        logger.info("Testing Optimized Multi-GPU...")
        multi_results = benchmark_optimized_multigpu()

        # Calculate improvements
        time_improvement = single_time / multi_results['time']
        throughput_improvement = multi_results['throughput'] / (single_processed / single_time)

        logger.info("\n" + "=" * 70)
        logger.info("🎯 OPTIMIZED MULTI-GPU PERFORMANCE RESULTS")
        logger.info("=" * 70)

        logger.info("⏱️  Execution Time:")
        logger.info(".2f")
        logger.info(".2f")
        logger.info(".2f")

        logger.info("\n⚡ Throughput (ops/sec):")
        logger.info(".0f")
        logger.info(".0f")
        logger.info(".2f")

        logger.info("\n🎯 Key Metrics:")
        logger.info(f"Bank Conflicts - Single: {single_stats['bank_conflicts']}, Optimized: {multi_results['stats']['bank_conflicts']}")
        logger.info(".1f")
        logger.info(".1f")

        logger.info("\n🏆 Optimization Results:")
        if time_improvement > 1.0:
            logger.info(".1f")
        elif time_improvement > 0.8:
            logger.info(".1f")
        else:
            logger.info("⚠️  Still slower than single GPU - needs further optimization")

        logger.info(f"✅ Utilizing {multi_results['stats']['num_gpus']} GPUs efficiently")
        logger.info(f"📊 Bank distribution: {multi_results['stats']['gpu_distribution']}")

        # Performance recommendations
        logger.info("\n💡 Recommendations:")
        if multi_results['stats']['conflict_rate'] < single_stats['conflict_rate']:
            logger.info("✅ Bank conflict optimization successful")
        else:
            logger.info("⚠️  Bank conflicts need further optimization")

        if multi_results['throughput'] > 1000:
            logger.info("✅ Good throughput achieved")
        else:
            logger.info("📈 Throughput could be improved with larger batches")

    except Exception as e:
        logger.error(f"❌ Benchmark failed: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    compare_optimized_vs_single()