"""
Various helper functions for functions within the current module.
"""

import torch

from functools import wraps
from time import time


def to_ms(sec: float) -> int:
    """
    Helper function that converts a floating point second value to
    its corresponding millisecond value as an integer.
    """
    return int(sec * 1000)


def to_sec(ms: int) -> int:
    """
    Helper function that converts an integer millisecond value to
    its corresponding rounded second value as an integer.
    """
    return int(round(ms / 1000.0))


def to_sec_f(ms: int) -> float:
    """
    Helper function that converts an integer millisecond value to
    its corresponding second value WITHOUT rounding.
    """
    return ms / 1000.0


def to_hour(sec: int) -> float:
    """
    Helper function that converts an integer second value to
    its corresponding hour value as an float.
    """
    return float(sec) / 3600.0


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
        print(f"Function {func.__name__} ran for {t_duration:.7f} seconds.")
        return result

    return wrapper


def sperical_to_cantesian_vec(vec):
    """
    Transforms a vector in sperical coordinates to cartesian coordinates.
    """
    output = torch.zeros(vec.size(0), 3)
    output[:, 2] = -torch.cos(vec[:, 1]) * torch.cos(vec[:, 0])
    output[:, 0] = torch.cos(vec[:, 1]) * torch.sin(vec[:, 0])
    output[:, 1] = torch.sin(vec[:, 1])
    return output
