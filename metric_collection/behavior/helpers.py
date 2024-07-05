"""
Various helper functions for functions within the current module.
"""

import torch


def sperical_to_cantesian_vec(vec):
    """
    Transforms a vector in sperical coordinates to cartesian coordinates.
    """
    output = torch.zeros(vec.size(0), 3)
    output[:, 2] = -torch.cos(vec[:, 1]) * torch.cos(vec[:, 0])
    output[:, 0] = torch.cos(vec[:, 1]) * torch.sin(vec[:, 0])
    output[:, 1] = torch.sin(vec[:, 1])
    return output
