"""Compare angular pitch on three local crops of the loose component layout.
Coordinates are local to the displayed crops. Each row follows successive
visible tips of a single arc. The lower edge of a wheel is not a second rim.
"""
import csv
import sys

import numpy as np

# 63aec545a4d1f2667.png_e1080.jpg. Coarse gear beside minute register.
# 800 x 545 region containing both hearts, two arbors and three wheels.
samples = {
    "transfer": (16, 25, [
        [470,432], [472,417], [481,404], [495,393], [512,386], [530,383],
        [549,386], [566,393], [580,403], [591,417], [593,432],
    ]),
    # Same photo, 220 x 184 region of pierced wheel.
    "counter": (26, 35, [
        [6,89],[7,74],[12,61],[23,48],[36,37],[53,28],[71,22],[91,19],
        [109,19],[128,22],[146,28],[161,38],[174,49],[184,61],[189,75],[192,89],
    ]),
    # 63aec5470d1ab9543.png_e1080.jpg. local crop including
    # the annulus, bare movement plate and lower end of the hairspring.
    "windingWheel": (38, 51, [
        [14,142],[16,128],[22,115],[30,101],[41,89],[53,79],[67,68],
        [83,59],[100,52],[118,48],[136,45],[154,45],[172,48],[189,52],
        [207,58],[223,66],[237,76],[249,87],[260,100],[268,114],[273,127],[276,142],
    ]),
}


def residuals(data, count):
    angle = np.arange(len(data)) * 2 * np.pi / count
    m = np.column_stack((np.ones(len(data)),np.cos(angle),np.sin(angle)))
    coef = np.linalg.lstsq(m, data, rcond=None)[0]
    diff = data - m @ coef
    leave = diff / (1 - np.diag(m @ np.linalg.pinv(m)))[:,None]
    return np.sqrt(np.mean(np.sum(diff**2,axis=1))), np.sqrt(np.mean(np.sum(leave**2,axis=1))), coef[0]


def centered(data, count, center_y):
    # Independently estimated from the bore. Vary the vertical pick
    # because only the upper half of the toothed rim is legible.
    angle = np.arange(len(data)) * 2 * np.pi / count
    axes = np.column_stack((np.cos(angle), np.sin(angle)))
    offset = data - [145, center_y]
    diff = offset - axes @ np.linalg.lstsq(axes, offset, rcond=None)[0]
    return np.sqrt(np.mean(np.sum(diff**2, axis=1)))


out = csv.writer(sys.stdout)
out.writerow(["part","tips","count","rms_px","loo_rms_px","cx","cy","at_y146","at_y149","at_y152"])
for name,(low,high,pts) in samples.items():
    for n in range(low, high):
        err, loo, center = residuals(np.array(pts),n)
        sweep = [centered(np.array(pts), n, y) for y in [146,149,152]] if name=="windingWheel" else ["","",""]
        out.writerow([name,len(pts),n,*np.round([err,loo,*center],4),*[round(e,4) if e!="" else "" for e in sweep]])
