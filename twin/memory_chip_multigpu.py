"""
Multi-GPU Enhanced Memory Chip Simulation Module

This module extends the GPU-accelerated memory chip with multi-GPU support
for parallel processing across multiple NVIDIA RTX 3070 GPUs.
"""

import numpy as np
import cupy as cp
from typing import Dict, List, Tuple, Optional, Any
from dataclasses import dataclass
import time
import threading
from concurrent.futures import ThreadPoolExecutor
import logging

logger = logging.getLogger(__name__)


@dataclass
class GPUDevice:
    """Represents a GPU device with its properties."""
    device_id: int
    name: str
    total_memory: int
    free_memory: int
    compute_capability: Tuple[int, int]


@dataclass
class MemoryBank:
    """Represents a single memory bank in the chip."""
    bank_id: int
    rows: int
    cols: int
    refresh_interval: float  # seconds
    last_refresh: float = 0.0
    active_row: Optional[int] = None
    last_access: float = 0.0
    access_count: int = 0
    heat_generation: float = 0.0


@dataclass
class MemoryOperation:
    """Represents a memory operation."""
    operation_type: str  # 'read', 'write', 'refresh', 'precharge'
    bank_id: int
    row: Optional[int] = None
    col: Optional[int] = None
    data_size: int = 64  # bytes
    timestamp: float = 0.0


class MultiGPUMemoryChip:
    """
    Multi-GPU accelerated memory chip simulation with load balancing.

    Features:
    - Multi-GPU support across all available GPUs
    - Dynamic load balancing based on GPU utilization
    - Parallel batch processing
    - Enhanced thermal modeling
    - Memory access pattern optimization
    """

    def __init__(self,
                 num_banks: int = 8,
                 rows_per_bank: int = 32768,
                 cols_per_bank: int = 1024,
                 chip_temp: float = 25.0,
                 voltage: float = 1.2,
                 frequency: float = 1600e6):

        self.num_banks = num_banks
        self.rows_per_bank = rows_per_bank
        self.cols_per_bank = cols_per_bank
        self.chip_temp = chip_temp
        self.voltage = voltage
        self.frequency = frequency

        # Multi-GPU setup
        self.gpu_devices = self._initialize_gpu_devices()
        self.num_gpus = len(self.gpu_devices)
        self.current_gpu = 0  # Round-robin GPU selection

        # Enhanced batch processing
        self.max_batch_size = 1000  # Increased from 100
        self.executor = ThreadPoolExecutor(max_workers=self.num_gpus)

        # Memory timing parameters (optimized)
        self.tRCD = 11
        self.tCL = 11
        self.tRP = 11
        self.tRC = 39
        self.tREFI = 7800

        # Power consumption (Watts)
        self.power_idle = 0.5
        self.power_active = 2.5
        self.power_refresh = 1.8

        # Initialize memory banks across GPUs
        self.banks = []
        refresh_interval = (self.tREFI / self.frequency) * self.rows_per_bank
        for i in range(num_banks):
            bank = MemoryBank(
                bank_id=i,
                rows=rows_per_bank,
                cols=cols_per_bank,
                refresh_interval=refresh_interval
            )
            self.banks.append(bank)

        # Multi-GPU heat maps
        self.heat_maps = {}
        self.heat_decay_factor = 0.995  # Slightly higher decay for stability

        # Initialize heat maps on each GPU
        for gpu_id in range(self.num_gpus):
            with cp.cuda.Device(gpu_id):
                self.heat_maps[gpu_id] = cp.zeros((rows_per_bank, cols_per_bank), dtype=cp.float32)

        # Operation queues and history
        self.operation_queues = {gpu_id: [] for gpu_id in range(self.num_gpus)}
        self.operation_history = []
        self.max_history_size = 50000  # Increased history size

        # Enhanced performance counters
        self.total_operations = 0
        self.bank_conflicts = 0
        self.refresh_operations = 0
        self.read_operations = 0
        self.write_operations = 0
        self.gpu_utilization = {gpu_id: 0.0 for gpu_id in range(self.num_gpus)}

        logger.info(f"Initialized Multi-GPU Memory Chip with {self.num_gpus} GPUs")

    def _initialize_gpu_devices(self) -> List[GPUDevice]:
        """Initialize and detect available GPU devices."""
        devices = []
        try:
            num_gpus = cp.cuda.runtime.getDeviceCount()
            for i in range(num_gpus):
                props = cp.cuda.runtime.getDeviceProperties(i)
                mem_info = cp.cuda.Device(i).mem_info

                device = GPUDevice(
                    device_id=i,
                    name=props['name'].decode(),
                    total_memory=mem_info[1],
                    free_memory=mem_info[0],
                    compute_capability=(props['major'], props['minor'])
                )
                devices.append(device)
                logger.info(f"GPU {i}: {device.name} - {device.free_memory/1024**3:.1f}GB free")
        except Exception as e:
            logger.error(f"Failed to initialize GPU devices: {e}")
            # Fallback to CPU if GPU fails
            devices = []

        return devices

    def _select_optimal_gpu(self) -> int:
        """Select the GPU with lowest utilization for load balancing."""
        if self.num_gpus <= 1:
            return 0

        # Simple round-robin with utilization check
        gpu_id = self.current_gpu
        self.current_gpu = (self.current_gpu + 1) % self.num_gpus

        # Check if selected GPU has enough memory
        with cp.cuda.Device(gpu_id):
            mem_info = cp.cuda.Device(gpu_id).mem_info
            if mem_info[0] < 100 * 1024 * 1024:  # Less than 100MB free
                # Try next GPU
                gpu_id = (gpu_id + 1) % self.num_gpus

        return gpu_id

    def _precompute_heat_kernel(self, radius: int = 3) -> cp.ndarray:
        """Precompute heat diffusion kernel for better performance."""
        kernel_size = 2 * radius + 1
        kernel = cp.zeros((kernel_size, kernel_size), dtype=cp.float32)

        center = radius
        for i in range(kernel_size):
            for j in range(kernel_size):
                dist = cp.sqrt((i - center)**2 + (j - center)**2)
                if dist <= radius:
                    kernel[i, j] = cp.exp(-dist / radius)

        # Normalize kernel
        kernel /= cp.sum(kernel)
        return kernel

    def schedule_operation(self, operation: MemoryOperation):
        """Schedule a memory operation with GPU load balancing."""
        operation.timestamp = time.time()

        # Select optimal GPU for this operation
        gpu_id = self._select_optimal_gpu()
        self.operation_queues[gpu_id].append(operation)

    def process_operations_parallel(self, current_time: float) -> List[MemoryOperation]:
        """Process pending operations in parallel across all GPUs."""
        completed_operations = []

        # Submit processing tasks to thread pool
        futures = []
        for gpu_id in range(self.num_gpus):
            if self.operation_queues[gpu_id]:
                future = self.executor.submit(
                    self._process_gpu_batch,
                    gpu_id,
                    current_time
                )
                futures.append((gpu_id, future))

        # Collect results
        for gpu_id, future in futures:
            try:
                gpu_completed = future.result(timeout=30)  # 30 second timeout
                completed_operations.extend(gpu_completed)
                self.gpu_utilization[gpu_id] = len(gpu_completed) / max(1, len(self.operation_queues[gpu_id]))
            except Exception as e:
                logger.error(f"GPU {gpu_id} processing failed: {e}")

        # Update global counters
        for ops in completed_operations:
            self.total_operations += 1
            if ops.operation_type == 'read':
                self.read_operations += 1
            elif ops.operation_type == 'write':
                self.write_operations += 1
            elif ops.operation_type == 'refresh':
                self.refresh_operations += 1

        # Apply parallel heat decay
        self._apply_parallel_heat_decay()

        return completed_operations

    def _process_gpu_batch(self, gpu_id: int, current_time: float) -> List[MemoryOperation]:
        """Process operations for a specific GPU."""
        with cp.cuda.Device(gpu_id):
            operations = self.operation_queues[gpu_id]
            completed = []

            if not operations:
                return completed

            # Process in larger batches for better GPU utilization
            batch_size = min(self.max_batch_size, len(operations))

            for i in range(0, len(operations), batch_size):
                batch = operations[i:i + batch_size]

                # Vectorized bank conflict detection
                bank_ids = cp.array([op.bank_id for op in batch])
                row_ids = cp.array([op.row or 0 for op in batch])

                # Check conflicts (simplified vectorized version)
                conflicts = self._vectorized_conflict_check(gpu_id, bank_ids, row_ids)
                self.bank_conflicts += int(cp.sum(conflicts))

                # Process batch operations
                for j, operation in enumerate(batch):
                    self._process_single_operation_gpu(operation, gpu_id)
                    completed.append(operation)

            # Clear processed operations
            self.operation_queues[gpu_id].clear()

            return completed

    def _vectorized_conflict_check(self, gpu_id: int, bank_ids: cp.ndarray, row_ids: cp.ndarray) -> cp.ndarray:
        """Vectorized bank conflict detection for better performance."""
        conflicts = cp.zeros(len(bank_ids), dtype=bool)

        # Check each bank for conflicts
        for bank_id in cp.unique(bank_ids):
            bank_mask = bank_ids == bank_id
            bank_rows = row_ids[bank_mask]

            if len(bank_rows) > 1:
                # Check if all operations are on the same row
                first_row = bank_rows[0]
                conflicts[bank_mask] = (bank_rows != first_row)

        return conflicts

    def _process_single_operation_gpu(self, operation: MemoryOperation, gpu_id: int):
        """Process a single operation with GPU acceleration."""
        bank = self.banks[operation.bank_id]

        if operation.operation_type == 'read':
            if bank.active_row != operation.row:
                bank.active_row = operation.row
            bank.last_access = time.time()
            bank.access_count += 1

        elif operation.operation_type == 'write':
            if bank.active_row != operation.row:
                bank.active_row = operation.row
            bank.last_access = time.time()
            bank.access_count += 1

        elif operation.operation_type == 'refresh':
            bank.last_refresh = time.time()

        # Update heat map on specific GPU
        self._update_heat_map_gpu(operation, gpu_id)

    def _update_heat_map_gpu(self, operation: MemoryOperation, gpu_id: int):
        """Update heat map on specific GPU with optimized kernel."""
        with cp.cuda.Device(gpu_id):
            heat_map = self.heat_maps[gpu_id]

            if operation.row is not None and operation.col is not None:
                # Use precomputed kernel for better performance
                kernel = self._precompute_heat_kernel()
                radius = kernel.shape[0] // 2

                # Calculate update region
                start_row = max(0, operation.row - radius)
                end_row = min(self.rows_per_bank, operation.row + radius + 1)
                start_col = max(0, operation.col - radius)
                end_col = min(self.cols_per_bank, operation.col + radius + 1)

                # Apply heat update
                heat_value = 10.0 if operation.operation_type == 'write' else 5.0
                heat_map[start_row:end_row, start_col:end_col] += heat_value * kernel[
                    (start_row - operation.row + radius):(end_row - operation.row + radius),
                    (start_col - operation.col + radius):(end_col - operation.col + radius)
                ]

    def _apply_parallel_heat_decay(self):
        """Apply heat decay in parallel across all GPUs."""
        def decay_gpu(gpu_id):
            with cp.cuda.Device(gpu_id):
                self.heat_maps[gpu_id] *= self.heat_decay_factor
                self.heat_maps[gpu_id] = cp.maximum(self.heat_maps[gpu_id], 0.0)

        # Parallel decay across GPUs
        with ThreadPoolExecutor(max_workers=self.num_gpus) as executor:
            futures = [executor.submit(decay_gpu, gpu_id) for gpu_id in range(self.num_gpus)]
            for future in futures:
                future.result()

        # Update chip temperature from all GPUs
        total_heat = 0.0
        for gpu_id in range(self.num_gpus):
            with cp.cuda.Device(gpu_id):
                total_heat += float(cp.mean(self.heat_maps[gpu_id]))

        self.chip_temp = total_heat / self.num_gpus

    def get_performance_stats(self) -> Dict[str, Any]:
        """Get comprehensive performance statistics."""
        total_accesses = sum(bank.access_count for bank in self.banks)

        return {
            'total_operations': self.total_operations,
            'read_operations': self.read_operations,
            'write_operations': self.write_operations,
            'refresh_operations': self.refresh_operations,
            'bank_conflicts': self.bank_conflicts,
            'chip_temperature': self.chip_temp,
            'total_accesses': total_accesses,
            'avg_accesses_per_bank': total_accesses / self.num_banks if self.num_banks > 0 else 0,
            'conflict_rate': self.bank_conflicts / max(1, self.total_operations),
            'gpu_utilization': self.gpu_utilization.copy(),
            'num_gpus': self.num_gpus,
            'batch_size': self.max_batch_size
        }

    def reset(self):
        """Reset the multi-GPU memory chip."""
        for bank in self.banks:
            bank.active_row = None
            bank.last_access = 0.0
            bank.access_count = 0
            bank.heat_generation = 0.0

        for gpu_id in range(self.num_gpus):
            with cp.cuda.Device(gpu_id):
                self.heat_maps[gpu_id].fill(0.0)
            self.operation_queues[gpu_id].clear()

        self.operation_history.clear()
        self.chip_temp = 25.0

        # Reset counters
        self.total_operations = 0
        self.bank_conflicts = 0
        self.refresh_operations = 0
        self.read_operations = 0
        self.write_operations = 0

        logger.info("Multi-GPU Memory Chip reset")

    def cleanup(self):
        """Clean up resources."""
        self.executor.shutdown(wait=True)
        logger.info("Multi-GPU Memory Chip cleanup completed")

    def generate_workload(self, pattern: str = 'random',
                         intensity: float = 1.0) -> List[MemoryOperation]:
        """
        Generate a workload pattern for simulation.

        Patterns:
        - 'random': Random read/write operations
        - 'sequential': Sequential memory access
        - 'streaming': High-bandwidth streaming pattern
        - 'cache_miss': Cache miss pattern (random banks, same row)
        - 'bank_conflict': Heavy bank conflicts
        """
        operations = []

        if pattern == 'random':
            num_ops = int(100 * intensity)
            for _ in range(num_ops):
                bank_id = np.random.randint(0, self.num_banks)
                operation_type = np.random.choice(['read', 'write'],
                                                p=[0.7, 0.3])  # 70% reads, 30% writes
                row = np.random.randint(0, self.rows_per_bank)
                col = np.random.randint(0, self.cols_per_bank)

                op = MemoryOperation(
                    operation_type=operation_type,
                    bank_id=bank_id,
                    row=row,
                    col=col
                )
                operations.append(op)

        elif pattern == 'sequential':
            num_ops = int(200 * intensity)
            bank_id = 0
            row = 0
            for i in range(num_ops):
                op = MemoryOperation(
                    operation_type='read',
                    bank_id=bank_id,
                    row=row,
                    col=i % self.cols_per_bank
                )
                operations.append(op)

                if (i + 1) % self.cols_per_bank == 0:
                    row += 1
                    if row >= self.rows_per_bank:
                        row = 0
                        bank_id = (bank_id + 1) % self.num_banks

        elif pattern == 'streaming':
            num_ops = int(500 * intensity)
            for i in range(num_ops):
                bank_id = i % self.num_banks
                op = MemoryOperation(
                    operation_type='read',
                    bank_id=bank_id,
                    row=0,
                    col=i % self.cols_per_bank
                )
                operations.append(op)

        elif pattern == 'cache_miss':
            num_ops = int(150 * intensity)
            for _ in range(num_ops):
                bank_id = np.random.randint(0, self.num_banks)
                row = np.random.randint(0, 100)  # Limited row range
                op = MemoryOperation(
                    operation_type='read',
                    bank_id=bank_id,
                    row=row,
                    col=0
                )
                operations.append(op)

        elif pattern == 'bank_conflict':
            num_ops = int(80 * intensity)
            for _ in range(num_ops):
                # All operations on same bank to create conflicts
                op = MemoryOperation(
                    operation_type='read',
                    bank_id=0,
                    row=np.random.randint(0, self.rows_per_bank),
                    col=np.random.randint(0, self.cols_per_bank)
                )
                operations.append(op)

        return operations