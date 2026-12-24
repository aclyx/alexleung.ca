"""Fit the short, coarse arc behind the 3861 runner on the straight rear view."""
import sys

import numpy as np
from scipy.ndimage import map_coordinates, gaussian_filter1d
from scipy.optimize import least_squares
from scipy.signal import find_peaks

from photographs import photo

DIGEST = "508f663d11c3fde86b6c2eef3a42b6a0595cfd2555882d85c3bfcf8985e0954d"


def sample(rgb):
    # Local coordinates follow the 730 px crop in CONTROLS.md.
    x, y = 365.5, 371
    theta = np.deg2rad(np.linspace(-100, -24, 3041))
    radius = np.linspace(82, 99, 69)[:, None]
    red_minus_blue = rgb[:, :, 0] - rgb[:, :, 2]
    return theta, map_coordinates(red_minus_blue,
                                   [y + radius*np.sin(theta), x + radius*np.cos(theta)],
                                   order=3)


def tips(theta, chroma, threshold):
    # Search outwards until the gold gives way to steel or shadow.
    # Ignore incomplete rays, then find local maxima in the silhouette.
    outside = chroma < threshold
    edge = np.where(np.any(outside, axis=0), outside.argmax(axis=0), len(outside)-1)
    radii = gaussian_filter1d(82 + edge/4, 12)
    peaks = find_peaks(radii, distance=144, prominence=1.2)[0]
    return 365.5 + 371j + radii[peaks] * np.exp(1j * theta[peaks])


def fit(points, count=None, axis=None):
    # Uniform angular steps around a circle. A free count need not be
    # integral. Fitting the center as well makes the extrapolation unstable.
    def residual(params):
        radius, phase = params[:2]
        n = count if count is not None else params[2]
        center = axis if axis is not None else params[-2] + 1j*params[-1]
        error = center + radius * np.exp(1j*(phase + 2*np.pi*np.arange(len(points))/n)) - points
        return np.r_[error.real, error.imag]

    start = [92, np.angle(points[0] - (365.5+371j))]
    if count is None:
        start.append(76)
    if axis is None:
        start += [365.5, 371]
    result = least_squares(residual, start)
    rms = np.linalg.norm(result.fun)/np.sqrt(len(points))
    return result.x, rms


if __name__ == "__main__":
    raw = photo(sys.argv[1], DIGEST)
    rgb = np.array(raw.crop((435, 608, 1165, 1338)), dtype=float)
    theta, chroma = sample(rgb)
    for threshold in [40, 50, 60, 70]:
        points = tips(theta, chroma, threshold)
        print("threshold", threshold, "tips", len(points))
        print("Full arc, then one tip removed at both ends")
        for view in (points, points[1:-1]):
            (_, _, n, x, y), rms = fit(view)
            fixed, err = fit(view, axis=365.5+371j)
            print(f"Free {n:.2f} center ({x:.2f},{y:.2f}) RMS {rms:.3f}px",
                  f"  Fixed at runner {fixed[2]:.2f} RMS {err:.3f}px")
        if threshold == 50:
            print("Fixed counts and RMS distance per tip")
            for n in [72, 75, 78, 79, 80, 81, 84]:
                params, rms = fit(points, n)
                print(f"{n:2}   {rms:.3f}px")
