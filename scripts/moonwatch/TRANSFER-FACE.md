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
