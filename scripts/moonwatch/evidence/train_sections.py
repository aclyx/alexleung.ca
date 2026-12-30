"""Check exported stepped staffs, reverse settings and working shoulders.

Run at the repository root with assembly.py's environment. An optional
first argument replaces the GLB. All dimensions are model regressions.
"""

import sys
from math import cos, tau

import numpy as np
import trimesh
from assembly import MODEL
from chrono_bridge import axis, body, distance, solids
from fork_service import section
from gears import rotation
from power_path import angular_step, overlap, radii, teeth
from supports import links, pieces, runner_links
from test_fork import tip_centres


def crossing(mesh, z):
    return mesh.bounds[0, 2] < z < mesh.bounds[1, 2]


def cylinder(scene, name, z, outer, contact=None):
    xy = axis(scene, name)
    (part,) = [
        m
        for m in solids(scene, name, contact=contact)
        if crossing(m, z) and abs(radii(m, xy).max() - outer) < 2e-6
    ]
    assert angular_step(part, xy, outer) < 0.32
    return part


def watch_staff(scene):
    # Each shoulder must connect the two sections and stop *before*
    # reaching the narrower passage. Verify the two ends of each land.
    for group, tag, stations in (
        (
            "runner",
            "runnerStaff",
            (
                (-5.787, -5.436, 0.097),
                (-5.454, -2.46, 0.133),
                (-2.48, 2.183, 0.21),
            ),
        ),
        (
            "counter",
            None,
            (
                (-3.765, -1.007, 0.129),
                (-1.026, 1.555, 0.222),
            ),
        ),
    ):
        parts = []
        for lo, hi, radius in stations:
            post = cylinder(scene, group, (lo + hi) / 2, radius, tag)
            np.testing.assert_allclose(post.bounds[:, 2], [lo, hi], rtol=0, atol=2e-6)
            if parts:
                assert overlap(parts[-1], post) > 0.017
                assert distance(body(parts[-1]), body(post)) <= 0
            parts.append(post)
        print(
            group, "stepped shaft lengths", np.round([m.extents[2] for m in parts], 4)
        )

    # The tube has to support the independent sweep staff on both
    # sides of the step. Use all triangles of both bodies in each test.
    tube = body(trimesh.util.concatenate(list(solids(scene, "center"))))
    for z, r in ((-3.12, 0.133), (-1.5, 0.21)):
        post = cylinder(scene, "runner", z, r, "runnerStaff")
        gap = distance(tube, body(post))
        assert 0.017 < gap < 0.019, (z, r, gap)
        print("runner in center", z, gap)
    # Negative controls. Bring the wider shoulder into the next bore
    # without changing either radius or moving the receiving surface.
    assert distance(tube, body(post.copy().apply_translation([0, 0, -0.1]))) <= 0
    minute = body(trimesh.util.concatenate(list(solids(scene, "minute"))))
    post = cylinder(scene, "runner", -3.12, 0.133, "runnerStaff")
    # The deeper cannon socket leaves a thin roof around the minute
    # eye. Only the 0.097 tip passes through it. At the old 0.140
    # displacement the 0.133 shoulder now has 0.043 left to travel.
    tip = cylinder(scene, "runner", -5.75, 0.097, "runnerStaff")
    assert 0.029 < distance(minute, body(tip)) < 0.031
    for travel in (0, 0.140, 0.182, 0.184):
        shifted = post.copy().apply_translation([0, 0, -travel])
        gap = distance(minute, body(shifted))
        if travel < 0.183:
            assert abs(gap - (0.183 - travel)) < 2e-6, (travel, gap)
        else:
            assert gap <= 0, "runner shoulder passed through the minute eye"
        print("runner shoulder to minute eye", travel, gap)
    print("rejected runner shoulders inside center and minute eye")

    # The pinion sits on the outside of a stationary pipe on the
    # counter axis. Check the full shape of both passages, including
    # the lower rim where a straight replacement shaft can bind.
    wheel = body(trimesh.util.concatenate(list(solids(scene, "windingWheel"))))
    shank = cylinder(scene, "counter", 0, 0.222)
    gap = distance(wheel, body(shank))
    assert 0.065 < gap < 0.069, gap
    print("counter in winding sleeve", gap)

    # The widened sleeve must still face the annular top of the ruby.
    # Test the two adjacent seats directly, outside the moving rim.
    xy = axis(scene, "counter")
    (jewel,) = (
        m
        for m in solids(scene, "plate", "ruby")
        if np.linalg.norm(m.bounds.mean(0)[:2] - xy) < 1e-5
    )
    (sleeve,) = (
        m
        for m in solids(scene, "windingWheel", "steel")
        if crossing(m, -0.5) and np.linalg.norm(m.bounds.mean(0)[:2] - xy) < 1e-5
    )
    gap = distance(body(jewel), body(sleeve))
    assert abs(gap - 0.003) < 2e-6, ("offset sleeve to jewel", gap)
    # A pure axial overtravel must strike the flat.
    # A head which only clears a chamfer can miss the support entirely.
    top, bottom = jewel.bounds[1, 2], sleeve.bounds[0, 2]
    outer = radii(jewel, xy)[abs(jewel.vertices[:, 2] - top) < 1e-6].max()
    inner = radii(sleeve, xy)[abs(sleeve.vertices[:, 2] - bottom) < 1e-6].min()
    assert outer * cos(tau / 144) - inner > 0.012
    assert (
        distance(body(jewel), body(sleeve.copy().apply_translation([0, 0, -0.004])))
        <= 0
    )
    print("fixed sleeve to counter jewel", gap, "rejected 0.004 axial overtravel")

    fourth_journal(scene)


def fourth_journal(scene):
    # DTK 33. The flutes continue to a narrow journal running through
    # both the bridge jewel and the split drive. Check the actual seat
    # on each side, including the upper end exposed when it is lifted.
    center = axis(scene, "fourth")
    pinion = teeth(scene, "fourth", 10)
    post = cylinder(scene, "fourth", 1.74, 0.173)
    lip = cylinder(scene, "fourth", 3.5, 0.173)
    end = cylinder(scene, "fourth", 3.54, 0.154)
    np.testing.assert_allclose(
        [*pinion.bounds[:, 2], end.bounds[1, 2]], [0.13, 1.595, 3.55], rtol=0, atol=2e-6
    )

    def seat(material):
        (piece,) = [
            m
            for m in solids(scene, "bridge", material)
            if np.linalg.norm(m.bounds.mean(0)[:2] - center) < 0.01
        ]
        return piece

    jewel, collar = seat("ruby"), seat("polish")
    assert distance(body(jewel), body(collar)) <= 0
    deck = body(trimesh.util.concatenate(list(solids(scene, "bridge", "stripes"))))
    assert distance(body(collar), deck) <= 0, "floating journal"
    bore = radii(jewel, center).min()
    step = angular_step(jewel, center, bore)
    gap = distance(body(post), body(jewel))
    assert bore * cos(step / 2) - radii(post, center).max() > 0.0176
    assert 0.0176 < gap < 0.0181 and overlap(post, jewel) > 0.26
    assert distance(body(post), body(lip)) <= 0
    assert distance(body(lip), body(end)) <= 0
    sleeve = trimesh.util.concatenate(list(solids(scene, "drive")))
    np.testing.assert_allclose(sleeve.bounds[:, 2], [1.896, 3.533], rtol=0, atol=2e-6)
    drive = body(sleeve)
    on_axis = body(pinion)
    on_axis.setTranslation(np.r_[center, 0])
    assert distance(on_axis, body(post)) <= 0
    for other in (on_axis, drive):
        gap_z = distance(body(jewel), other)
        assert 0.0199 < gap_z < 0.0201
    assert 0.013 < distance(body(post), drive) < 0.014
    # Overshift the post radially and then advance each shoulder into
    # the jewel. An axial overlap test alone misses these collisions.
    off = post.copy().apply_translation([0.019, 0, 0])
    assert distance(body(off), body(jewel)) <= 0
    on_axis.setTranslation(np.r_[center, 0.021])
    drive.setTranslation(np.array([0, 0, -0.021]))
    assert distance(on_axis, body(jewel)) <= 0
    assert distance(drive, body(jewel)) <= 0
    print("fourth upper jewel gap, shoulder headroom", gap, gap_z)
    fourth_release(scene, pinion, post, lip)


def fourth_release(scene, pinion, post, lip):
    # The third now lifts along the same tooth form that drives the
    # fourth. Its tip circle only needs to clear the *round* parts of
    # the upper staff. Test the edges separately through a mesh pitch.
    center, third = axis(scene, "fourth"), axis(scene, "third")
    wheel = teeth(scene, "third", 75)
    envelope = np.linalg.norm(third - center) - radii(wheel, np.zeros(2)).max()
    margin = envelope - max(radii(m, center).max() for m in (post, lip))
    assert 0.1557 < margin < 0.1559
    a, b = body(wheel), body(pinion)
    b.setTranslation(np.r_[center - third, 0])
    gaps = []
    for shift in (0, 0.0485, 0.35, 0.72):
        a.setTranslation(np.array([0, 0, shift]))
        for phase in np.linspace(0, 1, 65):
            a.setRotation(rotation(phase * tau / 75, False))
            b.setRotation(rotation(-phase * tau / 10, False))
            gaps.append(distance(a, b))
        # Advance the driven tooth out of its gap at this same lift.
        b.setRotation(rotation((-1 + 0.12) * tau / 10, False))
        assert distance(a, b) <= 0, ("missing flanks", shift)
    assert min(gaps) > 0 and max(gaps) < 0.002
    print("third to fourth through lift", len(gaps), min(gaps), max(gaps))
    # A 0.416 round shoulder matches one loose width but interrupts
    # separation after 0.0485 mm. Keep that control on the same axis.
    trial = trimesh.creation.cylinder(0.416, height=0.66, sections=96)
    oversized = body(trial.apply_translation(np.r_[center, 0.984 + 0.33]))
    rim = body(wheel.copy().apply_translation(np.r_[third, 0]))
    assert distance(oversized, rim) > 0.0479
    for shift in (0.0485, 0.35, 0.72):
        rim.setTranslation(np.array([0.0, 0.0, shift]))
        assert distance(body(post), rim) > 0.1557
        assert distance(body(lip), rim) > 0.1557
        assert distance(oversized, rim) <= 0, ("oversize journal passed", shift)


def friction(scene):
    # DTK 33. The lower pipe projects beyond the entire friction land.
    shaft = cylinder(scene, "center", -3, 0.3836)
    guide = cylinder(scene, "center", -3.3, 0.372)
    assert abs(guide.bounds[0, 2] + 3.39) < 2e-6
    assert abs(overlap(guide, shaft) - 0.6) < 2e-6
    pipe = cylinder(scene, "cannon", -3, 0.578)
    bore = radii(pipe, np.zeros(2)).min()
    # Inscribed cylinder of the bore minus the widest vertex. This
    # holds at arbitrary relative phases, including between samples.
    step = angular_step(pipe, np.zeros(2), bore)
    bound = bore * cos(step / 2) - radii(shaft, np.zeros(2)).max()
    assert 0.00018 < bound < 0.00021 and overlap(shaft, pipe) > 0.599
    moving = body(trimesh.util.concatenate(list(solids(scene, "center"))))
    sleeve = body(trimesh.util.concatenate(list(solids(scene, "cannon"))))
    gaps = []
    for a in np.linspace(0, tau, 193):
        moving.setRotation(rotation(a, False))
        gaps.append(distance(moving, sleeve))
    assert bound - 2e-6 < min(gaps) < bound + 2e-6
    assert max(gaps) < 0.00041
    print(
        "center inside cannon, chord bound, sampled extrema",
        bound,
        min(gaps),
        max(gaps),
    )
    moving.setTranslation(np.array([0.001, 0.0, 0.0]))
    assert distance(moving, sleeve) <= 0, "offset center tube"
    print("rejected offset friction land")


def reverse(scene):
    # DTK 45, two large settings and three smaller ones. Fit into the
    # common plate, with a retained rim and a recessed shoulder. The
    # image cannot establish the actual depth or number of jewels.
    rear = list(solids(scene, "dialPlate", "ruby"))
    assert len(rear) == 5
    steel = list(solids(scene, "dialPlate", "steel"))
    (skin,) = [
        m
        for m in solids(scene, "dialPlate", "silver")
        if min(m.extents[:2]) > 20 and m.extents[2] < 0.05
    ]
    plate = body(trimesh.util.concatenate(list(solids(scene, "plate"))))
    for name, radius in (
        ("third", 0.62),
        ("fourth", 0.633),
        ("intermediate", 0.45),
        ("escape", 0.45),
        ("fork", 0.45),
    ):
        xy = axis(scene, name)

        def centered(m, xy=xy):
            return np.linalg.norm(m.bounds.mean(0)[:2] - xy) < 0.001

        (setting,) = filter(centered, rear)
        (rim,) = filter(centered, steel)
        r = radii(setting, xy)
        assert angular_step(setting, xy, r.max()) < 0.09
        np.testing.assert_allclose(
            [r.min(), r.max(), *setting.bounds[:, 2]],
            [0.17 if name == "fourth" else 0.125, radius, -2.139, -1.872],
            rtol=0,
            atol=2e-6,
        )
        assert distance(body(rim), body(setting)) <= 0
        assert distance(body(rim), body(skin)) <= 0
        gap = distance(plate, body(setting))
        assert 0.0059 < gap < 0.0061, (name, gap)
        print("reverse face", name, round(r.max(), 5), "floor clearance", round(gap, 6))
        blocked = setting.copy().apply_translation([0, 0, 0.01])
        assert distance(plate, body(blocked)) <= 0, "setting should strike counterbore"


def escapement(scene):
    # Project *both* edges of the neck and the working and return
    # flanks of each long tooth. The last station in each series
    # guards the transition back to the existing contact land.
    def check(mesh, xy, directions, cuts):
        local = mesh.vertices[:, :2] - xy
        for a in directions:
            c, s = np.cos(a), np.sin(a)
            faces = (local @ [[c, -s], [s, c]])[mesh.faces]
            for at, left, right in cuts:
                values = section(faces, 0, at)
                values = values[abs(values) < 0.57]  # exclude adjacent arms
                assert values.size
                # Nominal section limits rounded to 0.001 mm. Allow
                # rounding and small changes to curve subdivision.
                np.testing.assert_allclose(
                    [values.min(), values.max()], [left, right], rtol=0, atol=0.001
                )

    (neck,) = solids(scene, "fork", contact="forkTail")
    check(
        neck,
        axis(scene, "fork"),
        [1.136734],  # 1.224 rad in the bridge frame, turned by -5 degrees
        [
            (0.52, -0.257, 0.126),
            (0.75, -0.277, 0.100),
            (0.95, -0.183, 0.101),
            (1.05, -0.150, 0.099),
            (1.15, -0.120, 0.107),
            (1.28, -0.115, 0.115),
            (1.34, -0.115, 0.115),
        ],
    )
    (star,) = solids(scene, "escape", contact="long")
    xy = axis(scene, "escape")
    tips = tip_centres(star.vertices - np.r_[xy, 0], 8)
    check(
        star,
        xy,
        np.deg2rad(tips),
        [
            (1.25, -0.390, -0.114),
            (1.35, -0.344, -0.084),
            (1.48, -0.269, -0.045),
            (1.69, -0.149, 0.041),
        ],
    )
    print("seven fork neck sections and four sections on each of eight star arms")


def train(scene):
    # Check actual coverage separately from the outline and drive ratio.
    for name, count, peer, leaves, end, expected in (
        ("barrel", 86, "center", 12, 1.67, 0.21),
        ("intermediate", 78, "escape", 13, 0.221, 0.097),
    ):
        wheel, pinion = teeth(scene, name, count), teeth(scene, peer, leaves)
        dz = overlap(wheel, pinion)
        assert abs(pinion.bounds[1, 2] - end) < 2e-6 and abs(dz - expected) < 2e-6
        print(name, peer, "pinion top, axial engagement", end, round(dz, 5))
        # A detached-image fit that moves the center pinion up to
        # z = 0.85 leaves no mesh with the available drum wall.
        if name == "barrel":
            lifted = pinion.copy().apply_translation([0, 0, 0.85 - pinion.bounds[0, 2]])
            assert overlap(wheel, lifted) < -0.77
            # Bringing the web down by the 0.866 inferred from DTK
            # 33 instead would cross the underside of group 004.
            web = teeth(scene, "center", 80)
            bridge = body(trimesh.util.concatenate(list(solids(scene, "escapeBridge"))))
            assert distance(body(web), bridge) > 0.46
            web.apply_translation([0, 0, -0.866])
            assert distance(body(web), bridge) <= 0
            print("rejected raised center pinion and lowered center web")
    for name in (
        "center",
        "cannon",
        "runner",
        "counter",
        "fourth",
        "drive",
        "escape",
        "fork",
    ):
        joints = pieces(scene.subscene(name))[name]
        if name == "runner":
            runner_links(scene, joints)
        else:
            assert max(row[5] for row in links(joints)) < 1e-5, name


if __name__ == "__main__":
    loaded = trimesh.load_scene(
        sys.argv[1] if len(sys.argv) > 1 else MODEL, process=False
    )
    watch_staff(loaded)
    friction(loaded)
    reverse(loaded)
    train(loaded)
    escapement(loaded)
