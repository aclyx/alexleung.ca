"""Locate a possible rear stem-side pivot face in DTK 34.

Run at the project root with ref-006.jpg from the audit after pdfimages -j.
The lever and suspected cap do not enter the 13-landmark plate fit.
"""

import argparse
from hashlib import sha256
from pathlib import Path

import numpy as np
import trimesh
from assembly import MODEL
from keyless_registration import fit
from PIL import Image
from plate_registration import CONTROLS
from scipy.ndimage import label
from support_service import FIXINGS, PLATE


def check(source):
    assert (
        sha256(source.read_bytes()).hexdigest()
        == "a7ae98f1b7789d284365cb95868de8e2f23d2727a2487ca4c7dd6a12adacf69e"
    )
    img = np.array(Image.open(source).convert("L"))
    crop = img[200:247, 857:907]
    marks = []
    for threshold in (105, 110, 115, 120, 125, 130):
        labels, _ = label(crop >= threshold)
        i = labels[22, 22]
        assert i
        y, x = np.where(labels == i)
        assert 15 < np.ptp(x) < 25 and 15 < np.ptp(y) < 25
        print(
            "Threshold, component pixels and extent",
            threshold,
            len(x),
            np.ptp(x),
            np.ptp(y),
        )
        marks.append([857 + x.mean(), 200 + y.mean()])
    target = np.mean(marks, axis=0)
    print("Estimated centres", marks)
    scene = trimesh.load_scene(MODEL, process=False)
    lever = scene.graph["settingLever"][0][:2, 3]
    xy = np.asarray(PLATE[34][:7] + FIXINGS[34])
    camera = fit(CONTROLS, xy, -1)
    point = camera(np.array([lever]))[0]
    rms = np.sqrt(np.mean(np.sum((xy - camera(CONTROLS)) ** 2, axis=1)))
    print("Projection", point, "distance", np.linalg.norm(point - target), "RMS", rms)
    dist = []
    for i in range(len(xy)):
        choose = np.arange(len(xy)) != i
        pred = fit(CONTROLS[choose], xy[choose], -1)(np.array([lever]))[0]
        dist.append(np.linalg.norm(pred - target))
    print("Leave-one-out misses", min(dist), max(dist))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("image", type=Path)
    check(parser.parse_args().image)
