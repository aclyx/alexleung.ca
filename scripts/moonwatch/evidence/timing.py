"""Exploratory spectrum of beat pairs. Supply the four original FLACs in README order."""
import hashlib
import math
from pathlib import Path
import subprocess
import sys
import tempfile

import numpy as np
from scipy.signal import butter, find_peaks, sosfilt

TAKES = [
    ("omega3861_coaxial_DU_10min_witschi", 6,
     "d0df19a070b560c753afb2bdbc4b5916c3948c17c179ab7664638dbed42778ea"),
    ("omega3861_coaxial_DU_10min", 6,
     "9f3deb11e46068d905445387704b283265bb6beaf6b3a0cc3ad18e84354f99c0"),
    ("eta2824_bare_DU_10min_g4", 8,
     "b56bbe1daa459e6f2652e4296bf748d6154dd973a0518a38596b6c9f3266aa0c"),
    ("omega8500_coaxial_DU_3h", 7,
     "5eeb64a0ea88be01eb9bd33439c8ff13f2fb370f3df493370eb8efa88ae00162"),
]
RATE = 48000


def windows(raw, bps, begin=60, duration=480):
    """Locate the beat clock, fit a line, then sample 40 ms around each beat."""
    audio = np.memmap(raw, dtype="<i2", mode="r")
    filt = butter(4, [2100, 10600], fs=RATE, btype="bandpass", output="sos")
    blocks = []
    for t in range(begin, begin + duration, 60):
        y = sosfilt(filt, audio[RATE*t:RATE*(t+60)])
        blocks.append(np.sqrt((y**2).reshape(-1, 48).mean(axis=1)))
    envelope = np.concatenate(blocks)
    peaks = find_peaks(envelope, distance=630/bps, height=np.percentile(envelope, 94))[0]
    cycles = peaks * bps / 1000
    drift = np.unwrap(np.angle(np.exp(2j*np.pi*cycles))) / (2*np.pi)
    phase = np.round(cycles - drift)
    line = np.polyfit(phase, peaks, 1)
    for _ in range(3):
        keep = np.abs(peaks - np.polyval(line, phase)) < 15
        line = np.polyfit(phase[keep], peaks[keep], 1)
    print(f"{len(peaks)} peaks, spacing {line[0]:.5f} ms")
    times = np.rint(np.polyval(line, np.arange(duration*bps))*48).astype(int) + begin*RATE
    return audio[times[:, None] + np.arange(-960, 960)[None, :]].astype(float)


def normalize(x):
    return np.clip((x-x.mean(axis=0)) / (x.std(axis=0)+1e-8), -4, 4)


def spectrum(x):
    # Keep the two half-swings separate. Remove each bin's mean independently.
    signal = np.fft.rfft(x * np.hanning(x.shape[1]), axis=1)
    t = np.log1p(np.abs(signal)[:, 40:650])
    z = np.hstack([normalize(t[::2]), normalize(t[1::2])])
    return (np.abs(np.fft.rfft(z, axis=0))**2).mean(axis=1) / len(z)


def score(power, period):
    # Select harmonics that do not also represent a shorter divisor period.
    # Shared multiples, motion of other wheels and noise can produce these too.
    count = 2 * (len(power)-1)
    bins = [round(count*k/period) for k in range(1, period//2+1)
            if math.gcd(k, period) == 1]
    neighbors = np.array(bins)[:, None] + np.array([-3, -2, -1, 1, 2, 3])
    return power[bins].mean() / power[neighbors].mean()


def main(paths):
    if len(paths) != len(TAKES):
        raise SystemExit(__doc__)
    for path, (name, bps, expected) in zip(paths, TAKES):
        with open(path, "rb") as f:
            if hashlib.file_digest(f, "sha256").hexdigest() != expected:
                raise ValueError("File mismatch for " + name)
        print(name)
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder) / "take.raw"
            subprocess.run(["ffmpeg", "-loglevel", "error", "-i", path,
                            "-t", "620", "-f", "s16le", str(target)], check=True)
            power = spectrum(windows(target, bps))
        print("Strongest frequencies per minute",
              ", ".join(f"{j/8:g}" for j in np.argsort(-power)[:12]))
        print("Period in cycles, local power ratio")
        for n in [6, 8, 9, 10, 12, 15, 16, 18, 20, 24, 30]:
            print(n, f"{score(power, n):.2f}")


if __name__ == "__main__":
    main(sys.argv[1:])
