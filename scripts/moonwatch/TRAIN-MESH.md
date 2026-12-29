# Two coupled train meshes

This records the earlier fit. [Train sections](TRAIN-SECTIONS.md) gives the later paired profiles and the measured axial stack.

## Evidence and fit

[DTK 27](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/80/56/j/o1080074715760513427.jpg) shows a steel pinion above a five-window wheel and another above two stars. Compare **major radii on the same staff**. The loose assemblies have no common absolute scale.

| Pinion / wheel           |        DTK 27 | Previous GLB | Revised GLB |
| ------------------------ | ------------: | -----------: | ----------: |
| Intermediate / brass rim | 0.2581–0.2612 |      0.26619 |     0.26093 |
| Escape / long star       |       0.30164 |      0.31447 |     0.30230 |

For the intermediate, [train_fit.py](evidence/train_fit.py) samples the 800 × 553 JPEG embedded in the print (044). Ten colour peaks and four manual marks from [revision 54](REVISION-54.md) fit a 16-position ellipse. Contrast settings 1–5 give major radii of 43.22–43.74 px against a 167.46 px rim and leave-one-out errors of 2.02–2.22 px RMS. At setting 0 the print merges two peaks. The 1080-wide photo gave 0.259–0.263 and a short mounted arc in DTK 25 gave 0.253. For the escape, [archived marks](evidence/pinion_profile.py) give major radii of 42.91 and 142.27 px on the 1080-wide image. The print and source show the same service. Different heights, obliquity and tip rounding can shift either ratio. These are fitting targets, with no independent confirmation of the count or tooth form.

## Mechanical constraints

| Driver / follower           | Previous tip radii, mm | Revised tip radii, mm | Shared Z, mm | Ideal path / base pitch |
| --------------------------- | ---------------------: | --------------------: | -----------: | ----------------------: |
| Fourth 60 / intermediate 16 |      2.93259 / 0.84196 |     2.91739 / 0.82200 |        0.150 |                   1.111 |
| Intermediate 78 / escape 13 |      3.16301 / 0.58404 |     3.15031 / 0.56142 |        0.089 |                   1.054 |

At the fixed centers and speeds, the pitch radii are already determined. Both meshes use the same 20° illustrative involute in place of 27°. The shallower angle extends contact along the working flanks while allowing shorter teeth. In units of pitch radius divided by count, the wheel heights are 1.40 and the pinion heights are 1.30 and 1.15, previously 1.72 throughout. The last 0.07 tapers to the previous angular top land. Roots, shaft locations, axial stack, web proportions and star geometry stay fixed. No physical part was added.

[train_profiles.py](evidence/train_profiles.py) reads the four toothed solids and long star, recovers phase from paired tips and checks the involute vertices. On the common tangent, add the distances from each base tangency to the corresponding shoulder circle and subtract the distance between tangencies. Dividing by base pitch estimates how many tooth pairs share the ideal path, excluding the relieved tips. This continuous construction complements the actual tessellated mesh checks. Real tooth action under load remains unknown.

[Whole groups](evidence/gears.py) pass 3,840 and 1,248 recurrence samples with no intersections or missed flank probes on either side. [Finer checks](evidence/train_clearance.py) give 0.002149–0.002376 and 0.001633–0.001881 mm over 481 samples each. The [power path](evidence/power_path.py) rejects a rim-only shrink, lost axial overlap and a phase slip on both pairs. The earlier GLB fails the two pinion ratios.

Both wheels still exceed [the mounted estimates](MECHANICAL-AUDIT.md#relative-scale-of-the-hidden-train). Scaling only their rims to the earlier optical upper bounds would leave gaps even between their outer envelopes. None of the 88 plate fits supports scaling both matched pairs into those bands. The small reduction here follows the loose pinion constraints and keeps more than one base pitch of working path. It does not resolve absolute wheel size.

## Replay

From the repository root, use the assembly evidence environment with Pillow and SciPy. The optional directory contains the JPEGs extracted with `pdfimages -j PRINT.pdf DIR/img`. Without that argument the photo resampling is skipped.

```sh
python scripts/moonwatch/evidence/train_fit.py DIR
python scripts/moonwatch/evidence/train_profiles.py
python scripts/moonwatch/evidence/power_path.py
python scripts/moonwatch/evidence/train_clearance.py
python scripts/moonwatch/evidence/gears.py
```
