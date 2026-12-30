# Hour recorder rocker and through-pin

## What the service shows

In the [dtK 3861 teardown](https://ameblo.jp/t-watch-blog/entry-12959707282.html),
the rocker on the dial side has a broad, bowed web. DTK 2 shows it
installed and DTK 3 loose with its small end screw still attached.
DTK 4 and 6 expose a pin beside the input end. A nine-landmark affine
fit using adjacent settings and bores places the surrounding opening
within 0.9 and 1.6 px of the empty opening in DTK 37. Omitting one
landmark at a time increases the largest residual to 2.2 px.
DTK 8 shows a plausible source on the loose rear yoke. This is one
uncalibrated service. The association of the pin with the yoke, the
contact plane and the actuation sequence remain inferences.

## Why the hook was wrong

The first wider rocker still curved away from the pin in DTK 2. Its
tip fell on the wrong side of the line from pivot to end screw in both
DTK 2 and DTK 3. The tip reach divided by that span was 1.072 against
0.80–0.87 in those views. Even reaching the nearest side of the pin
required a ratio above 0.95 at the previous pivot. Simply trimming
the end would have disconnected the switch.

An affine registration on seven bearings gives a separate check on
the fixed pivot. Use the center, third, fourth, intermediate, escape,
fork and balance centers. Keep both switch screws, the spring fixing
and the pin out of the camera fit. DTK 37 shows the exposed seats,
45 the bare plate and 46 its opposite face. Use the apparent bore
centers, allowing for the change of face. The spring fixing is hard
to identify in 46 so only the rocker bore is scored there.

| Native pixel error | First wider rocker | Revised | Revised, omit one bearing |
| ------------------ | -----------------: | ------: | ------------------------: |
| DTK 37 rocker      |              26.04 |    3.06 |                 0.49–5.95 |
| DTK 45 rocker      |              22.61 |    3.72 |                 1.66–6.02 |
| DTK 46 rocker      |              21.23 |    9.90 |                8.84–10.87 |
| DTK 37 spring      |              25.74 |   14.07 |               12.19–17.30 |
| DTK 45 spring      |              20.76 |    8.19 |                5.12–11.80 |

Move the rocker journal and its boss from (9.2, −2.84) to
(10.18, −2.535) model mm, the spring fixing to (12.03, −1.83) and
the small head at rest to (7.51, −7.30). Fit the dial support edge
around the larger pivot head. The rear yoke, through-pin, opening
and lock pivot stay in place. The new tip is rounded with a short
working flat on its side. Its signed offset in the pivot-to-screw
frame changes from +0.117 to −0.187 and its reach falls to 0.853.

**Registration still matters.** Using only the center and hour recorder
as in revision 17, DTK 0 and its repeat get worse at the pivot
(1–2 to 22–28 px) and end screw (0–2 to 5–7 px). The archived BV488
and BV489 marks improve at both points, including a drop from 21–30 to
3–13 px at the pivot. Run `node scripts/moonwatch/evidence/registration.mjs`
for those comparisons. Two points cannot resolve an oblique view.
The exposed seats and the agreement of the two tip silhouettes favor
the revised fit. The precise axes remain uncertain.

## Fit to exported geometry

Use the pivot and small screw as anchors for shape only. Measure
the union of the moving triangles, including the captive screw and the
pierced eye, against the loose silhouette in DTK 3. The 16 fits use
vertical scales from 0.80 to 0.95 in steps of 0.05 and grayscale
thresholds of 160, 185, 206 and 220. These are sensitivity checks on
a view used to shape the model. Distances are native pixels between
outlines in both directions.

| Quantity                                              |     Narrow | First wider rocker |    Revised |
| ----------------------------------------------------- | ---------: | -----------------: | ---------: |
| Median intersection over union                        |      37.1% |              76.2% |      86.5% |
| Range across 16 fits                                  | 36.5–42.5% |         53.4–77.7% | 61.2–89.0% |
| Median outline error, px                              |       5.66 |               2.12 |       1.00 |
| Median 90th percentile error, px                      |      26.93 |               9.09 |       4.18 |
| Input tip error, installed at 0.90 vertical scale, px |       49.2 |              44.96 |       7.45 |
| Input tip error, loose at 0.85 vertical scale, px     |       58.2 |              53.50 |       0.59 |
| Pin diameter / eye-to-pin spacing                     |      0.041 |              0.123 |      0.123 |

For the last row, 15 transverse samples across the oblique shaft in
DTK 8 give median ratios of 0.123–0.133 at four edge thresholds.
Foreshortening affects this ratio. The wider rocker retained the
inferred pin after increasing its diameter from 0.276 to 0.836 mm
and moving it about 0.085 mm in the yoke. A single larger passage
through 001 and 007 replaced the narrow hole and raised rims.

## Mechanical checks

Run these offline from the repository root. The fit script uses the
800 px embedded JPEGs from the PDF print, named img-014.jpg and
img-022.jpg. Its optional second argument is an earlier GLB for comparison.

```sh
python scripts/moonwatch/evidence/hour_switch.py
python scripts/moonwatch/evidence/hour_switch_fit.py /path/to/dtk
python scripts/moonwatch/evidence/lock_return.py
```

The first check samples eight blade sections, both tip projections,
shaft width at four heights, four port sections and 33 distinct
pin/rocker angle pairs on the exported solids. The first wider
rocker fails at the section 0.80 spans from the pivot. In the new
model the pin to flat gap is 0.005000–0.005127 model mm and the
screw to lock gap is 0.005001–0.005398. A 32-sided trial head gave
a peak gap of 0.00742. Using 96 sides limits chord loss to 0.00041.

For each contact, freeze the follower and rotate the driver by
+0.006 radians to force interference and −0.006 to release it.
A translation of about 0.012 toward either working face also
interferes. Minimum pin clearance is 0.11054 to both plates, 0.01581
to the rear bridge and 0.02781 to the center bridge. In 12 reset
poses the screw separates by 0.02525–0.12641.

In 3,055 samples the yoke travel and engaged states stay unchanged.
Peak rocker travel increases from 0.06533 to 0.07922 radians.
The revised lock face keeps peak switching lift at 0.04730 radians.
Intermediate lock angles change by up to 0.00132 radians and spring
angles by up to 0.00042. The sample results establish no contact
forces, factory dimensions or real timing.

## Revised spring fixing and available brake travel

The rocker revision above left a **14.07 px** error at the spring
fixing. For 065, estimate orientation and scale from the seven bearings
in each plate view, then map the **difference** between adjacent bore
centers back into model space. This reduces the effect of extrapolating
translation to the rim. With the rocker held at (10.18, −2.535), the
two estimates of the spring axis are (12.500, −2.075) in DTK 37 and
(12.455, −2.032) in DTK 45. Their midpoint rounded to 0.01 model mm
gives **(12.48, −2.05)**. The shaft, boss, drilled seat, heel, flexible
span and return angle share this datum. The lock pivot and pin stay put.

The first two lines below score the absolute spring position in the
seven-bearing cameras, without a local translation. Both views informed
the correction. The installed marks in [DTK 2](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/e3/6c/j/o1080086415760513225.jpg)
were withheld. Use the two rocker screws as the installed camera anchors.

| Residual in image pixels             | 13e827f | Revised |
| ------------------------------------ | ------: | ------: |
| DTK 37 fixing, width 800             |   14.07 |    3.30 |
| DTK 45 fixing, width 800             |    8.19 |    4.38 |
| DTK 2 fixing, width 1080, scale 0.90 |   21.62 |    6.25 |
| DTK 2 upper mark, same projection    |   26.85 |   10.57 |
| DTK 2 lower mark, same projection    |   12.83 |   18.01 |

Omitting one bearing at a time gives worst errors of 6.59 and 7.43 px
on the revised plate fits. At four vertical scales from 0.85 to 1 the
installed screw error falls from 19.20–25.74 to 3.89–11.52 px. The
lower mark fits worse at 0.90. The two-screw projection inherits any
error in rocker angle and cannot recover perspective, lens distortion
or relative heights. Fitting an affine camera to eight other axes in
DTK 2 and withholding both rocker screws reduces the gain. The fixing
error then falls from 27.61 to 21.50 px and the adjacent rocker pivot
itself misses by 15.28 px. This test mixes bearings at different depths
with the apparent center of the hour wheel. A face-on shot with the stud
holes exposed would help distinguish heel orientation from projection error.

Run from the repository root in the assembly audit environment.

```sh
python scripts/moonwatch/evidence/hour_spring.py
python scripts/moonwatch/evidence/dial_journals.py
python scripts/moonwatch/evidence/lock_return.py
python scripts/moonwatch/evidence/hour_switch.py
```

Pass an earlier GLB as the optional argument to `hour_spring.py` to
repeat the photographic regression. The 13e827f build fails the
installed screw check. The new pilot has 0.803 model mm overlap and
0.01698 radial clearance. Across 1,304 simulated samples the heel
stays joined and the hook runs 0.005000–0.005207 from the lock pin.

**Can a loaded hook seat the shoe?** At each of 202 distinct pairs of
lock and spring angles, freeze the lock and advance only the free span
to within 0.00001 model mm of the pin. Additional travel ranges from
0.000435 to 0.000517 radians. Differentiate the triangle gap with
respect to lock angle at two step sizes. The resulting positive arm
of 2.849–2.896 model mm per unit normal load favors closing the brake.

At Stop the frozen rocker blocks the lock at +0.002012 radians,
leaving the shoe 0.001468–0.001485 model mm short in 72 trials with
staggered recorder phases. Turning the rocker −0.001211 radians
within the available gap to the yoke pin permits shoe seating at
+0.002291 to +0.002295 radians. The rocker then clears the lock by
at least 0.00163. The shoe reaction opposes lock travel with an arm
of −5.233 to −5.217 model mm. On the wheel the normal arm is tiny
and changes sign (−0.0074 to +0.0079), consistent with a faceted
circular track. It cannot establish braking torque over the cycle.

This is a clearance experiment. The
animation still prescribes the lock and spring angles. The preload,
friction available to hold the recorder and driver of the last 0.09
radians of hammer return need loaded release footage or force data.

## Clamp the spring during both lifts

The attached heel of 065 carries a screw and two locating studs. The
earlier viewer turned the whole remaining strip about this screw.
Although the strip overlapped the fixed heel by 0.14 model mm, its
vertices moved through that shared material. The old intersection test
passed even when the first complete section beyond the joint moved by
0.04584 model mm.

Keep the overlap and that first section fixed. Pair the two curved
edges at the same Bézier samples as the exported blade. Use the
centreline distance along the six remaining chords to interpolate a
cubic share of the hook angle. Its two endpoint values hold the clamp
and the hook orientation. Integrating the share across each chord gives
two more constraints from the hook's X and Y travel. Each cross section
then turns as one piece. The viewer, dial-side diagram and assembly
checks apply this bend to the same stations. The formed hook keeps its
original path on the pin.

Across the 1,304 poses for Start, Stop, restart and reset, maximum
motion through the first section falls below 0.00000013 model mm.
Maximum centreline chord strain is 0.0436% and section width changes by
less than 0.0000007 model mm. This is a kinematic interpolation. It
cannot predict the stress, the unloaded shape or how much torque
reaches the shoe. Measuring those would require unloaded and loaded
views of the span, thickness and material data.

From the repository root, rerun the moving mesh check and its
rigid control. The latter reproduces the previous clamp drift and
fails the new stationary-root assertion.

```sh
python scripts/moonwatch/evidence/lock_return.py > /tmp/hour-return.csv
python scripts/moonwatch/evidence/lock_return.py --rigid
yarn jest --runInBand --watchman=false src/features/moonwatch/__tests__/lock-spring.test.ts
```

## Can the lock finish opening the hammer?

The lock can push the pin in the opening direction. Its available
travel ends before the hammer reaches its 0.33 rad rest position.
[hour_spring.py](evidence/hour_spring.py) holds the recorder at zero
and approaches the pin from the separated side. With the exported
axes fixed, the last opening within 0.00001 model mm of contact is
0.23698 rad at the assigned stop, 0.24497 rad with the rocker frozen
at home and 0.24608 rad if the lock can travel all the way to the rim.

The test also covers the full rectangle of hammer angles from 0.2465
to 0.33 rad and lock angles from −0.05 to +0.0023 rad. The positive
limit already intersects the recorder. From each midpoint gap subtract
the two parts' maximum travel, bounded by their radii times the angular
half-spans. Bisect any rectangle without a positive lower bound. All
529 resulting rectangles separate. Changing the order or timing of
release within those angles cannot keep the pin engaged.

During this final 0.0835 rad the heel still moves the slide outward by
0.1611 model mm in the assigned motion. The slide's normal reaction
opposes opening. The bound concerns rigid parts on fixed axes. It
leaves bearing play, elastic deformation, inertia and any concealed
return unresolved. A synchronized view of the lock, hammer pin and
heel during release under the removed cover could distinguish them.
