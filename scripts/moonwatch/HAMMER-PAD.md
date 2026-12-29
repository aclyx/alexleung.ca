# Hammer and spring in the 3861

[DTK 10](https://ameblo.jp/t-watch-blog/entry-12959707282.html) shows a dark red spot near the hammer pivot. The loose blade has a broad, turned end. In DTK 7 and 9 the spot appears near the end of the mounted blade. The model treats it as a spring pad. These pictures do not show the underside contact, pressure, or the height of the pad.

## Locate the pad without fitting to the spot

All coordinates use the original 800 px images from the same service. In 10, fix the pivot at (435, 117), withhold the nearest 70, 85 or 100 pixels around it and register the other arms against the silhouette in both directions. Use gray thresholds 185, 205 and 225 and both reflected similarity and affine fits. Across the 18 fits, the previous center missed (469, 87) by 18.81–19.60 px. Inverting the maps gives a median offset of (−1.401, −0.705) model mm from the pivot. Use that to reshape the short lobe and register the pad. This is a fit to a candidate feature.

The [pad check](evidence/hammer_pad.py) freezes the reflected similarity at 85 px and gray 205. For installed views fit the runner, fourth, minute counter, cam, brake, balance and hammer centers. Keep the previously selected hammer angles, based on the distant arm edges. Neither the spring nor the red mark sets the camera.

| Native pixel error | Previous | Revised |
| ------------------ | -------: | ------: |
| DTK 10, loose      |    19.46 |    1.02 |
| DTK 7, installed   |    14.37 |    0.48 |
| DTK 9, installed   |    16.56 |    3.01 |

## Refit the blade

The new pad center is 1.569 from the pivot, down from 2.150. The original toe radius from the clamp was 14.574. Even with unrestricted rotation it could not reach the revised pad. The new span of 13.985, the curve of the leaf and the broadened tip are a joint fit. A shorter trial at 13.618 hit the plate-mounted pad with the back of the blade. The model still approximates flexure by rotating the free span.

Run the pad check from the repository root with optional `--before path/to/previous.glb` for the stale-radius control. Over 86 distinct transform combinations the full blade and its working end both clear the hammer by 0.006009–0.006266 model mm. The pad has 0.174 of metal beyond its footprint. The two working faces and the pivot stay in place.

Run [the spring test](evidence/chronograph_fit.py) with `--photos` and the DTK JPEG directory. At gray 210 the loose spring overlap rises from 0.323 to 0.411. The 95th percentile boundary miss is still 29 px. The blade remains narrower than the loose example and the inferred clamp location remains uncertain. A working gap in this model does not establish the force or timing of a real reset.
