"""Reproject registered marks onto both exported carrier profiles.

Run from the checkout with the path to the revision 37 GLB and an output
directory. The outline measurements are estimates, not independent validation.
"""

import argparse
import csv
from pathlib import Path

import numpy as np
import trimesh
from assembly import MODEL


def section(path, height):
    scene = trimesh.load_scene(path, process=False)
    lines = []
    for n in scene.graph.nodes_geometry:
        if scene.graph.transforms.parents[n] != "arm":
            continue
        mat, key = scene.graph[n]
        mesh = scene.geometry[key].copy().apply_transform(mat)
        lines.extend(
            trimesh.intersections.mesh_plane(mesh, [0, 0, 1], [0, 0, height])[:, :, :2]
        )
    # Retain internal seams on the older three-piece model. The nearest
    # edge distance can therefore favor the older section.
    lines = np.asarray(lines)
    lines = lines[np.min(lines[:, :, 0], axis=1) < 4.9]
    # Fit a circle on the outermost 0.15 model mm of the rounded end.
    # Use the exported section so a moved tip changes the measured error.
    points = np.unique(lines.reshape(-1, 2), axis=0)
    arc = points[points[:, 0] < points[:, 0].min() + 0.15]
    matrix = np.column_stack((2 * arc, np.ones(len(arc))))
    fit, _, rank, _ = np.linalg.lstsq(matrix, np.sum(arc**2, axis=1), rcond=None)
    assert rank == 3 and len(arc) >= 12
    radii = np.linalg.norm(arc - fit[:2], axis=1)
    assert np.ptp(radii) < 0.005, "Check the tip profile before fitting a circle"
    return lines, fit[:2].round(3)


def distances(points, segments):
    a = segments[:, 0]
    u = segments[:, 1] - a
    v = points[:, None] - a
    t = np.clip(np.sum(u * v, axis=2) / np.maximum(1e-16, np.sum(u * u, axis=1)), 0, 1)
    return np.linalg.norm(v - t[:, :, None] * u, axis=2).min(axis=1)


def compare(rows, profiles):
    controls = [r for r in rows if r["role"] == "control"]

    def points(data):
        return np.array([[float(r[k]) for k in ("px", "py")] for r in data])

    A = np.array([[float(r["x"]), float(r["y"]), 1] for r in controls])
    B = points(controls)
    M, _, rank, _ = np.linalg.lstsq(A, B, rcond=None)
    assert rank == 3
    yield [
        "fit",
        len(controls),
        *M.flatten(),
        np.sqrt(np.mean(np.sum((A @ M - B) ** 2, axis=1))),
    ]
    tip = points([r for r in rows if r["role"] == "estimate"])[0]
    edges = points([r for r in rows if r["role"] == "outline"])
    for rev, segments, center in profiles:
        predict = center @ M[:2] + M[2]
        section = segments @ M[:2] + M[2]
        d = distances(edges, section) if len(edges) else None
        yield [
            rev,
            *tip,
            *predict,
            np.linalg.norm(tip - predict),
            len(edges),
            np.median(d) if len(edges) else "",
            np.max(d) if len(edges) else "",
        ]


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("previous", type=Path)
    cli.add_argument("output", type=Path)
    args = cli.parse_args()
    args.output.mkdir(exist_ok=True, parents=True)
    profiles = [
        ("37", *section(args.previous, 2.66)),
        ("38", *section(MODEL, 2.475)),
    ]
    with Path(__file__).with_name("carrier-picks.csv").open() as f:
        rows = list(csv.DictReader(f))
    with (
        (args.output / "carrier-photos.csv").open("w") as f,
        (args.output / "carrier-fit.csv").open("w") as a,
        (args.output / "carrier-section.csv").open("w") as b,
    ):
        w, fit, lines = map(csv.writer, (f, a, b))
        w.writerow(
            [
                "source",
                "revision",
                "x",
                "y",
                "predicted_x",
                "predicted_y",
                "distance_px",
                "edges",
                "median_px",
                "max_px",
            ]
        )
        fit.writerow(
            ["source", "count", "xx", "xy", "yx", "yy", "tx", "ty", "control_rms"]
        )
        lines.writerow(["revision", "x1", "y1", "x2", "y2"])
        for rev, segments, _ in profiles:
            for segment in segments:
                lines.writerow([rev, *segment.flatten()])
        for name in dict.fromkeys(row["source"] for row in rows):
            group = [r for r in rows if r["source"] == name]
            for kind, *result in compare(group, profiles):
                if kind == "fit":
                    fit.writerow([name, *result])
                else:
                    w.writerow([name, kind, *result])


if __name__ == "__main__":
    main()
