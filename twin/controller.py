
"""
PID Controller Module

This module implements a PID-like controller for regulating fan speed
based on temperature measurements.
"""

import numpy as np

class FanController:
    """PID-like controller with safety rails to regulate peak temperature.

    This class implements a proportional-integral-derivative (PID) controller
    that regulates fan speed to maintain peak temperature below a target value.
    Includes rate limiting and safety bounds for realistic fan operation.

    Attributes:
        target_peak: Target peak temperature (°C)
        kp: Proportional gain
        ki: Integral gain
        kd: Derivative gain
        pwm_rate_limit: Maximum PWM change per time step
        integral: Accumulated integral error
        prev_error: Previous error value for derivative calculation
        prev_pwm: Previous PWM output value
    """

    def __init__(self, target_peak: float = 75.0, kp: float = 0.02, ki: float = 0.005, kd: float = 0.01, pwm_rate_limit: float = 0.02):
        """Initialize the PID controller.

        Args:
            target_peak: Target peak temperature to maintain (°C)
            kp: Proportional gain coefficient
            ki: Integral gain coefficient
            kd: Derivative gain coefficient
            pwm_rate_limit: Maximum PWM change per time step (for stability)
        """
        self.target_peak: float = target_peak
        self.kp: float = kp
        self.ki: float = ki
        self.kd: float = kd
        self.pwm_rate_limit: float = pwm_rate_limit
        self.integral: float = 0.0
        self.prev_error: float = 0.0
        self.prev_pwm: float = 0.4

    def step(self, peak_temp: float) -> float:
        """Compute control action for current temperature.

        Calculates PID control output based on temperature error and
        applies rate limiting for smooth fan operation.

        Args:
            peak_temp: Current peak temperature reading (°C)

        Returns:
            Fan PWM value in [0.1, 1.0] range
        """
        error: float = peak_temp - self.target_peak
        self.integral += error
        deriv: float = error - self.prev_error

        u: float = self.kp*error + self.ki*self.integral + self.kd*deriv
        pwm_cmd: float = np.clip(self.prev_pwm + u, 0.1, 1.0)

        # Rate limit for stability and acoustics
        delta: float = np.clip(pwm_cmd - self.prev_pwm, -self.pwm_rate_limit, self.pwm_rate_limit)
        pwm: float = float(np.clip(self.prev_pwm + delta, 0.1, 1.0))

        self.prev_error = error
        self.prev_pwm = pwm
        return pwm
