# Cannon and sliding pinion profiles

The [centre-stack follow-up](CENTER-REVIEW.md) supersedes the two external band dimensions, waist and hour clearances below. It preserves the lip, opening, tooth engagement, grip length and hand levels.

The [DTK 3861 teardown](https://ameblo.jp/t-watch-blog/entry-12959707282.html)
shows a loose stepped pinion beside the hour wheel in DTK 5 and a
two-ended pinion with a narrow groove beside the stem in DTK 44. Their
placement and outlines support the assignments to 058 and 073. The
photos do not establish their hidden sections or camera tilt. Both
model bodies still look short.

| Loose outline | Photo span / width | Side view before → after | Upper bound before → after |
| ------------- | -----------------: | -----------------------: | -------------------------: |
| DTK 5 · 058   |        1.841–1.850 |            0.918 → 1.082 |              1.204 → 1.342 |
| DTK 44 · 073  |        1.539–1.666 |            1.054 → 1.206 |              1.444 → 1.558 |

The photo ranges use native JPEGs from the service print. Measure the
connected dark region at cutoffs 154, 184 and 210 from (125,299) or
(367,356). Rotate each line ±4° in 0.25° steps about the direction from
(62,298) to (301,310) or (418,282) to (361,407) respectively. These
ranges measure sensitivity to edge and line selection. The model side
view divides axial span by maximum transverse diameter. For any
orthographic tilt the longest 3D chord divided by the smallest transverse
caliper width bounds the projected ratio from above. The cannon still
fails that test by a wide margin. The sliding pinion now overlaps the
low end of the photo range only under this generous bound. Neither
result proves a match.

## What limits the fit

**058.** DTK 5 shows two raised bands, a neck and a broad toothed end
with visible axial walls. Enlarging those bands and extending both ends
in the model requires room in two separate neighbours. The 12 teeth
retain their working face at Z −2.290 and now extend to −1.884. A blind
recess in 007 and the lower skin of 001 stops at the next deck. The
opposite lip reaches −4.280 inside the deeper socket of the minute hand.
The cap face, hand levels, shaft, pitch and friction land stay in place.
The resulting axial span is 2.396 model mm. Shortening the diameter
alone to force a match would lose the minute wheel mesh. The plate
recess and hand socket are engineering fits. Their depths and the two
band diameters are estimates.

In the assembled GLB, the 058 teeth clear each receiving skin by
0.01491. The complete cannon clears 060 by 0.00864 and the minute
hand by 0.00050. Forcing the teeth 0.025 further into the plate or
the lip 0.012 further into the hand hits the respective end stop.
These are model clearances, with no allowance for manufacturing
variation.

The narrower sweep tip clears the minute eye by about 0.030. The
next shoulder ends at −4.104 and the inner roof of the minute hub
now lies at −4.287. A forced 0.140 displacement leaves 0.043 of
clearance. The section check brackets the 0.183 stop at 0.182 and
0.184. Only the latter strikes the roof. These are isolated test
displacements, well outside operating travel.

**073.** DTK 44 shows nearly equal end widths. Extend the dog end
0.150 toward the crown together with the 072 mating dogs, reduce both
outside widths and shorten only the radial reach of the setting teeth.
The groove planes remain at −0.929 and −0.565 relative to the sliding
pinion centre. The 0.364 opening lies at 44.4% of the longer body, closer
to the narrowest silhouette (45.5–46.5%) and farther from the bright neck
(39.6–40.8%). The upper end in the photo is provisionally the dog end.
In the [installed DTK 42 fit](KEYLESS-AUDIT.md#winding-end-and-groove)
the seam shifts another 3.5 px towards 072, well inside the 10.95 px
registration RMS. Its exact position is unresolved. The 360 selector
poses give stop-to-shoulder gaps of 0.00739–0.01049 and 0.00724–0.00963.
All ten forced thrusts still reach their intended faces and positions
9–22 remain neutral in both directions.

## Reproduce offline

Use the environment for `assembly.py` with SciPy. The optional photo
arguments require Pillow and the original extracted JPEGs. Existing
gears, selector and hand checks cover the working contacts separately.

```sh
python scripts/moonwatch/evidence/pinion_stack.py --photos /path/to/dtk
python scripts/moonwatch/evidence/clutch_profile.py --photo /path/to/dtk/img-061.jpg
python scripts/moonwatch/evidence/keyless_contact.py
python scripts/moonwatch/evidence/selector.py
python scripts/moonwatch/evidence/hands.py
python scripts/moonwatch/evidence/train_sections.py
python scripts/moonwatch/evidence/gears.py
```

## Hour wheel face (060)

In the [DTK 3861 service](https://ameblo.jp/t-watch-blog/entry-12959707282.html),
compare the mounted wheel in DTK 2 (print image 013) with the loose one
in DTK 5 (019). Both show a broad reflective face and a narrow step
inside the teeth. There is no clear counterpart for the model's deep
channel between radii 1.57 and 1.91.

Measure the step horizontally on either side of the pipe. The
[evidence script](evidence/hour_face.py) takes the strongest edge in
the inner half to 71% of the tip radius on each side. It varies the
scan line by ±6 px and the averaging window from one to five rows.
At native resolution the 39 readings per view give these spans.

| View  | Face, px | Tooth span, px | Face / tips |
| ----- | -------: | -------------: | ----------: |
| DTK 2 |    85–91 |            132 | 0.644–0.689 |
| DTK 5 |  235–239 |            370 | 0.635–0.646 |

The two views belong to one service. Glare can move the picked edge
between the bevel and its sidewall. The ratio in the GLB rises from
0.489 to 0.664. The narrow ledge ends at 0.723. Its height and that of
the step at the base of the pipe are estimates. The 48 teeth, arbor,
tube and hand seating surfaces retain their positions.

The offline check samples 2,496 dial-side rays across the four levels.
A larger annulus enclosing the revised material leaves at least 0.01599
model mm to the cannon and 0.206 to the dial blade in the installed pose.
Those numbers apply to the shoulder alone. Other surfaces on the complete
wheel come closer. Run from the repository root with trimesh, rtree,
python-fcl, NumPy and SciPy. The optional photo check requires Pillow.

```sh
python scripts/moonwatch/evidence/hour_face.py --photos /path/to/dtk
```

## Toothed opening of the cannon (058)

Use the left part in DTK 5 alone. At native resolution the near edge of
the opening is dark against the tooth ends. Sample across it through
(293, 313), perpendicular to the apparent shaft. The
[profile check](evidence/pinion_stack.py) varies the direction by ±2°
around 3° from positive image X, the seed by ±1 px in X, and the gray
cutoff between 30, 40 and 50. The 27 first crossings give an apparent
opening of 0.385–0.442 of the full transverse tooth span. The central
line alone gives about 0.43. Edge choices and the wall behind the lip
matter in this oblique view. Both the old and new ratios fall inside
the full sensitivity range.

The opening grows from 0.389 to 0.430 of the tips and now has 72 facets.
A 0.476 model mm entrance radius leaves 0.019 of radial overlap with
the tube. The recessed sleeve still ends at −2.140. The test checks the
narrowest chords, the joint between the two solids and the unchanged
0.384 running bore. The photo does not establish the hidden depth.
This adjustment leaves the length discrepancy above unresolved.
