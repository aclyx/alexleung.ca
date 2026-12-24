# Revision 54 · Following the fourth wheel to the escapement

The supplied image shows an earlier render with the balance assembly removed. [DTK 23](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/7f/30/j/o1080086415760513412.jpg) is the nearest service stage. A wheel hidden by the small bridge in this view reveals a reversed pair in the reconstruction.

## Which side carries the teeth?

In [DTK 25](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/ff/39/j/o1080086415760513421.jpg), follow the five-spoke drive to the second gold rim immediately behind it. The teeth on that rim meet a small steel pinion visible against a larger gold hub. [DTK 27](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/80/56/j/o1080074715760513427.jpg) and [the film at 3:12](https://www.youtube.com/watch?v=gJDGvSYPijA&t=192s) show the parts loose. The steel leaves stand proud of the brass wheel. The mounted view establishes which side faces the observer. The small wheel at the escapement is a different pinion. The [second service at 5:44](https://www.bilibili.com/video/BV1dUZ4B2EYr/?t=344) shows that second mesh. Its bridge hides the centre of the intermediate wheel. Treat the [DTK sequence](https://ameblo.jp/t-watch-blog/entry-12959707282.html) and its video as one service.

[DTK 28](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/69/80/j/o1080086415760513429.jpg) shows the fourth wheel still in place after removal of the intermediate wheel. [DTK 31](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/cc/48/j/o1080086415760513431.jpg) shows the centre wheel over the third, and the third over the fourth. The service can involve lateral motion and tilt. The exploded view separates along the axes and does not reproduce extraction by a watchmaker.

| Driving rim and driven pinion | Old base | New base |
| ----------------------------- | -------: | -------: |
| Centre and third              |    1.888 |    1.888 |
| Third and fourth              |    0.490 |    0.786 |
| Fourth and intermediate       |    0.240 |    0.538 |
| Intermediate and escape       |    0.961 |    0.321 |

Positive height points to the caseback. The intermediate pinion spans 0.538–0.728. Its brass rim spans 0.321–0.418. There is one working pinion. Its leaves engage the fourth wheel through 0.150 of model height. All shafts, tooth counts and gear phases retain their earlier values.

The stars, lever, stones and roller moved down by 0.640 as a unit. The first trial intersected the raised field of the mainplate at both the long teeth and intermediate rim. Lowering the field from 0.579 to 0.053 keeps the outline seen in [DTK 34](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/29/13/j/o1080086415760513633.jpg). The land, staff lengths and every height in this table are reconstructed. The photos constrain ordering. No calibrated side section is available in the study. The order between the gold stars is still provisional.

## Counting the intermediate leaves

The [measurement script](evidence/train_stack.py) fits equally spaced tip centres projected by an affine camera. Omit one point at a time and predict it from all the others. The tip indices are consecutive on each arc. No missing tooth is inserted within a measured arc. Compare counts from 14 through 18. Errors below are root mean square prediction errors in pixels.

| Visible arc                          |        15 |        16 |        17 |
| ------------------------------------ | --------: | --------: | --------: |
| Eight picks in 25                    |      1.18 |      0.66 |      0.51 |
| Ten colour edges in 27               | 1.29–1.43 | 3.02–3.42 | 4.97–5.37 |
| Same ten and four manual picks in 27 | 5.09–5.53 | 2.11–2.57 | 5.18–5.35 |

The short arcs favour different counts. A fitted ellipse can move its centre and stretch to accommodate a short arc. The longer trace favours 16 under all six colour thresholds. Four low-contrast marks have substantial influence. The two tips under the staff were excluded. Keep 16 as a working count and test it again on a detached, face-on view of another watch. The [previous timing argument](TOOTH-COUNTS.md) also assumes a 60-tooth fourth wheel.

With 16 leaves the ratio of fitted major radii is 0.259–0.263 on the loose part and 0.253 on the mounted arc. The export gives 0.266. Projection, tip rounding and the depth difference between the two faces affect this measurement. The model retains the pitch imposed by the existing bearing positions. The [revision 51](REVISION-51.md) disagreement over the absolute fourth and intermediate rim radii is still open.

## The centre tube

The dark opening and light steel edge appear in 25, 28 and 31. The [detached bridge](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/19/5f/j/o1080060715760513824.jpg) and [loose wheels](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/db/d3/j/o1080060715760513632.jpg) separate the bearing and shaft. Take the median of 360 radial traces, move the centre by half a pixel on either axis, and read both slopes at 35%, 50% and 65% of local contrast. At 31 the dark radius is 9.35–10.20 px and the outer lip 13.20–13.95 px. The wheel's fitted major radius is 127.75 px.

The upper pipe now has inner and outer radii 0.300 and 0.430, seated in a 0.448 bore. The bevel leaves a visible annulus from 0.306 to 0.424. That is 7.8% and 10.8% of the wheel radius. The photo ranges are 7.3–8.0% and 10.3–10.9%. In 25 and 28, a separate comparison uses a hand-picked 26 px bushing radius. The dark radius reaches 34.0–38.7% against 39.0% in the model. The bright lip reaches 50.0–54.0% against 54.1%. These fits share one watch and the edges include reflections. The lower passage is narrower. The light through the narrower passage in a straight view changes when the camera tilts. The hidden step, alloy and clearance remain estimates.

## Checking what the viewer actually sees

The first wider lip passed the geometric check but left a gold shelf across the opening. In a camera tilted 14.66° using the plate outline, the apparent dark radius was only 3.25% of the centre wheel radius. The previous model gave 3.93% and the service photo 7.67%. The revised cut clears both the wheel and the brass shoulder at its base. The steel pipe now runs through the web before stepping down toward the dial. Six transverse sections check the passage. The diameter of the cannon pinion and its friction fit are unchanged.

In the same tilted camera, the revised median dark radius is 7.50%. The three thresholds and five centre positions span 7.18–7.86% against 7.32–7.99% in the photograph. Measure the first brightness rise from the central two pixels to the maximum inside a 14.5 px radius. The red minus blue median in the annulus between six and eight pixels drops from 99 in the rejected trial to −1, compared with 1 in the photograph. This checks whether gold still covers the opening. It cannot recover the alloy, actual depth of the internal step or lighting. The tilted images and the pipe-light script are in the review kit.

## Replay

Use the checkout's pinned Node and Yarn and the Python environment described in [the assembly test](evidence/assembly.py). Supply the original numbered DTK directory. Its source digests are checked by the scripts.

```sh
yarn moonwatch:build
node scripts/moonwatch/verify.mjs
python scripts/moonwatch/evidence/train_stack.py "$DTK" > train-stack54.csv
python scripts/moonwatch/evidence/balance_layers.py > balance_layers.csv
python scripts/moonwatch/evidence/gears.py
python scripts/moonwatch/evidence/regulator.py
python scripts/moonwatch/evidence/banking.py
python scripts/moonwatch/evidence/axial_stack.py
python scripts/moonwatch/evidence/assembly.py
python scripts/moonwatch/evidence/all_pairs.py
yarn jest --runInBand src/features/moonwatch/__tests__/mechanism.test.ts
```

The export check looks from both sides of the hub at 720 angles and counts transitions between steel and brass at a second radius. It also checks the exposed centre annulus and the shaft and bushing at their shared height. The layer test includes extra separation on each of the four levels. The 17-pair sweep checks sampled flank clearance and engagement. It cannot establish tooth pressure, transmitted torque or wear.
