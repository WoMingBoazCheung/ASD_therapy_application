"""
Various helper functions for functions within the current module.
"""


def to_ms(sec: float) -> int:
    """
    Helper function that converts a floating point second value to
    its corresponding millisecond value as an integer.
    """
    return int(sec * 1000)
