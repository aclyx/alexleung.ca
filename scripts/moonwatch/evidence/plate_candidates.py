"""Follow three possible receiver holes between DTK 31 and 46.

The first four reference points are raised train axes. Exclude those points.
This establishes correspondence on the plate only, not thread identification.
"""

import csv
import sys

import numpy as np
from bridge_service import homography, project

pts31 = [
    [547, 381],
    [375, 531],
    [407, 417],
    [486, 179],
    [452, 631],
    [647, 617],
    [561, 647],
    [607, 696],
    [594, 548],
    [687, 751],
    [436, 756],
    [260, 675],
    [933, 479],
    [685, 126],
    [193, 499],
    [207, 262],
    [299, 432],
    [195, 618],
    [159, 561],
    [226, 675],
    [701, 266],
    [203, 397],
    [841, 538],
    [848, 465],
    [788, 374],
    [861, 376],
    [903, 351],
    [910, 433],
    [258, 286],
    [245, 550],
]
pts46 = [
    [548, 402],
    [369, 525],
    [414, 426],
    [541, 206],
    [424, 617],
    [619, 626],
    [531, 645],
    [570, 702],
    [575, 553],
    [640, 763],
    [388, 737],
    [241, 631],
    [931, 526],
    [730, 145],
    [185, 453],
    [234, 225],
    [301, 401],
    [171, 569],
    [146, 508],
    [196, 625],
    [723, 287],
    [213, 352],
    [833, 575],
    [838, 504],
    [794, 405],
    [866, 417],
    [914, 397],
    [902, 478],
    [279, 251],
    [230, 511],
]


def report():
    ref = pts31[4:]
    dest = pts46[4:]
    cam = homography(ref, dest)
    w = csv.writer(sys.stdout, lineterminator="\n")
    w.writerow(
        [
            "role",
            "x31",
            "y31",
            "x46",
            "y46",
            "projected_x46",
            "projected_y46",
            "error_px",
        ]
    )
    for role, p, q in [("control", p, q) for p, q in zip(ref, dest, strict=True)] + [
        ("rim", [220, 205], [257, 170]),
        ("counter", [836, 339], [850, 375]),
        ("drive", [230, 637], [204, 594]),
    ]:
        xy = project(cam, [p])[0]
        w.writerow([role, *p, *q, *np.round(xy, 3), round(np.linalg.norm(xy - q), 3)])


if __name__ == "__main__":
    report()
