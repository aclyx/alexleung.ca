# Two complete rims, the winding stem and the reset slide

The loose winding pinion shows 14 outer teeth. The earlier model used 22. The same turn of the crown now advances the ratchet by 14/60 turn. The free ring between them changes the speed of the ring itself. Its count cancels when computing the output. The 60-tooth ratchet and four hours per barrel turn remain estimates.

## What can be counted

Count the outer tips once around each loose part in the [3861 service](https://ameblo.jp/t-watch-blog/entry-12959707282.html). The 800-pixel images and the raw coordinates in `evidence/recorder.py` use the photographed orientation. This service and [the video montage](https://www.youtube.com/watch?v=gJDGvSYPijA&t=128s) share imagery. Different stages can reveal occluded parts, but do not provide independent watches.

| Loose wheel                                                                                                                     | Tips in order | Root mean square distance to fitted tips    | Caution                                                                       |
| ------------------------------------------------------------------------------------------------------------------------------- | ------------: | ------------------------------------------- | ----------------------------------------------------------------------------- |
| [Transfer, image 19](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/76/02/j/o1080060715760513400.jpg?caw=800)       |            20 | 1.68 px, versus 4.68 for 19 and 5.44 for 21 | The protruding staff is off the center of the toothed disc in projection.     |
| [Winding pinion, image 44](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/25/ac/j/o1080060715760513648.jpg?caw=800) |            14 | 1.17 px, versus 6.61 for 13 and 5.30 for 15 | Count the outside teeth. The inner dogs engage the sliding pinion separately. |

For each trial count N, fit both image coordinates to a constant plus sine and cosine of 2πi/N. The full-rim count comes from tracing the perimeter. The residual only checks the regularity of that reading. The comparison page withholds each tip in turn, so its prediction errors are larger. See also the [separate partial arcs](REVISION-5.md). The earlier winding ratio there describes v5.

## What locates the minute transfer

Register on the runner and the 30-minute counter in each photo. Give their centers the model spacing of 6.777. Withhold the transfer. The arithmetic mean of the first two inferred positions, rounded to 0.001 model mm, locates the new pivot at (−3.468, 1.882). The same position drives the bridge jewel, shaft and both pitch circles. The installed counter and transfer share a module and remain 3.807 apart.

| Stage                                                                                                                              | Estimated X, Y | Distance to v7, then v8 in source px |
| ---------------------------------------------------------------------------------------------------------------------------------- | -------------- | ------------------------------------ |
| [Upper bridge](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/47/47/j/o1080086415760513245.jpg?caw=800)                | −3.469, 1.879  | 4.30 → 0.07                          |
| [Lower bearing](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/41/94/j/o1080086415760513406.jpg?caw=800)               | −3.466, 1.884  | 4.09 → 0.06                          |
| [Jumper exposed](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/2f/27/j/o1080086415760513251.jpg?caw=800)              | −3.549, 1.885  | 6.07 → 1.87                          |
| [Bridge face](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/fc/37/j/o1080060715760513391.jpg?caw=800)                 | −3.328, 1.956  | 1.52 → 6.76                          |
| [Bridge underside, reflected](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/f5/92/j/o1080060715760513394.jpg?caw=800) | −3.398, 1.784  | 8.25 → 5.22                          |
| [Installed tips](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/36/bd/j/o1080086415760513397.jpg?caw=800)              | −3.435, 2.041  | 3.72 → 3.53                          |

The first two residuals reflect fitting. They do not establish micron-scale accuracy. The loose face and the separate steel reverse-panda projection favor the old location. In the latter the small jewel residual increased from 22.85 to 29.36 per 1,000 window units. The oblique uncased check improved from 5.00 to 4.33. Check the upper and lower jewels with a calibrated normal view before treating the new bearing as final.

The [folded spring](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/99/bd/j/o1080060715760513386.jpg?caw=800) now bears on the smaller counter. A stationary shoulder on the bridge passes through a slot in the operating web. Its placement, slot and working height are reconstructions. The first partial hand position occurs at beat 353 of 360. The finger lifts the jumper to half a step by beat 359 and the spring completes it. Across 2,570 samples in ten releases, 1,766 samples under load have 0.000259 to 0.000525 model mm of clearance. The spring and contact are kinematic. The owner recording only constrains the direction of the return, as described in [the reset study](REVISION-6.md).

## What carries the crown input

Compare the [installed setting works](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/29/13/j/o1080086415760513633.jpg?caw=800) and the [two exposed pinions](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/41/6f/j/o1080086415760513635.jpg?caw=800). The loose stem shows a pilot, square, lever groove, larger journal and outer shoulder. The model takes their order from the photograph. The diameters, 12 clutch dogs, 44-tooth ring and axial planes are estimates.

Simply substituting 14 leaves made the old face tooth taper to zero. Extending the rim through the drum intersected the mainspring. Raising the stem to −0.865 and the setting face to −1.685 keeps the two pinions on one axis. The case bore and crown move with it. The old dial-side jewel would have been inside the taller setting wheel. A pipe supported by the mainplate separates the wheel from the independent recorder shaft. The minimum radial margins to the shaft, wheel and plate recess are 0.01710, 0.01296 and 0.05912 model mm. The outer marks at [3:39](https://www.youtube.com/watch?v=gJDGvSYPijA&t=219s) and [3:56](https://www.youtube.com/watch?v=gJDGvSYPijA&t=236s) are off the projected axis. The installed length and actual crown state at those marks remain open.

One turn winds 56 simulated minutes, with a limit of 50 hours. A full wind from empty therefore needs 53.57 turns before accounting for running time. During winding the watch still spends reserve. The same input reaches the spring, barrel and six indications through the shared clock. A depleted watch stops until it is rewound. This is a prescribed rate with energy accounting. No measured torque or friction curve is available.

## Which edge resets the hours

The [installed plate](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/4a/0d/j/o1080086415760513641.jpg?caw=800) and [loose pieces](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/7b/a5/j/o1080060715760513642.jpg?caw=800) show a curled heel behind the hammer pivot and a bend across the short outer end of the slide. The revised crest is separate from the small working arc. The raised lip passes above the hammer. The lower face drives it. The pin then lifts the hour lock and the hammer seats against the heart beneath the recorder. The slipping drive lets that wheel return without winding the barrel backwards.

At [4:31](https://www.youtube.com/watch?v=gJDGvSYPijA&t=271s), the hammer mark improves from 24.71 to 19.80 px. The first strap mark misses an internal shoulder by 0.38 px and the silhouette by 6.97 px. The second still misses by 5.21 and 11.92 px respectively. The shoulder assignment is provisional. At [4:32](https://www.youtube.com/watch?v=gJDGvSYPijA&t=272s), the four outline marks fit best at 49% travel under the frozen camera. The apparent agreement with the modeled 48.06% take-up cannot establish timing from disassembly stills. Keep the continuous uncased push and return open.

## Repeat

Use the project root and the dependencies listed in [the engineering guide](README.md). Compare these outputs before replacing any images. Keep the original captures and the new candidate separate.

```sh
node scripts/moonwatch/build.mjs
node scripts/moonwatch/verify.mjs
python3 scripts/moonwatch/evidence/recorder.py
python3 scripts/moonwatch/evidence/openings.py
python3 scripts/moonwatch/evidence/gears.py
python3 scripts/moonwatch/evidence/pickup.py
python3 scripts/moonwatch/evidence/reset.py
python3 scripts/moonwatch/evidence/lock_return.py
python3 scripts/moonwatch/evidence/all_pairs.py
```
