# Fourth, intermediate and escape bearings

The [dtK service](https://ameblo.jp/t-watch-blog/entry-12959707282.html) shows the bearings without wheels in 34, 36 and 46 and from the dial side in 45. These four views show one movement. All measured pixel errors below refer to the original 800 px JPEGs. All millimeters describe the exported model. The images lack a calibrated camera and a factory scale.

## What the bare plate constrains

Connect the fourth and escape bearing centers. Express the intermediate bearing position as fractions of that span, along and perpendicular to the line. A uniform zoom or a translation cannot change those fractions. The previous GLB placed it halfway along and **15.62%** off the line. The photos give **19.36–20.75%** perpendicular offset and a turn of **42.33–45.08°**. The new GLB has a **19.96%** offset and turns **43.52°**, up from **34.71°**.

[The offline check](evidence/train_bearings.py) resolves the bearing solids in both plate faces. For each image, fit an ellipse to the outer perimeter, then undo the foreshortening. Try both the ellipse center and a correction placing the empty central seat at the physical center of the perimeter. Use the fourth and escape bearings alone to set position, roll and local scale. Reverse the handedness for 45. Project the model's intermediate bearing into the original image and measure the miss. The intermediate point never sets the camera.

DTK 34 at jewel edge gray 140, perimeter gray 205 and the central seat sets the target turn. Keep the other frames out of this fit. Repeat with the archived [plate picks](evidence/support_service.py) and three radial fits to the outer jewel edges (gray 120, 140 and 160), three perimeter thresholds (175, 205 and 225) and both center assumptions. The 24 variants per frame give sensitivity to the method. A subpixel residual does not establish subpixel accuracy.

| Frame             | Previous miss, px | Revised miss, px |
| ----------------- | ----------------: | ---------------: |
| 34, fit           |         6.07–7.41 |        0.23–1.05 |
| 36, holdout       |         6.32–7.41 |        0.13–1.09 |
| 45, opposite face |         5.25–6.08 |        0.56–1.14 |
| 46, holdout       |         6.75–7.55 |        0.23–1.17 |

## Fitting the two driving pairs

Moving just the intermediate wheel to the measured DTK 34 fractions would lengthen the two spans from 3.611 and 3.611 to about 3.723 and 3.699. Instead keep the fourth and balance axes, both gear ratios and the three internal distances between balance, fork and escape. Preserve the nearly equal spans and take their common target from the escape pinion and long tip on the same arbor in DTK 27. For the retained tooth form the pinion radius scales with mesh span. The previous span times the ratio correction gives 3.61056 × 0.30164 / 0.30187 ≈ 3.608. The distance from fourth to escape is then twice this target times the cosine of half the measured turn.

Intersect that distance from fourth with the existing escape orbit about the balance. Choose the solution near the old position, about −4.92°, rounded to −5°. Place the intermediate half way along the resulting line and offset by 19.956% toward the observed side. Carry the pallet bridge, both screws and receivers, bearings, banking posts, plate windows and working faces through the same rotation. The intermediate bridge stays on its fixing. Its bored seat and jewel follow the relocated staff. Both driven pinions, both wheels and the tooth phases use the new lines of centers. No rates, tooth counts, operating states or layers changed.

| Model group      | Previous XY  | Revised XY   |
| ---------------- | ------------ | ------------ |
| 016 intermediate | 6.866, 3.610 | 7.063, 3.595 |
| 017 escape       | 4.884, 6.628 | 4.795, 6.399 |
| 018 fork         | 4.782, 8.751 | 4.878, 8.523 |

| Pair                        | Mesh span |         Tip radii | Axial overlap | Gap across 481 phases |
| --------------------------- | --------: | ----------------: | ------------: | --------------------: |
| Fourth 60 / intermediate 16 |   3.60636 | 2.89220 / 0.81523 |         0.150 |     0.002211–0.002368 |
| Intermediate 78 / escape 13 |   3.60619 | 3.13858 / 0.55995 |         0.097 |     0.001660–0.001881 |

The resulting pinion ratios on intermediate and escape are 0.25974 and 0.30150. The earlier [same-arbor estimates](TRAIN-SECTIONS.md) were 0.2581–0.2612 and 0.30164. Fourth and intermediate tip radii divided by their local mesh spans remain 0.802 and 0.870. Conditional registrations of the installed wheels in 31 and 25 give approximately 0.800–0.832 and 0.855–0.934. **Absolute wheel size remains unresolved.** Both wheels still exceed the historical absolute-radius estimates. Fixing the small-seconds and balance positions limits how much the entire train can shrink. The conditional choice of a common span and a rigid rotation does not determine factory placement.

## Support and competing evidence

- The lower plate and reverse settings agree at each new axis. The upper decks support complete bands at radii 0.74–0.80 around the intermediate axis and 0.37–0.40 around both pallet bridge jewels. As counterexamples, reflect the triangle across the endpoint line to keep both spans unchanged, or fit the old teeth at the new centers. The former fails the signed test. The latter interferes at both pairs. Retaining any of the six old bearing positions also causes contact with the relocated assembly.
- The local [pallet fit](evidence/pallet_study.py) retains the earlier 1.49–2.63 px jewel misses on frames 350, 352 and 354 of another service. It removes the common mount rotation before comparing with the historical controls. **Two screw estimates worsen** under the broader six-axis [plate registration](evidence/well_registration.py). In DTK 31 the inner and outer errors change from 2.39 / 3.72 to 8.79 / 9.99 px. In 46 they change from 8.90 / 11.29 to 10.71 / 9.93 px. This is a tradeoff for retaining the loose bridge shape and local jewel relationships.
- The first spacer pilot intersected the long opening beside the fork. The old export lacked 52.78% of the tested 0.42–0.49 annulus at each of three plate faces. Move this fixing from (5.79, 7.72) to (6.91, 7.88) and reshape the nearby access opening. The full annulus now remains at all three depths. The other two screws stay put. This constrained placement leaves the setting visible and a complete pilot wall. Identifying a particular bare hole in DTK 45 with this screw remains uncertain.
- In the [spacer test](evidence/dial_blade.py), the DTK 0 / 1 window overlaps rise from 0.711 / 0.712 to 0.755 / 0.740. The area ratios fall from 1.223 / 1.376 to 1.156 / 1.299. Intermediate port errors fall from 24.17 / 17.45 to 14.38 / 6.92 px. One camera control moved with the fixing, and the adjacent large screw error increases from 3.38 to 5.94 px. The model still needs larger lobes than the observed edge to keep its fork and balance clear.

## Reproduce

Use the assembly evidence environment with Pillow, SciPy and Shapely. Run from the repository root. The first command uses archived measurements and the current GLB. The optional second pass also needs the GLB before this fit and the JPEGs from `pdfimages -j PRINT.pdf DIR/img`. It checks the bytes of objects 051, 053, 062 and 063. No CI step was added.

```sh
python scripts/moonwatch/evidence/train_bearings.py
python scripts/moonwatch/evidence/train_bearings.py --photos DIR --before BEFORE.glb
python scripts/moonwatch/evidence/train_profiles.py
python scripts/moonwatch/evidence/train_clearance.py
python scripts/moonwatch/evidence/power_path.py
python scripts/moonwatch/evidence/train_sections.py
python scripts/moonwatch/evidence/gears.py
python scripts/moonwatch/evidence/banking.py
python scripts/moonwatch/evidence/dial_blade.py
python scripts/moonwatch/evidence/well_registration.py
```
