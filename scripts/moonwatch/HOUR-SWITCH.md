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

## Fit to exported geometry

Use the pivot and small screw as anchors. Preserve the viewing side in
DTK 2 using the triangle of the rocker, lock and recorder axes. Measure
the union of the moving triangles, including the captive screw and the
pierced eye, against the loose silhouette in DTK 3. The previous model
had a slender limb curving away from the observed outside flank. Both
limbs and the web around the existing journal now follow that flank.
The 16 fits use vertical scales from 0.80 to 0.95 in steps of 0.05 and
grayscale thresholds of 160, 185, 206 and 220. These are sensitivity
checks on a view used to shape the model. Distances are native pixels
between outlines in both directions.

| Quantity                                              |   Previous |    Revised |
| ----------------------------------------------------- | ---------: | ---------: |
| Median intersection over union                        |      37.1% |      76.2% |
| Range across 16 fits                                  | 36.5–42.5% | 53.4–77.7% |
| Median outline error, px                              |       5.66 |       2.12 |
| Median 90th percentile error, px                      |      26.93 |       9.09 |
| Input tip error, installed at 0.90 vertical scale, px |       49.2 |       45.0 |
| Input tip error, loose at 0.85 vertical scale, px     |       58.2 |       53.5 |
| Pin diameter / eye-to-pin spacing                     |      0.041 |      0.123 |

For the last row, 15 transverse samples across the oblique shaft in
DTK 8 give median ratios of 0.123–0.133 at four edge thresholds.
Foreshortening affects this ratio. The modeled diameter increases from
0.276 to 0.836 mm. The center moves about 0.085 mm in the yoke, keeping
the rear opening and all pivots. A single larger passage through 001
and 007 replaces the narrow hole and raised rims.

**The input end still projects too far and to the wrong side.** Its
reach from the pivot divided by the screw span falls from 1.091 to
1.072. DTK 2 and 3 suggest 0.80–0.87 even varying the foreshortening
axis by ±20°. With the modeled pivots, even the nearest edge of the pin
requires at least 0.95. Moving the output screw to improve this ratio
worsened its agreement with installed landmarks. Retain the screw,
taper the working end into a short flat, and leave the end shape open
pending another view of the installed linkage.

## Mechanical checks

Run these offline from the repository root. The fit script uses the
800 px embedded JPEGs from the PDF print, named img-014.jpg and
img-022.jpg. Its optional second argument is an earlier GLB for comparison.

```sh
python scripts/moonwatch/evidence/hour_switch.py
python scripts/moonwatch/evidence/hour_switch_fit.py /path/to/dtk
python scripts/moonwatch/evidence/lock_return.py
```

The first check samples seven blade sections, shaft width at four
heights, four port sections and 33 distinct pin/rocker angle pairs on
the exported solids. Pin to flat measures 0.005024–0.005141 model mm
and screw to lock 0.005004–0.006871. Forced overtravel of about 0.012
at either interface interferes. Minimum pin clearance is 0.11054 to
both plates, 0.01581 to the rear bridge and 0.02781 to the center
bridge. In 12 reset poses the screw separates by 0.02781–0.13549.
Passing the previous GLB to the first check fails on shaft width.

The new flat compensates for the larger pin. In 3,055 motion samples
the rocker and lock differ by less than 0.000005 radians from the
previous model. These sampled clearances and angles do not establish
contact forces, exact factory dimensions or real motion.
