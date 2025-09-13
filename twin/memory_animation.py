"""
Memory Chip Animation Module

Creates animated visualizations of memory chip operations including:
- Real-time heat map animation
- Memory bank activity visualization
- Operation flow animations
- Performance metrics display
- Thermal distribution patterns
"""

import numpy as np
import matplotlib.pyplot as plt
import matplotlib.animation as animation
from matplotlib.patches import Rectangle, Circle
from matplotlib.colors import LinearSegmentedColormap
import matplotlib.gridspec as gridspec
from typing import Dict, List, Tuple, Optional, Any
import time


class MemoryChipAnimator:
    """
    Creates animated visualizations of memory chip operations.

    Features:
    - Real-time thermal heat map
    - Memory bank activity indicators
    - Operation flow visualization
    - Performance metrics dashboard
    - Temperature distribution analysis
    """

    def __init__(self, memory_chip, figsize: Tuple[int, int] = (16, 10)):
        self.memory_chip = memory_chip
        self.figsize = figsize

        # Animation settings
        self.fps = 30
        self.interval = 1000 // self.fps  # milliseconds

        # Color schemes
        self._setup_color_schemes()

        # Animation state
        self.current_frame = 0
        self.animation_data = []
        self.is_animating = False

    def _setup_color_schemes(self):
        """Setup color schemes for different visualization elements."""
        # Thermal color map (blue to red)
        self.thermal_cmap = LinearSegmentedColormap.from_list(
            'thermal', ['#0000FF', '#00FFFF', '#FFFF00', '#FF8000', '#FF0000']
        )

        # Activity color map (gray to green)
        self.activity_cmap = LinearSegmentedColormap.from_list(
            'activity', ['#404040', '#80FF80']
        )

        # Bank status colors
        self.bank_colors = {
            'idle': '#808080',
            'active': '#00FF00',
            'conflict': '#FF0000',
            'refresh': '#FFFF00'
        }

    def create_thermal_animation(self, frames_data: List[np.ndarray],
                               operations_data: List[List],
                               save_path: str = "outputs/memory_chip_thermal.gif",
                               duration: float = 10.0) -> str:
        """
        Create thermal animation showing heat distribution over time.

        Args:
            frames_data: List of heat map frames
            operations_data: List of operations for each frame
            save_path: Path to save the animation
            duration: Total animation duration in seconds

        Returns:
            Path to saved animation file
        """
        if not frames_data:
            raise ValueError("No frame data provided")

        fig = plt.figure(figsize=self.figsize)
        gs = gridspec.GridSpec(2, 3, figure=fig, hspace=0.3, wspace=0.3)

        # Main thermal plot
        ax_thermal = fig.add_subplot(gs[0, :2])
        thermal_im = ax_thermal.imshow(
            frames_data[0],
            cmap=self.thermal_cmap,
            vmin=25, vmax=80,
            aspect='equal'
        )
        ax_thermal.set_title('Memory Chip Thermal Distribution (°C)', fontsize=14, pad=20)
        ax_thermal.set_xlabel('Chip X Position')
        ax_thermal.set_ylabel('Chip Y Position')

        # Colorbar
        cbar = plt.colorbar(thermal_im, ax=ax_thermal, shrink=0.8)
        cbar.set_label('Temperature (°C)')

        # Bank activity subplot
        ax_banks = fig.add_subplot(gs[0, 2])
        self._setup_bank_activity_plot(ax_banks)

        # Performance metrics subplot
        ax_metrics = fig.add_subplot(gs[1, :])
        self._setup_metrics_plot(ax_metrics)

        # Animation info text
        info_text = fig.text(0.02, 0.98, '', fontsize=10, verticalalignment='top')

        def animate(frame_idx):
            if frame_idx >= len(frames_data):
                return []

            # Update thermal plot
            thermal_im.set_array(frames_data[frame_idx])

            # Update bank activity
            self._update_bank_activity_plot(ax_banks, operations_data[frame_idx])

            # Update metrics
            self._update_metrics_plot(ax_metrics, frame_idx, len(frames_data))

            # Update info text
            current_ops = operations_data[frame_idx] if frame_idx < len(operations_data) else []
            info_text.set_text('.1f'
                              f'Active Operations: {len(current_ops)}')

            return [thermal_im, info_text]

        # Calculate frame interval
        total_frames = len(frames_data)
        frame_interval = max(1, int((duration * 1000) / total_frames))

        anim = animation.FuncAnimation(
            fig, animate, frames=total_frames,
            interval=frame_interval, blit=False, repeat=True
        )

        # Save animation
        anim.save(save_path, writer='pillow', fps=self.fps, dpi=100)
        plt.close(fig)

        return save_path

    def _setup_bank_activity_plot(self, ax):
        """Setup the bank activity visualization."""
        ax.set_title('Memory Bank Activity', fontsize=12)
        ax.set_xlim(-0.5, self.memory_chip.num_banks - 0.5)
        ax.set_ylim(-0.5, 1.5)
        ax.set_xlabel('Bank ID')
        ax.set_ylabel('Activity Level')
        ax.grid(True, alpha=0.3)

        # Bank rectangles
        self.bank_rects = []
        for i in range(self.memory_chip.num_banks):
            rect = Rectangle((i-0.4, 0), 0.8, 1, facecolor=self.bank_colors['idle'])
            ax.add_patch(rect)
            self.bank_rects.append(rect)

        # Bank labels
        ax.set_xticks(range(self.memory_chip.num_banks))
        ax.set_xticklabels([f'B{i}' for i in range(self.memory_chip.num_banks)])

    def _update_bank_activity_plot(self, ax, operations):
        """Update bank activity visualization."""
        # Reset all banks to idle
        for rect in self.bank_rects:
            rect.set_facecolor(self.bank_colors['idle'])

        # Update active banks
        active_banks = set()
        for op in operations:
            if hasattr(op, 'bank_id'):
                active_banks.add(op.bank_id)

        for bank_id in active_banks:
            if bank_id < len(self.bank_rects):
                # Determine bank status
                if any(op.operation_type == 'refresh' for op in operations if hasattr(op, 'bank_id') and op.bank_id == bank_id):
                    color = self.bank_colors['refresh']
                elif len([op for op in operations if hasattr(op, 'bank_id') and op.bank_id == bank_id]) > 2:
                    color = self.bank_colors['conflict']
                else:
                    color = self.bank_colors['active']

                self.bank_rects[bank_id].set_facecolor(color)

    def _setup_metrics_plot(self, ax):
        """Setup the performance metrics plot."""
        ax.set_title('Performance Metrics', fontsize=12)
        ax.set_xlim(0, 100)
        ax.set_ylim(0, 100)
        ax.set_xlabel('Time (%)')
        ax.set_ylabel('Metric Value (%)')
        ax.grid(True, alpha=0.3)

        # Metric lines
        self.temp_line, = ax.plot([], [], 'r-', label='Temperature (°C)', linewidth=2)
        self.ops_line, = ax.plot([], [], 'b-', label='Operations/sec', linewidth=2)
        self.conflict_line, = ax.plot([], [], 'g-', label='Conflict Rate (%)', linewidth=2)

        ax.legend(loc='upper left')

        # Metric value texts
        self.metric_texts = []
        metrics = ['Temperature: --°C', 'Operations: --', 'Conflicts: --%']
        for i, metric in enumerate(metrics):
            text = ax.text(0.02, 0.95 - i*0.05, metric,
                          transform=ax.transAxes, fontsize=9,
                          verticalalignment='top')
            self.metric_texts.append(text)

    def _update_metrics_plot(self, ax, frame_idx, total_frames):
        """Update performance metrics plot."""
        if not hasattr(self, 'metrics_history'):
            self.metrics_history = {
                'temperature': [],
                'operations': [],
                'conflicts': []
            }

        # Get current metrics
        stats = self.memory_chip.get_performance_stats()
        temp = stats['chip_temperature']
        ops = stats['total_operations'] / max(1, frame_idx + 1) * self.fps
        conflicts = stats['conflict_rate'] * 100

        # Update history
        self.metrics_history['temperature'].append(temp)
        self.metrics_history['operations'].append(ops)
        self.metrics_history['conflicts'].append(conflicts)

        # Keep only recent history for smooth plotting
        max_history = 100
        for key in self.metrics_history:
            if len(self.metrics_history[key]) > max_history:
                self.metrics_history[key] = self.metrics_history[key][-max_history:]

        # Update plot lines
        x_data = np.linspace(0, 100, len(self.metrics_history['temperature']))

        self.temp_line.set_data(x_data, self.metrics_history['temperature'])
        self.ops_line.set_data(x_data, self.metrics_history['operations'])
        self.conflict_line.set_data(x_data, self.metrics_history['conflicts'])

        # Update axis limits
        ax.set_xlim(0, 100)
        temp_max = max(80, max(self.metrics_history['temperature']) * 1.1)
        ax.set_ylim(0, temp_max)

        # Update metric texts
        if self.metric_texts:
            self.metric_texts[0].set_text('.1f')
            self.metric_texts[1].set_text(f'Operations: {ops:.0f}/sec')
            self.metric_texts[2].set_text('.1f')

    def create_operation_flow_animation(self, operations_sequence: List[List],
                                      save_path: str = "outputs/memory_operations.gif",
                                      duration: float = 8.0) -> str:
        """
        Create animation showing memory operation flow.

        Args:
            operations_sequence: Sequence of operations per frame
            save_path: Path to save animation
            duration: Animation duration in seconds

        Returns:
            Path to saved animation file
        """
        fig, ax = plt.subplots(figsize=(12, 8))

        # Setup operation flow visualization
        ax.set_title('Memory Operation Flow', fontsize=16, pad=20)
        ax.set_xlim(-1, self.memory_chip.num_banks)
        ax.set_ylim(-1, 10)
        ax.set_xlabel('Memory Bank')
        ax.set_ylabel('Operation Timeline')

        # Bank lanes
        for i in range(self.memory_chip.num_banks):
            ax.axvline(x=i, color='gray', alpha=0.3, linestyle='--')
            ax.text(i, -0.5, f'Bank {i}', ha='center', va='top')

        # Operation markers
        operation_markers = []
        operation_labels = []

        def animate(frame_idx):
            if frame_idx >= len(operations_sequence):
                return []

            # Clear previous markers
            for marker in operation_markers:
                marker.remove()
            for label in operation_labels:
                label.remove()
            operation_markers.clear()
            operation_labels.clear()

            operations = operations_sequence[frame_idx]

            # Add new operation markers
            y_pos = 9  # Start from top
            for op in operations[:8]:  # Show max 8 operations per frame
                if hasattr(op, 'bank_id') and hasattr(op, 'operation_type'):
                    x_pos = op.bank_id

                    # Operation type colors
                    colors = {
                        'read': 'blue',
                        'write': 'red',
                        'refresh': 'yellow',
                        'precharge': 'green'
                    }
                    color = colors.get(op.operation_type, 'gray')

                    # Operation marker
                    marker = Circle((x_pos, y_pos), 0.3,
                                  facecolor=color, edgecolor='black', alpha=0.8)
                    ax.add_patch(marker)
                    operation_markers.append(marker)

                    # Operation label
                    label = ax.text(x_pos, y_pos, op.operation_type[:1].upper(),
                                  ha='center', va='center', fontsize=8, fontweight='bold')
                    operation_labels.append(label)

                    y_pos -= 1

            # Update timeline
            timeline_text = ax.text(0.02, 0.98, f'Frame: {frame_idx + 1}/{len(operations_sequence)}',
                                   transform=ax.transAxes, fontsize=12,
                                   verticalalignment='top', bbox=dict(boxstyle='round', facecolor='white'))

            return operation_markers + operation_labels + [timeline_text]

        # Calculate animation parameters
        total_frames = len(operations_sequence)
        frame_interval = max(1, int((duration * 1000) / total_frames))

        anim = animation.FuncAnimation(
            fig, animate, frames=total_frames,
            interval=frame_interval, blit=False, repeat=True
        )

        # Save animation
        anim.save(save_path, writer='pillow', fps=self.fps, dpi=100)
        plt.close(fig)

        return save_path

    def create_comprehensive_dashboard(self, simulation_data: Dict[str, Any],
                                     save_path: str = "outputs/memory_dashboard.gif",
                                     duration: float = 15.0) -> str:
        """
        Create comprehensive dashboard animation.

        Args:
            simulation_data: Dictionary containing all simulation data
            save_path: Path to save animation
            duration: Animation duration in seconds

        Returns:
            Path to saved animation file
        """
        fig = plt.figure(figsize=(18, 12))
        gs = gridspec.GridSpec(3, 4, figure=fig, hspace=0.4, wspace=0.3)

        # 1. Thermal heat map
        ax_thermal = fig.add_subplot(gs[0, :2])
        thermal_im = ax_thermal.imshow(
            simulation_data['heat_maps'][0],
            cmap=self.thermal_cmap, vmin=25, vmax=80, aspect='equal'
        )
        ax_thermal.set_title('Thermal Distribution (°C)', fontsize=14)

        # 2. Bank activity
        ax_banks = fig.add_subplot(gs[0, 2])
        self._setup_bank_activity_plot(ax_banks)

        # 3. Operation types pie chart
        ax_pie = fig.add_subplot(gs[0, 3])
        ax_pie.set_title('Operation Types', fontsize=12)

        # 4. Temperature history
        ax_temp = fig.add_subplot(gs[1, :2])
        ax_temp.set_title('Temperature History', fontsize=12)
        ax_temp.set_xlabel('Time')
        ax_temp.set_ylabel('Temperature (°C)')
        ax_temp.grid(True, alpha=0.3)
        temp_line, = ax_temp.plot([], [], 'r-', linewidth=2)

        # 5. Performance metrics
        ax_perf = fig.add_subplot(gs[1, 2:])
        ax_perf.set_title('Performance Metrics', fontsize=12)
        ax_perf.set_xlabel('Time')
        ax_perf.set_ylabel('Value')
        ax_perf.grid(True, alpha=0.3)

        # 6. Heat distribution histogram
        ax_hist = fig.add_subplot(gs[2, :2])
        ax_hist.set_title('Temperature Distribution', fontsize=12)
        ax_hist.set_xlabel('Temperature (°C)')
        ax_hist.set_ylabel('Frequency')

        # 7. Bank utilization
        ax_util = fig.add_subplot(gs[2, 2:])
        ax_util.set_title('Bank Utilization', fontsize=12)
        ax_util.set_xlabel('Bank ID')
        ax_util.set_ylabel('Access Count')

        def animate(frame_idx):
            if frame_idx >= len(simulation_data['heat_maps']):
                return []

            # Update thermal plot
            thermal_im.set_array(simulation_data['heat_maps'][frame_idx])

            # Update bank activity
            operations = simulation_data['operations'][frame_idx]
            self._update_bank_activity_plot(ax_banks, operations)

            # Update pie chart
            self._update_pie_chart(ax_pie, operations)

            # Update temperature history
            temps = simulation_data['temperatures'][:frame_idx+1]
            temp_line.set_data(range(len(temps)), temps)
            ax_temp.set_xlim(0, max(100, len(temps)))
            ax_temp.set_ylim(min(temps) * 0.9, max(temps) * 1.1)

            # Update performance metrics
            self._update_performance_plot(ax_perf, simulation_data, frame_idx)

            # Update histogram
            self._update_histogram(ax_hist, simulation_data['heat_maps'][frame_idx])

            # Update bank utilization
            self._update_utilization_plot(ax_util, simulation_data, frame_idx)

            return [thermal_im, temp_line]

        # Calculate animation parameters
        total_frames = len(simulation_data['heat_maps'])
        frame_interval = max(1, int((duration * 1000) / total_frames))

        anim = animation.FuncAnimation(
            fig, animate, frames=total_frames,
            interval=frame_interval, blit=False, repeat=True
        )

        # Save animation
        anim.save(save_path, writer='pillow', fps=self.fps, dpi=100)
        plt.close(fig)

        return save_path

    def _update_pie_chart(self, ax, operations):
        """Update operation types pie chart."""
        ax.clear()
        ax.set_title('Operation Types', fontsize=12)

        if not operations:
            ax.text(0.5, 0.5, 'No Operations', ha='center', va='center', transform=ax.transAxes)
            return

        # Count operation types
        op_counts = {}
        for op in operations:
            if hasattr(op, 'operation_type'):
                op_type = op.operation_type
                op_counts[op_type] = op_counts.get(op_type, 0) + 1

        if op_counts:
            labels = list(op_counts.keys())
            sizes = list(op_counts.values())
            colors = ['blue', 'red', 'yellow', 'green'][:len(labels)]

            ax.pie(sizes, labels=labels, colors=colors, autopct='%1.1f%%', startangle=90)
            ax.axis('equal')

    def _update_performance_plot(self, ax, simulation_data, frame_idx):
        """Update performance metrics plot."""
        ax.clear()
        ax.set_title('Performance Metrics', fontsize=12)
        ax.grid(True, alpha=0.3)

        if frame_idx < len(simulation_data.get('performance', [])):
            perf_data = simulation_data['performance'][frame_idx]

            metrics = ['total_operations', 'bank_conflicts', 'chip_temperature']
            labels = ['Total Ops', 'Conflicts', 'Temperature']
            colors = ['blue', 'red', 'green']

            x = range(len(metrics))
            values = [perf_data.get(m, 0) for m in metrics]

            bars = ax.bar(x, values, color=colors, alpha=0.7)
            ax.set_xticks(x)
            ax.set_xticklabels(labels, rotation=45, ha='right')

            # Add value labels
            for bar, value in zip(bars, values):
                ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.01,
                       '.1f', ha='center', va='bottom', fontsize=8)

    def _update_histogram(self, ax, heat_map):
        """Update temperature distribution histogram."""
        ax.clear()
        ax.set_title('Temperature Distribution', fontsize=12)
        ax.set_xlabel('Temperature (°C)')
        ax.set_ylabel('Frequency')

        # Flatten heat map and create histogram
        temps = heat_map.flatten()
        ax.hist(temps, bins=20, alpha=0.7, color='red', edgecolor='black')
        ax.grid(True, alpha=0.3)

    def _update_utilization_plot(self, ax, simulation_data, frame_idx):
        """Update bank utilization plot."""
        ax.clear()
        ax.set_title('Bank Utilization', fontsize=12)
        ax.set_xlabel('Bank ID')
        ax.set_ylabel('Access Count')

        if 'bank_stats' in simulation_data and frame_idx < len(simulation_data['bank_stats']):
            bank_stats = simulation_data['bank_stats'][frame_idx]

            bank_ids = list(range(len(bank_stats)))
            access_counts = [stats.get('access_count', 0) for stats in bank_stats]

            bars = ax.bar(bank_ids, access_counts, alpha=0.7, color='green', edgecolor='black')
            ax.set_xticks(bank_ids)
            ax.grid(True, alpha=0.3)

            # Add value labels
            for bar, count in zip(bars, access_counts):
                ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.01,
                       str(int(count)), ha='center', va='bottom', fontsize=8)