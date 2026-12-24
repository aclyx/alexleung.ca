"""Additional 3861 checks in the 880 x 495 player, without controls.

Xbiao aXo58ITFG7c. Screen seconds use the integer player display. The
operator selected 30% and 80% and stepped in five-second increments.
The white dial and older CK2998 inserts are excluded. The 217 s right
half is an illustration and may repeat another already known view.
"""

import csv
import re
from pathlib import Path
import json
import subprocess
import sys

import numpy as np

# Left, right, six, center hand cap, white register x/y half span,
# then hand endpoints. Apertures are estimates over all visible edges.

data = {
    85: (
        [292, 217],
        [541, 290],
        [371, 374],
        [409, 241],
        (88, 85),
        dict(
            hour=[302, 109],
            minute=[688, 162],
            tail=[419, 311],
            small=[261, 150],
            minrec=[571, 211],
            hourrec=[418, 310],
        ),
    ),
    86: (
        [325, 200],
        [518, 292],
        [369, 339],
        [417, 235],
        (73.5, 69.5),
        dict(
            hour=[347, 114],
            minute=[650, 211],
            tail=[407, 295],
            small=[319, 141],
            minrec=[548, 237],
            hourrec=[412, 292],
        ),
    ),
    91: (
        [282, 221],
        [454, 243],
        [354, 323],
        [359, 229],
        (58, 60),
        dict(
            hour=[273, 145],
            minute=[524, 129],
            tail=[318, 190],
            small=[333, 245],
            minrec=[499, 211],
            hourrec=[365, 266],
        ),
    ),
    96: (
        [333, 233],
        [598, 69],
        [555, 246],
        [457, 118],
        (107, 84),
        dict(hour=[237, 160], tail=[545, 86], small=[254, 282], hourrec=[532, 179]),
    ),
    101: (
        [415, 302],
        [498, 178],
        [524, 279],
        [455, 232],
        (52.5, 49),
        dict(
            hour=[354, 278],
            minute=[467, 85],
            tail=[503, 234],
            small=[371, 312],
            minrec=[465, 147],
            hourrec=[497, 243],
        ),
    ),
}

shots = {
    217: dict(
        center=(639, 230),
        counter=(568, 192),
        drive=(705, 272),
        cam=(544, 310),
        brake=(586, 282),
        balance=(729, 194),
        clutch=(630, 289),
    ),
    222: dict(
        center=(403, 218),
        counter=(353, 116),
        drive=(453, 325),
        cam=(215, 283),
        brake=(295, 262),
        balance=(573, 215),
        clutch=(344, 301),
    ),
    227: dict(
        center=(436, 160),
        drive=(597, 364),
        cam=(118, 349),
        brake=(260, 286),
        balance=(733, 93),
        clutch=(378, 350),
    ),
    232: dict(
        center=(428, 205),
        counter=(455, 119),
        drive=(400, 299),
        cam=(224, 174),
        brake=(307, 196),
        balance=(586, 285),
        clutch=(320, 235),
    ),
    237: dict(
        center=(424, 196),
        counter=(326, 31),
        drive=(519, 372),
        cam=(51, 266),
        brake=(210, 253),
        balance=(741, 243),
        clutch=(305, 314),
    ),
}

# Independently picked screws. The actual working point on the yoke
# and the hole near the stud can differ from the apparent head center.
heads = {
    217: {
        "Balance cock screw": (706, 124),
        "Cap screw": (621, 327),
        "Chronograph bridge screw": (631, 160),
        "Lower left screw": (495, 273),
        "Lower lever screw": (685, 333),
        "Upper right screw": (804, 246),
        "Yoke pivot": (771, 263),
    },
    222: {
        "Balance cock screw": (612, 93),
        "Cap screw": (294, 351),
        "Chronograph bridge screw": (470, 104),
        "Lower left screw": (186, 198),
        "Lower lever screw": (366, 405),
        "Upper right screw": (617, 347),
        "Yoke pivot": (554, 349),
    },
    227: {"Lower left screw": (22, 174), "Yoke pivot": (786, 375)},
    232: {
        "Balance cock screw": (705, 222),
        "Cap screw": (243, 246),
        "Chronograph bridge screw": (564, 157),
        "Lower left screw": (265, 113),
        "Lower lever screw": (270, 319),
    },
    237: {
        "Cap screw": (210, 380),
        "Chronograph bridge screw": (554, 34),
        "Lower lever screw": (347, 487),
    },
}
labels = {
    "center": "Runner",
    "counter": "Minute counter",
    "drive": "Drive",
    "cam": "Cam screw",
    "brake": "Brake screw",
    "balance": "Balance",
    "clutch": "Coupling",
}
verification = subprocess.check_output(
    ["node", "scripts/moonwatch/verify.mjs", "--landmarks"], text=True
)
points = json.loads(verification.split("CAMERA ")[-1])
model = {q["name"]: q["xyz"] for q in points}
# The fork screw is tucked into the arc of the bridge on the driving side.
asset = Path("public/assets/moonwatch/movement.glb").read_bytes()
nodes = json.loads(asset[20 : 20 + int.from_bytes(asset[12:16], "little")])["nodes"]
bridge = next(n for n in nodes if n.get("name") == "bridge")
pivot = next(
    q for q in bridge["extras"]["fittings"] if q["title"] == "Coupling yoke pivot"
)
model["Yoke pivot"] = [pivot["x"], -pivot["y"], 3 - pivot["z"] - pivot["height"]]
# Dark red bearing beside the fourth wheel. Manual center estimates at
# player scale, about 2 to 3 px uncertain before the projection error.
# The insert at 217 s is kept separate from the four moving views.
jewel = {
    217: (750, 254),
    222: (535, 324),
    227: (726, 323),
    232: (480, 343),
    237: (668, 400),
}
staff = next(n for n in nodes if n.get("name") == "intermediate")
x, y = staff["matrix"][12:14]
model["Train jewel"] = [x, -y, 3 - 2.514]
# Counterfactual placing the staff exactly under the apparent center
# in the 730 px upright crop, with the same assumed bearing height.
scale = 0.027 * 502 / 343
model["Jewel from upright"] = [(540 - 365.5) * scale, (290 - 371) * scale, 3 - 2.514]
out = csv.writer(sys.stdout)
out.writerow(
    [
        "second",
        "view",
        "feature",
        "observed_x",
        "observed_y",
        "observed_length",
        "model_length",
        "projected_x",
        "projected_y",
        "error_px",
        "flat_fit_px",
        "affine_sensitivity_px",
        "pinhole_px",
        "pinhole_rms_px",
        "inverse_distance",
        "pinhole_x",
        "pinhole_y",
        "expanded_holdout_px",
        "expanded_rms_px",
    ]
)


def row(*args):
    out.writerow(
        [round(float(v), 3) if isinstance(v, (float, np.floating)) else v for v in args]
    )


def rigid_camera(xyz, pixels):
    """Fit the pose and focal length. Assume a centered pinhole lens.

    Optimize in log scale and inverse distance to include the orthographic
    limit. Both signs of initial tilt are tried. No target enters the fit.
    """

    def project(points, params):
        a, b, c, x, y, zoom, inv = params
        sa, sb, sc = np.sin([a, b, c])
        ca, cb, cc = np.cos([a, b, c])
        rot = (
            np.array([[cc, -sc, 0], [sc, cc, 0], [0, 0, 1]])
            @ np.array([[cb, 0, sb], [0, 1, 0], [-sb, 0, cb]])
            @ np.array([[1, 0, 0], [0, ca, -sa], [0, sa, ca]])
        )
        q = points @ rot.T
        return (q[:, :2] * np.exp(zoom) + [x, y]) / (1 + q[:, 2:] * inv) + [440, 247.5]

    def residual(p):
        return (project(xyz, p) - pixels).ravel()

    # The first two controls are the runner and either the minute
    # recorder or fourth wheel, which share a projected diameter.
    dx, dy = (pixels[1] - pixels[0]) / xyz[1, 0]
    best = np.inf
    winner = None
    for tilt in [-0.65, 0.65]:
        p = np.array(
            [
                tilt,
                0,
                np.arctan2(dy, dx),
                *(pixels[0] - [440, 247.5]),
                np.log(np.hypot(dx, dy)),
                0.008,
            ]
        )
        damp = 0.001
        for _ in range(60):
            e = residual(p)
            jac = np.column_stack(
                [(residual(p + v) - e) * 1e6 for v in np.eye(7) * 1e-6]
            )
            normal = jac.T @ jac
            step = np.linalg.solve(
                normal + np.diag(normal.diagonal() + 1) * damp, jac.T @ e
            )
            test = p - step
            test[6] = np.clip(test[6], 0, 0.04)
            if np.linalg.norm(residual(test)) < np.linalg.norm(e):
                p = test
                damp = max(1e-7, damp / 3)
            else:
                damp *= 5
            if np.linalg.norm(step) < 1e-9:
                break
        score = np.linalg.norm(residual(p))
        if score < best:
            best, winner = score, p
    return (
        lambda pt: project(np.array([pt]), winner)[0],
        best / np.sqrt(len(xyz)),
        winner[6],
    )


for t, obs in shots.items():
    keys = [labels[n] for n in obs if n != "clutch"]
    xyz = np.array([model[k] for k in keys])
    uv = np.array([obs[n] for n in obs if n != "clutch"])

    # Affine local projection. The controls exclude the coupling and all
    # target fittings. Compare a flat fit with a height-aware fit and
    # exhaust individual control omissions on the latter.
    def fit(p, n=3, omit=None):
        use = (
            np.arange(len(keys)) != omit
            if omit is not None
            else np.ones(len(keys), bool)
        )
        design = np.column_stack((xyz[use, :n], np.ones(sum(use))))
        assert np.linalg.matrix_rank(design) == n + 1
        return np.r_[p[:n], 1] @ np.linalg.lstsq(design, uv[use], rcond=None)[0]

    project, rms, inv = rigid_camera(xyz, uv)
    targets = {
        "Coupling": obs["clutch"],
        **heads[t],
        "Train jewel": jewel[t],
        "Jewel from upright": jewel[t],
    }
    for key, target in targets.items():
        p = model[key]
        uvp = fit(p)
        spread = max(np.linalg.norm(fit(p, omit=i) - uvp) for i in range(len(keys)))
        # An alternative fit includes additional visible heads while
        # holding out the target and both heads at the bridge fork.
        marks = {labels[k]: v for k, v in obs.items()}
        marks.update(heads[t])
        controls = [
            k for k in marks if k not in (key, "Yoke pivot", "Upper right screw")
        ]
        extended, fit_error, _ = rigid_camera(
            np.array([model[k] for k in controls]),
            np.array([marks[k] for k in controls]),
        )
        row(
            t,
            "rear",
            key,
            *target,
            "",
            "",
            *uvp,
            np.linalg.norm(target - uvp),
            np.linalg.norm(target - fit(p, 2)),
            spread,
            np.linalg.norm(target - project(p)),
            rms,
            inv,
            *project(p),
            np.linalg.norm(target - extended(p)),
            fit_error,
        )


def dial_scale(anchors):
    left, right, six = anchors
    mid = (left + right) / 2
    return np.array([right - mid, six - mid]).T / 93.7


# Body lengths are in catalogue pixels. Hand heights and sapphire can
# shift the apparent center. Use the visible hub of the hand being scored.
hands = {
    name: (float(tip), float(tail))
    for name, tip, tail in re.findall(
        r"Hand (\w+) ([\d.]+) tail ([\d.]+)", verification
    )
}
length = {
    "hour": hands["hour"][0],
    "minute": hands["minute"][0],
    "tail": hands["sweep"][1],
    "small": hands["second"][0],
    "minrec": hands["minutes"][0],
    "hourrec": hands["hours"][0],
}
for t, (left, right, six, center, rad, picks) in data.items():
    anchors = np.array([left, right, six], dtype=float)
    matrix = dial_scale(anchors)
    scales = np.linalg.norm(matrix, axis=1)
    for i, radius in enumerate(rad):
        model_radius = 62.65 * scales[i]
        row(
            t,
            "dial",
            "aperture_" + "xy"[i],
            "",
            "",
            radius,
            model_radius,
            "",
            "",
            abs(model_radius - radius),
            "",
            "",
            *([""] * 7),
        )
    for k, tip in picks.items():
        hub = dict(small=left, minrec=right, hourrec=six).get(k, center)
        delta = np.array(tip) - hub

        def expected(projection):
            return (
                np.linalg.norm(delta)
                * length[k]
                / np.linalg.norm(np.linalg.solve(projection, delta))
            )

        prediction = expected(matrix)
        # Perturb one coordinate of one register hub at a time by 2 px.
        sensitivity = max(
            abs(expected(dial_scale(anchors + step.reshape(3, 2))) - prediction)
            for step in np.vstack((np.eye(6), -np.eye(6))) * 2
        )
        row(
            t,
            "dial",
            k,
            *tip,
            np.linalg.norm(delta),
            prediction,
            "",
            "",
            abs(np.linalg.norm(delta) - prediction),
            "",
            sensitivity,
            *([""] * 7),
        )
