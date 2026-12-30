# Centre wheel, cannon and hand seats

The two raised bands of 058 now fit inside a larger bore in 060. The band nearest the minute hand extends into the pierced hub of the hour hand (090). At the old dimensions **both receivers intersect the revised cannon**. The overall length of 058 remains unresolved. The minute socket (091), 013 shaft, 059 gear centres, hand levels and timing are unchanged.

## What the service views establish

I used the 1080-pixel copies of [DTK 5](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/f3/ad/j/o1080060715760513231.jpg) and [DTK 33](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/db/d3/j/o1080060715760513632.jpg) on pages 7 and 9 of the geometry audit. The audit JPEGs have different bytes from both the archived originals and the earlier 800-pixel service print. The results below refer to the audit copies. They are remeasurements of the same service. The [03:04 frame](https://www.bilibili.com/video/BV1dUZ4B2EYr/?t=184) shows an independent service with the hour wheel installed. It hides the cannon bands.

**Loose 058.** Fit the axis to midpoints of the silhouette between image columns 101 and 339. Across gray cutoffs 154, 184 and 210 the axis slopes 4.21–4.23° and the transverse tooth span is 183–185 px. Use perpendicular chords away from the shoulders. Divide each by the local tooth diameter. Avoid a shared scale with the adjacent loose wheel. The opening and lip are held out of the band adjustment.

| Observable                                |        DTK 5 median |             74bd398 |             Revised |
| ----------------------------------------- | ------------------: | ------------------: | ------------------: |
| Minute lip / tips                         |               0.493 |               0.483 |               0.483 |
| Forward band / tips                       |               0.593 |               0.558 |               0.587 |
| Waist / tips                              |               0.524 |               0.447 |               0.522 |
| Rear band / tips                          |               0.600 |               0.562 |               0.595 |
| Toothed opening / tips                    |               0.429 |               0.430 |               0.430 |
| Shoulder fractions from lip to tooth base | 0.118, 0.506, 0.765 | 0.172, 0.482, 0.731 | 0.116, 0.513, 0.764 |

Use half-height crossings at each shoulder. Estimate the projected lip plane from its radius and the tilt of the eye. Estimate the other end from the midpoint of the two outer tooth walls and the centre of the eye. Fit these fractions **within the available axial span**. The three diameter ratios improve from 0.05313 to 0.00449 RMS error. The three shoulder fractions improve from 0.03919 to 0.00425 RMS. Both are fit residuals.

For a second check project the actual triangles with the opening fixed and scale from the tips alone. The dark opening suggests 11.55° from a side view if circular. The two walls can obscure different parts of the ellipse. Compare 12 rolls across one 30° pitch at each of three tilts. Mean silhouette intersection over union at 8°, 11.55° and 16° changes from 0.620, 0.639 and 0.647 to 0.636, 0.652 and 0.657. All 36 matched projections improve. This comparison uses the same image and no axial stretch. The camera remains an orthographic estimate. Perspective, uncalibrated lens distortion, glare and occlusion limit the precision. The photo supports a stepped tube, but leaves its internal surfaces and even the 12-leaf count uncertain.

**Loose 013.** Calibrate on the 80-tooth rim alone with the [earlier rim method](TRAIN-SECTIONS.md). Hold out the shaft. At gray 185 the tip reaches 236.40 px from the rim centre in the photograph and 237.17 in the GLB. In the lanes 26–34 px either side of the axis, the broad pinion reaches 62.29 versus 97.24 px. The excess stays between 34.78 and 35.48 px across the three cutoffs. Keep the lower reach, 0.600 friction land and runner path. Lifting the toothed end to Z +0.850 loses the 0.210 barrel engagement. Dropping the web 0.866 instead hits bridge 004. The existing section checks replay both failures.

**Installed 059.** Around (283, 286) in the 891 × 501 frame, vary both coordinates by ±1 px, the foreshortening factor from 0.90 to 0.98, and the inner radius from 18 to 22 px at an outer radius of 31 px. The dominant intensity period from 6 to 24 is twelve in 72 trials and eleven in nine. This supports the separate [pinion study](EXTERIOR-AUDIT.md). It cannot count the hidden 058 leaves.

## Axial section and load path

Dimensions below are model millimetres. Positive Z points toward the caseback. The working gaps allow independent surfaces to move in the export. They are not measured watch tolerances.

| Interface                    | Z or span                   | Radial or axial result                                                                                                |
| ---------------------------- | --------------------------- | --------------------------------------------------------------------------------------------------------------------- |
| 013 in 058                   | −3.230 to −2.630            | Radius 0.3836 inside 0.384. Minimum chord allowance 0.000194.                                                         |
| 058 lip and 091              | −4.280 to −4.129 overlap    | Lip radius 0.535. Closest surface 0.00050 at rest. Axial clearance to the roof at −4.287 is **0.00700**.              |
| 058 front band               | −4.050 to −3.260            | Radius 0.650. The enlarged complete 090 opening clears it by at least 0.01964 through a full turn.                    |
| 058 waist                    | −3.260 to −2.760            | Radius 0.578. The inner running bore remains 0.384.                                                                   |
| 058 rear band                | −2.760 to tooth base −2.290 | Radius 0.658. The 0.680 passage through 060 clears it by at least 0.00893 including the tooth blank's polygonal bore. |
| 058 teeth and 001/007 pocket | −2.290 to −1.884            | The 0.476 mouth and recessed sleeve remain. Nearest skin gap 0.01491. Pocket floor at −1.866.                         |
| 059 on the post of 007       | −2.510 to −2.140            | 0.370 overlap and at least 0.01166 radial allowance. Moving the post 0.020 sideways hits the wheel.                   |
| 058 to 059                   | −2.290 to −2.183            | 12 to 36, flank gap 0.003490–0.004147.                                                                                |
| 059 to 060                   | −2.510 to −2.350            | 12 to 48, flank gap 0.002777–0.003238. Broad hour face remains 0.664 of the tip span.                                 |
| 060 and 090                  | −3.938 to −3.860 overlap    | Outer seat radius 1.097. Minimum at rest 0.00050.                                                                     |
| 026 in 013 and 091           | −4.104 shoulder, −4.437 tip | Shoulder clears minute roof axially by 0.183. Only the 0.097 tip passes through the 0.127 eye.                        |

The 4,351 poses per mesh cover 12 hours of ordinary running, 12 hours of setting in each direction, shorter corrections, a turn interrupted by a selector reversal, release and two chronograph resets on opposite sides of half a revolution. The actual teeth stay clear and forced rotation of the mate by ±6% of a pitch reaches a flank every 16th sample. Both gear pairs can transmit motion geometrically. During ordinary running the centre and cannon turn together. During setting 059 back-drives 058 while the centre stays still. Friction, slipping, hand retention and the exact hand phases are prescribed. The model does not solve preload or torque.

At 16 tooth phases, forcing 059 toward the plate by 0.049 clears 007 and 0.051 strikes it. Toward the dial, 0.059 clears and 0.061 makes the large wheel strike 060. The moving gear face is a collision limit. It would be unsafe to assume that the watch relies on tooth faces as a thrust bearing. A view across the exposed post with 059 seated, then with the dial support in place, is needed to identify the real axial restraint.

## Why length remains open

The 0.00050 reported on page 7 is a radial fit. The available axial space between pocket floor and minute roof is 2.421 even at zero end clearance. A 2.396 × 2.2135 pinion gives a side aspect of 1.082 and an upper bound of 1.342. Re-reading the axis gives 1.847–1.856. A simple side-view fit at unchanged diameter would require over 4.08. At unchanged length it would require a radius of about 0.65, leaving at least 0.17 between the two outside circles at the 3.872 centre distance. Even the generous orthographic bound would need about 38% more relative magnification to explain the photo. Ordinary tilt alone cannot settle this. A change to the clock offset or the hand animation cannot fix it.

Obtain a second loose view with the two end faces, a scale and a visible tooth count, plus an installed section from the plate floor to the dial and both hand sockets. Include 013 against the barrel and web and the reverse of 060. The missing dimensions are the grip and taper on 013, 058 wall thickness, axial restraint of 059, any washer on 060 and the actual hand press depths. The [earlier fits](PINION-STACK.md) remain useful for the plate and hand stops.

## Reproduce

Use the repository Node version and the Python environment for the assembly checks with SciPy, Shapely, Pillow and rtree. The first two checks run offline with archived ratios. The optional comparison uses a local copy of the audit and tests each old receiver against the new cannon.

```sh
python scripts/moonwatch/evidence/center_profile.py
python scripts/moonwatch/evidence/center_stack.py
for check in pinion_stack train_sections minute_leaves hour_face hands; do
  python scripts/moonwatch/evidence/"$check".py || exit 1
done
yarn moonwatch:pack
yarn moonwatch:verify

work=$(mktemp -d)
git show 74bd398:public/assets/moonwatch/movement.glb > "$work/base.glb"
pdfimages -j -f 7 -l 7 "$AUDIT" "$work/p7"
pdfimages -j -f 9 -l 9 "$AUDIT" "$work/p9"
python scripts/moonwatch/evidence/center_profile.py --before "$work/base.glb" \
  --dtk5 "$work/p7-000.jpg" --dtk33 "$work/p9-002.jpg" --installed "$work/p7-002.jpg"
```
