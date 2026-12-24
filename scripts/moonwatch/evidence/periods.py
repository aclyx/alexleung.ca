"""Explore repeating beat spectra. Run with the four FLACs in README order.

No gear counts enter the signal processing. The phase comparison checks
within-record stability. It is not a validation on an unseen watch.
"""
import hashlib
import math
from pathlib import Path
import subprocess
import sys
import tempfile

import numpy as np

from timing import RATE, TAKES, normalize, windows


def features(beats):
    # Compare the full event with shorter intervals spanning its impacts.
    # Each interval gets equal total weight regardless of FFT length.
    blocks = []
    for start, end in [(0, 1920), (560, 800), (800, 1040), (1040, 1280), (640, 1120)]:
        n = end - start
        freq = np.fft.rfftfreq(n, 1 / RATE)
        event = beats[:, start:end] * np.hanning(n)
        series = np.abs(np.fft.rfft(event, axis=1))[:, (freq >= 850) & (freq < 19000)]
        block = normalize(np.log1p(series))
        blocks.append(block / math.sqrt(block.shape[1]))
    vector = np.hstack(blocks)
    # A tick and a tock occupy distinct columns of the same observation.
    return np.hstack((vector[::2], vector[1::2]))


def score(x, power, period):
    # Only compare complete repeats. Exclude harmonics shared with any
    # smaller divisor of the proposed period. A multiple can still alias.
    n = len(x)
    if n % period or period < 3:
        raise ValueError("Use a divisor of the cycle count, at least three")
    harmonics = [k for k in range(1, period // 2 + 1) if math.gcd(k, period) == 1]
    bins = np.asarray(harmonics) * (n // period)
    neighbors = bins[:, None] + [-3, -2, -1, 1, 2, 3]
    contrast = power[bins].mean() / power[neighbors].mean()

    # Compute complex Fourier coefficients separately in the early and
    # late windows. Compare their directions, including phase and amplitude.
    def signature(chunk):
        mean_event = chunk.reshape(-1, period, x.shape[1]).mean(axis=0)
        return np.fft.rfft(mean_event, axis=0)[harmonics].ravel()

    split = (n // period // 2) * period
    a, b = signature(x[:split]), signature(x[split:])
    similarity = np.vdot(a, b).real / (np.linalg.norm(a) * np.linalg.norm(b))
    return contrast, similarity


def analyze(path, take):
    name, bps, digest = take
    print(name)
    with open(path, "rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != digest:
            raise ValueError("Unexpected FLAC for " + name)
    with tempfile.TemporaryDirectory() as folder:
        raw = Path(folder) / "audio.raw"
        subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-t", "620",
                        "-f", "s16le", str(raw)], check=True)
        x = features(windows(raw, bps))
    power = np.mean(np.abs(np.fft.rfft(x, axis=0)) ** 2, axis=1)
    print("cycles   seconds   per-minute   local-power   phase-cosine")
    for period in range(3, 101):
        if len(x) % period:
            continue
        contrast, similarity = score(x, power, period)
        print(f"{period:6} {period*2/bps:9.4f} {30*bps/period:12.4f} "
              f"{contrast:13.3f} {similarity:14.4f}")
    print()


if __name__ == "__main__":
    if len(sys.argv) != len(TAKES) + 1:
        raise SystemExit(__doc__)
    for path, take in zip(sys.argv[1:], TAKES):
        analyze(path, take)
