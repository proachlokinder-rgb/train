"""
Railway Platform Allocation Algorithms Package
Design and Analysis of Algorithms (DAA) Implementation
"""

from .minimum_platforms import find_minimum_platforms, time_to_minutes, minutes_to_time
from .platform_allocation import allocate_platforms, verify_no_platform_conflicts
from .performance import run_performance_benchmarks, generate_synthetic_trains

__all__ = [
    'find_minimum_platforms',
    'time_to_minutes',
    'minutes_to_time',
    'allocate_platforms',
    'verify_no_platform_conflicts',
    'run_performance_benchmarks',
    'generate_synthetic_trains'
]
