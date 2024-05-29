"""
Various helper functions for functions within the current module.
"""

from functools import wraps
from time import time


def to_ms(sec: float) -> int:
    """
    Helper function that converts a floating point second value to
    its corresponding millisecond value as an integer.
    """
    return int(sec * 1000)


def timed(func):
    """
    Decorator for timing a function when run, displaying the time it took.
    """
    @wraps(func)
    def wrapper(*args, **kwargs):
        t_start = time()
        result = func(*args, **kwargs)
        t_end = time()
        t_duration = t_end - t_start
        print(f"Function {func.__name__} ran for {t_duration:%.7f} seconds.")
        return result

    return wrapper
