"""Check the 3861 component inventory against the exported GLB scenes.

The external audit numbers denote groups, not GLB node positions or parts
counts. 'part' is the viewer selection ID (several groups can share one).
Physical = identifiable item, composite = multiple items, split = part of
an item, proxy = illustrative or uncertain embodiment, teaching = overlay.
No status certifies geometry. DTK numbers index PHOTO-INDEX-31.csv.
"""

import argparse
import csv
import json
from pathlib import Path
import struct

HERE = Path(__file__).resolve().parent
ASSETS = HERE.parents[2] / "public/assets/moonwatch"
COLUMNS = "number group part counterpart shape status reference comments".split()
SOURCES = {"DIAL-FIT.md", "EXTERIOR-AUDIT.md", "CHRONOGRAPH-AUDIT.md", "CONTROLS.md"}
STATUSES = {"physical", "composite", "split", "proxy", "teaching"}
# Keep the original 102 audit keys stable. Append the separately identified
# blade and fixing at 103. The GLB itself has no audit numbers.
AUDIT_ORDER = """
plate bridge intermediateBridge escapeBridge centerBridge balanceCock dialPlate
dialSupport barrel arbor coil lid center third fourth intermediate escape fork roller
balance spring drive coupling arm clutchSpring runner counter minuteJumper minuteLeaf
jumperSeat heart minuteHeart works transfer finger cam camPivot hammerFeet hammer brake
upperLever resetTrip tripSpring hammerBolt boltSpring boltGuide brakePivot startPivot
buttonScrews levers camJumper hammerSpring switchTail supports pawl lowerLever
resetScale cannon motion hourWheel hourClutch hourRecorder hourLock hourSwitch
lockSpring hourHammer hourSlide hourBridge settingBridge crown stem windingPinion
slidingPinion windingWheel ratchet click clickSpring settingGear settingIdler
settingLever yoke yokeSpring balanceStop subplate dial bezel second minutes hours hour
minute sweep caseBand rim frontGlass rearGlass lowerSleeve upperSleeve lowerPusher
lowerPusherRod upperPusher upperPusherRod dialBlade
""".split()


def inventory(path):
    with (HERE.parent / "PHOTO-INDEX-31.csv").open(
        encoding="utf-8-sig", newline=""
    ) as f:
        photos = {r["photo"] for r in csv.DictReader(f)}
    expected = {name: f"{n:03d}" for n, name in enumerate(AUDIT_ORDER, 1)}
    rows = {}
    with path.open(encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f, strict=True)
        if reader.fieldnames != COLUMNS:
            raise ValueError(f"{path} needs {COLUMNS}")
        for row in reader:
            if None in row or not all((v or "").strip() for v in row.values()):
                raise ValueError(f"Missing or extra fields on line {reader.line_num}")
            name, status, ref = row["group"], row["status"], row["reference"]
            if name in rows or expected.get(name) != row["number"]:
                raise ValueError(
                    f"Duplicate or incorrect audit key {row['number']} {name}"
                )
            if status not in STATUSES or (status == "teaching") != (
                name == "resetScale"
            ):
                raise ValueError(f"Invalid status for {name}: {status}")
            if ref.startswith("DTK "):
                if not set(ref[4:].split("/")) <= photos:
                    raise ValueError(f"Unknown DTK view for {name}: {ref}")
            elif ref not in SOURCES or not (HERE.parent / ref).is_file():
                raise ValueError(f"Unknown reference for {name}: {ref}")
            rows[name] = row
    if len(expected) != 103 or rows.keys() != expected.keys():
        raise ValueError(
            f"Incomplete inventory. Missing {expected.keys() - rows.keys()}"
        )
    return rows


def observations(rows):
    """Reverse lookup. A location may be a void or an adjacent landmark."""
    keys = set()
    with (HERE.parent / "PHOTO-INDEX-31.csv").open(
        encoding="utf-8-sig", newline=""
    ) as f:
        for mark in csv.DictReader(f):
            photo, point = int(mark["photo"]), int(mark["point"])
            key = photo, point
            if key in keys or not 0 <= photo <= 46 or point <= 0:
                raise ValueError(f"Invalid or repeated feature {key}")
            keys.add(key)
            ref = rows.get(mark["related_group"])
            if not ref or ref["status"] == "teaching":
                raise ValueError(f"Feature {key} needs a physical review group")
            if mark["identity"] not in ("candidate", "location"):
                raise ValueError(f"Unknown classification at {key}")
            for name, extent in (("x", "width"), ("y", "height")):
                if not 0 <= float(mark[name]) < float(mark[extent]):
                    raise ValueError(f"Off-image feature {key}")
            # The source caption identifies the loose cylinder. Whether the
            # model's fixed insert represents this cylinder is still open.
            special = {
                (1, 8): "Separate curved blade. Toe position under the installed spacer unresolved.",
                (1, 9): "Large screw beside the curved blade. Seat association inferred.",
                (13, 9): "Two-eye lower brake candidate. Detached in a batch.",
                (
                    29,
                    10,
                ): "Stem release seen loose. Only a fixed candidate insert modeled",
                (44, 7): "Loose pink setting. Lower balance bearing candidate, still unassigned",
            }
            yield {
                **mark,
                "audit": ref["number"],
                "status": ref["status"],
                "counterpart": ref["counterpart"],
                "model_shape": ref["shape"],
                "limits": special.get(key, ref["comments"]),
            }
    if len(keys) != 329 or {i for i, _ in keys} != set(range(47)):
        raise ValueError("Review DTK source coverage against the 329 indexed marks")


def load_glb(path):
    with path.open("rb") as f:
        magic, version, size, length, kind = struct.unpack("<4sIII4s", f.read(20))
        if (magic, version, size, kind) != (b"glTF", 2, path.stat().st_size, b"JSON"):
            raise ValueError(f"Invalid GLB header for {path}")
        return json.loads(f.read(length))


def check_scene(scene, rows):
    nodes = scene["nodes"]
    (root,) = scene["scenes"][scene["scene"]]["nodes"]
    seen, used = set(), {root}
    for index in nodes[root]["children"]:
        group = nodes[index]
        name = group["name"]
        if name not in rows or name in seen:
            raise ValueError(f"Unexpected or duplicate GLB group {name}")
        if group["extras"]["part"] != rows[name]["part"]:
            raise ValueError(f"Wrong viewer part for {name}")
        if name == "resetScale" and group["extras"].get("section") != "reset":
            raise ValueError("Reset overlay outside its teaching section")
        if "mesh" in group or not group.get("children"):
            raise ValueError(f"Invalid or empty GLB group {name}")
        seen.add(name)
        used.add(index)
        for child in group["children"]:
            node = nodes[child]
            if (
                child in used
                or node.get("children")
                or "part" in node.get("extras", {})
            ):
                raise ValueError(f"Shared or nested mesh node in {name}")
            used.add(child)
            primitives = scene["meshes"][node["mesh"]]["primitives"]
            if not primitives:
                raise ValueError(f"No triangles in {name}")
            for primitive in primitives:
                vertices = scene["accessors"][primitive["attributes"]["POSITION"]][
                    "count"
                ]
                count = (
                    scene["accessors"][primitive["indices"]]["count"]
                    if "indices" in primitive
                    else vertices
                )
                if (
                    primitive.get("mode", 4) != 4
                    or vertices < 3
                    or count < 3
                    or count % 3
                ):
                    raise ValueError(f"Invalid triangle list in {name}")
    if seen != rows.keys():
        raise ValueError(f"Missing GLB groups {rows.keys() - seen}")
    if used != set(range(len(nodes))) or "mesh" in nodes[root]:
        raise ValueError("Unaccounted GLB nodes or ungrouped root geometry")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--observations",
        type=Path,
        help="Write a reverse index from DTK marks to model groups",
    )
    args = parser.parse_args()
    rows = inventory(HERE / "components.csv")
    marks = list(observations(rows))
    print(
        len(marks),
        "DTK landmarks including",
        sum(m["identity"] == "candidate" for m in marks),
        "candidates",
    )
    for asset in ("movement.glb", "movement.viewer.glb"):
        path = ASSETS / asset
        if asset == "movement.viewer.glb" and not path.exists():
            print(
                f"{asset} absent. Run yarn moonwatch:pack to check the viewer export."
            )
            continue
        check_scene(load_glb(path), rows)
        print(
            f"{asset}: {len(rows)} audit keys and viewer IDs matched, including one teaching overlay"
        )
    if args.observations:
        with args.observations.open("w", encoding="utf-8", newline="") as stream:
            out = csv.DictWriter(stream, list(marks[0]))
            out.writeheader()
            out.writerows(marks)
