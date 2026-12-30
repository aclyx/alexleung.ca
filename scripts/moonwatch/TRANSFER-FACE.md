# Minute transfer wheel, group 034

[DTK 18](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/36/bd/j/o1080086415760513397.jpg) shows a small gold-colored wheel beside the recorder and runner. In [DTK 19](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/76/02/j/o1080060715760513400.jpg) a loose wheel with a stepped central arbor shows a similar face. These are two views in one Cal. 3861 service. The earlier model added a separate raised silver-colored annulus over the tooth plate, from radius 0.370 to 1.096, Z 2.460 to 2.515. Neither view shows a comparable edge.

## Checking the boundary

Fit an oblique circular tip envelope using seven visible tips in 18 and twenty in 19, plus the end of the central arbor. Use the native 800 px print JPEGs. Pick the tips at a red minus blue threshold of 32 on an 8-bit scale. The RMS tip residuals of 0.74 and 1.67 px are fit errors. The face colors did not determine the cameras. The 25.3 px displacement from the loose rim center to the arbor tip favors the long side of the modeled wheel facing the camera. The short end could project less than 9 px at this scale. That comparison depends on the model's shaft proportions.

Compare a clear fan within 50° of the image X axis, plus 130–180° in the loose view. The previously added ring reached 66.3% of the tip radius. Take the median red minus blue from 41–60% and the median radial contrast across the expected boundary between 57–62.4% and 70–75.4%.

| View              | Inner band | Across boundary |
| ----------------- | ---------: | --------------: |
| DTK 18, installed |      105.8 |             2.6 |
| DTK 19, loose     |      101.0 |             3.4 |

Thresholds of 20 and 48 for the tip fit give boundary differences of 1.8 to 5.4 across the two views. A shallow step in the same finish could be hidden. The color test alone cannot establish the alloy. The modeled upper journal still looks slender in the loose comparison. Changing its diameter would also affect the fitted jewel.

## Contact and replay

The wheel fits directly around the existing shaft at radius 0.250. The former ring stopped 0.119 model mm short of the shaft. The pickup reaches the toothed rim but falls 0.539 short of the former ring. The pivot supports, 20 existing teeth and prescribed motion are unchanged. The exact attachment and load transfer remain inferred.

From the repository root with the [recorder comparison](RECORDER-FACES.md) dependencies, run the following checks. The photo directory and alternate GLB path are optional for the first script.

```sh
python scripts/moonwatch/evidence/transfer_face.py "$DTK"
python scripts/moonwatch/evidence/chrono_states.py
python scripts/moonwatch/evidence/pickup_seat.py
```

The face check samples 72 axial sections, checks the complete shaft fit in the tooth plane and rejects any raised surface outside the shaft. The other scripts exercise tooth contacts, both reset directions, pickup clearance and forced overtravel.

## Can the wheel leave the lower jewel?

In the earlier export the lower pivot ends at Z 2.068 and the top of its jewel is at 2.133. The last straight part leaves the bore after 0.051 mm of upward movement. The complete pivot leaves after 0.065. The upper shoulder has radius 0.250 and a bevel that leaves a flat end of radius 0.205. The hidden entrance to the upper stone widened to 0.2832, so the shoulder could enter it.

Freeze the other installed groups at their raw export positions, omit the teaching overlay and translate the whole transfer straight up. At 0.066 mm it is past the bottom jewel with a positive gap of 0.003576 to the nearest remaining part. Check the entire approach by subdividing until the midpoint clearance exceeds the travel to either end. The remaining lower bound is 0.00151 mm. The wheel could disengage even though every radial bearing check passed at rest.

### Keep both pivots seated

Keep the location and through bore of the small bridge stone. Use the existing top oil sink radius of 1.8 times the bore, 0.1332 mm, for the underside mouth too. Scale both intermediate flare stations about the straight bore. This preserves their heights and the exterior of the jewel. Extend the upper shoulder by 0.020 mm, preserving the end of the pivot, its overlap with the shoulder, the arbor diameter, tooth plane, lower pin and center-wheel clearance. This gives 0.040 mm centered travel toward the upper jewel, close to the neighboring runner's 0.04065 mm shoulder clearance. The opposite clearance remains 0.029 mm.

The smaller opening alone still permits 0.060 mm of travel when centered, leaving only bevel contact at the lower end. Increasing only the height of the shoulder leaves it small enough to pass through the old mouth. A wider shaft would change its fit to the brass wheel and the loose silhouette. Neither a separate thrust washer nor a concealed fixing is needed for this correction. The exact internal profile remains inferred.

Run the [geometric check](evidence/transfer_retention.py). The revised model clears the whole stationary assembly from 0.00001 inside one stop to the same distance inside the other. Moving 0.00001 beyond either stop intersects the corresponding jewel. The normal raw and packed export checks also cast axial rays at 120 positions on each flat and retest the opposite bearing at the travel limit.

```sh
python scripts/moonwatch/evidence/transfer_retention.py
git show be41756:public/assets/moonwatch/movement.glb > /tmp/transfer-before.glb
# Negative control. Prints the free escape and fails the upper thrust-face check.
python scripts/moonwatch/evidence/transfer_retention.py /tmp/transfer-before.glb
```

### Can the transfer staff escape if it tilts?

[Check the raw shoulder flats, straight pivots and two pierced rubies](evidence/transfer_retention.py). Start assembled and allow any wheel rotation. Consider the first instant the upper shoulder centre could move 0.035 down or 0.044 up, or the staff could lean by 1.5°. At every pose up to such a limit, Z 2.123 and 3.900 still cut the straight sections of both pivots and bores. An oblique pivot section contains the inscribed disk of the straight shaft. Even at the widest part of either polygonal bore the axis offset is at most 0.018692. Across 1.777 between the cuts that limits lean to 1.20517°.

Both shoulder centres lie between the cuts. A circle of radius 0.180 on each flat therefore projects within the corresponding jewel face at every azimuth. Lower and upper radial margins are at least 0.07924 and 0.02804. The ring meets the jewel before either axial limit. Centred travel is 0.029 down or 0.040 up. Tilting by angle `a` consumes `0.180 sin(a)` of axial clearance at the high or low edge, more than the vertical change at the end of either narrower pivot including the cosine loss along the staff. At least 0.010998 of straight journal remains in the lower ruby and 0.186998 in the upper. This bounds rigid retention with fixed bearings. It does not establish the actual calibre's endshake, measured preload or usable tooth contact at every allowable tilt.

Intersect the vertical spans at every permitted tilt and height. Beyond the 0.180 radius, bound the extra axial shift of an edge by its remaining radius times the sine of the tilt. Include the axial shortening between each shoulder and the opposite wheel face. The common height band from 2.35124 to 2.39993 stays inside the counter's teeth and includes the pickup midplane at 2.35750. Radial play may still change which tooth touches. The test leaves lateral force balance open.

## Loose transfer arbor in DTK 19

Use the [loose wheel](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/76/02/j/o1080060715760513400.jpg) in the audit at 1080 × 607. Reuse the camera fitted to the transfer face in the print copy, with the long end facing the viewer. Register only the transverse offset using seven cuts through the shaft. At red thresholds of 130, 145 and 160 the median shaft widths are 26.65, 27.30 and 27.80 px. The existing 0.500 mm diameter projects to 28.00 px.

Withhold 14 points across the upper shoulder, leaving out the thin pivot and steep sides. Compare each GLB's projected shaft outline at 18 rotations covering one facet period. At threshold 145 with the tooth tips assigned to the midplane, raising the shoulder from Z 3.360 to 3.380 reduces the median RMS edge error from 3.341 to 2.914 px. Across the three thresholds and assigning the tips to either wheel face or the midplane, all 162 paired comparisons improve by 0.298–0.434 px. These are sensitivity checks on a single photograph.

The change is consistent with the observed direction. Its projected displacement of 0.436 px is smaller than the original tip fit residual of about 2.25 px at this resolution. The exact shoulder height, hidden jewel profile and axial play remain inferred from the need to retain both journals.

Run from the repository root with the assembly environment, Pillow, SciPy and Poppler. The script checks the JPEG hash. Omit `--before` to measure only the current model.

```sh
pdfimages -j "$AUDIT" /tmp/ref
git show be41756:public/assets/moonwatch/movement.glb > /tmp/transfer-before.glb
python scripts/moonwatch/evidence/transfer_arbor.py /tmp/ref-042.jpg --before /tmp/transfer-before.glb
```
