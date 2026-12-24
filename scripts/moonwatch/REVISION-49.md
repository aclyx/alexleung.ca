# The mainplate below the train

The exposed screenshot still contains the train bridge, an intermediate bridge and the pallet bridge. Compare it to [DTK 23](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/7f/30/j/o1080086415760513412.jpg). Removing the two smaller bridges exposes [the intermediate wheel and escapement](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/ff/39/j/o1080086415760513421.jpg). Removing the train bridge exposes [the center, third and fourth wheels](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/cc/48/j/o1080086415760513431.jpg). Only then can we see the cuts around the bearings in [46](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/7e/e7/j/o1080086415760513650.jpg). [34](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/29/13/j/o1080086415760513633.jpg) and [36](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/41/6f/j/o1080086415760513635.jpg) show the same plate with the stem installed. This is one service photographed at several stages.

## Which edge moved?

The recess wraps around three jewels. A second, shallower crescent follows the left edge near the fourth wheel. The second machining pass is visible in projection. Which cut is deeper and by how much remains uncertain. The reconstruction uses recesses of 0.10 and 0.05 model units. Both cuts share the mainplate in every view. The raised balance well meets the first cut. There is no additional moving part.

Measure the center insert and three jewel boundaries by the strongest outward brightness transition in a median radial profile. A single affine camera uses the seven previously registered axes and six screws. The radii come from vertices of the GLB on the same side of the plate. The center changed from 0.711 to 0.920, the third from 0.520 to 0.620, the fourth from 0.711 to 0.633 and the intermediate from 0.520 to 0.485. The bore diameters, tooth profiles and pivots stay fixed. These are visible edges in model coordinates. They do not establish the dimensions of the hidden seats.

Across the three photos the largest radius difference for these four features is 0.010. The corresponding center errors reach 3.20, 10.87, 9.90 and 8.78 source pixels. These are residuals within the camera fit. The same centers contribute to the registration. The model has yet to resolve the displacement of the three train axes and its effect on the spacing of the wheels.

## Edge check

Trace the two curves on image 46. In each image sample the exported plate along normals to 33 manual source picks, at quarter-pixel intervals over ±15 pixels. Use the closest transition between neighboring metal lands. On 46 the 33 underlying crossings have median absolute error 0.625 pixels. For the 66 picks in 34 and 36 the median is 1.625 and the maximum is 6.625. Counting only the 53 where both lands are exposed gives 1.875 and 6.625. The remaining 13 are masked by geometry above the cut. Blank values in the visible column are unscored. The skin column isolates triangles below the raised fittings. Pixel sampling precision exceeds the precision of the photographed edges.

Six mouths show repeatable locations. Their interior steps and closed floors are estimates. Two others follow existing dial-side screw sockets. That correspondence is provisional. The spacer screw is as much as 15.28 pixels from the center of its proposed opening. The narrow rim and the pilot are sometimes stronger signals than the broad shoulder. Keep the full discrepancy table, including those competing boundaries. The perimeter drillings, winding stem opening, sharp transition at the balance well and the pattern of circular graining still differ.

## Lower balance bearing

Repeat the radial measurement using a local camera fitted to the balance, escape, pallet and intermediate pivots and two fixing positions. Compare seven photographs to the second service at [5:44](https://www.bilibili.com/video/BV1dUZ4B2EYr/?t=344), [5:46](https://www.bilibili.com/video/BV1dUZ4B2EYr/?t=346) and [5:54](https://www.bilibili.com/video/BV1dUZ4B2EYr/?t=354). Two shadow lines separate the inner disk from its shoulder and the outer shoulder from the seat. The median center edge across the ten images is about 0.28. The model retains the 0.281 ruby and 0.986 outer radius. The photos put the bright outer transition between 0.970 and 1.000. The video gives 1.055 to 1.070. The local camera residuals are larger in the video, and the lighting reveals a second rim. Neither series settles the outside diameter. Dark reveals at 0.68 and 0.925 represent the two seams. They do not imply separate loose rings.

## Repeat the check

Use the original full-size files in the [DTK service](https://ameblo.jp/t-watch-blog/entry-12959707282.html) and the second service frames identified in the evidence folder. Run these commands from the source checkout with the evidence dependencies installed and a fresh output directory.

```sh
node scripts/moonwatch/build.mjs
node scripts/moonwatch/verify.mjs
python3 scripts/moonwatch/evidence/train_bed.py "$DTK" "$SERVICE" "$OUT"
python3 scripts/moonwatch/evidence/balance_layers.py > "$OUT/balance_layers.csv"
```

The new outputs are bed-edges.csv, bed-features.csv and setting-profile.csv. Check the image hashes before interpreting differences. The [5:17 image](https://www.youtube.com/watch?v=gJDGvSYPijA&t=317s) also contributes a pre-existing feature pick at (463,294). Its distance to the projected plate feature falls from 19.56 to 4.71 pixels. A nearby edge cannot identify a screw or establish a bore depth.
