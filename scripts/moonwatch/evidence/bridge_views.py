"""Register the two faces of the detached bridge in DTK's 800 px frames.

Frozen model axes and witness planes keep before/after comparisons on
one camera per view. Z values model parallax, not recovered heights.
Use the three jewel axes, inspection port and screw, never a fitted edge,
locating pin or spring. On 16 the screw exit helps resolve the tilt.
"""

from functools import lru_cache

import numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation


@lru_cache
def camera(view):
    axes = [[0, 0], [-6.777, 0], [-3.468, 1.882], [-1.782, 1.132], [-4.914, 5.103]]
    if view == 16:
        axes.append(axes[-1])
        z = [3.97, 3.97, 3.97, 3.8, 3.8, 2.125]
        pixels = [[605, 109], [416, 331], [449, 164], [518, 134], [298, 130], [300, 148]]
        start = [-10, -10, -49, 43, 605, 111]
        flip = np.diag([1, -1, -1])
    elif view == 17:
        z = [3.37] * 4 + [2.125]
        pixels = [[107, 325], [396, 371], [264, 272], [193, 291], [351, 133]]
        start = [-18, 9, 9, 43, 107, 325]
        flip = np.diag([-1, -1, 1])
    else:
        raise ValueError(view)

    def matrix(p):
        return Rotation.from_euler("xyz", p[:3], degrees=True).as_matrix() @ flip

    def residuals(p):
        return (np.c_[axes, z] @ matrix(p)[:2].T * p[3] + p[4:] - pixels).ravel()

    start[4:] -= matrix(start)[:2, 2] * start[3] * z[0]
    fit = least_squares(residuals, start)
    assert fit.success and np.linalg.norm(fit.fun) < 8
    return matrix(fit.x), fit.x[3], fit.x[4:]


def project(view, xyz):
    rotation, scale, offset = camera(view)
    return np.asarray(xyz) @ rotation[:2].T * scale + offset
