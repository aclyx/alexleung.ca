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
