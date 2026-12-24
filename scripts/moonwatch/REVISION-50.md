# Revision 50 · Which train dimensions come from photographs?

The [DTK service sequence](https://ameblo.jp/t-watch-blog/entry-12959707282.html) shows the same 3861 at several stages. The photographs constrain projected edges and centres. They do not determine hidden shoulders, bearing depths, screw threads or a factory dimension drawing. This revision is a candidate. Four previous underside limits are exceeded.

## What the camera shows

- [DTK 23](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/7f/30/j/o1080086415760513412.jpg) shows the five-spoke chronograph drive on the fourth staff. The curved plate below the drive is the pallet bridge. The smaller intermediate bridge carries a jewel and its own screw. The two pallet screws and the intermediate screw have larger apparent rims in the model. Reflections, slots and countersinks affect those widths.
- [DTK 25](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/ff/39/j/o1080086415760513421.jpg) exposes the intermediate wheel below the drive. The steel pinion at the escape wheel and the centre of the intermediate wheel remain visibly different. A steel area in projection could include its arbor, hub and reflections. Its precise section is open.
- [DTK 31](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/cc/48/j/o1080086415760513431.jpg) shows the centre wheel over the third and the third over the fourth. The visible wheel in 23 is a different part from the running fourth wheel in 31. The loose wheels in 26 and 27 give clearer outlines. Detached parts lack an independent scale.
- The [first service at 2 minutes 56 seconds](https://www.youtube.com/watch?v=gJDGvSYPijA&t=176s) and [the second at 5 minutes 46 seconds](https://www.bilibili.com/video/BV1dUZ4B2EYr/?t=346) provide additional views. The latter gives a worse intermediate jewel fit than revision 49. The earlier 861 video is excluded from these measurements.

## Registration

Set the centre at the origin and the fourth at (6.777, 0). The centre-to-fourth span fixes scale and roll. Correct the projected rim before reading positions. None of the quantities below are tolerances.

1. The old camera in the axis-check script records the two-sided plate readings. At the three intensity thresholds, DTK 34, 36, 45 and 46 give a median third position of (3.92585, −1.807225). The model rounds this to (3.926, −1.807). The corresponding lower intermediate seat is near (7.003, 3.347). Using both directly with the old escapement caused interference.
2. For the intermediate bearing use DTK 7, 9, 11, 12 and 18. At the middle threshold of 205 the coordinate medians give (6.866, 3.610). The resulting shaft span is 3.611, down from 3.922. Bare plate estimates give 3.32–3.39. Only the mounted set determined this pivot. The two sets disagree.
3. For each bare image and threshold, compute the two angles from the balance to the escape and pallet pivots. Subtract each corresponding revision 49 angle. The median over all 24 differences is −0.077826 radians. The model uses −0.078. Rotate those axes and the banking direction together around the fixed balance. This preserves the original working lengths of the fork and the escape-to-balance geometry. Their original lengths remain estimates.
4. Recompute each pitch from the distance between shafts and the tooth counts. No tooth count, rate or stack height was selected from a width. The five windows in each wheel are holes in a single web. Measured hub fractions of the outer radius are approximately 0.32, 0.36, 0.27 and 0.36 for the centre, third, fourth and intermediate respectively. Inside rim fractions are 0.80, 0.75, 0.77 and 0.79. Spoke widths are approximations. The third has overlapping wheels in its sectors. Automatic segmentation includes some metal behind it. The mounted and loose intermediate also differ.

## Size and error

The wheel script samples red minus blue at thresholds 13, 18 and 23. Fit the exposed sectors with a regularized ellipse, reject outlying rays, then use the 94th percentile of edge distances for a tip estimate. Fit the plate rim at 205. Scale the result by the assumed plate radius of 13.48. Colour thresholds, height, glare and lens angle all affect the result. The quoted range reflects threshold choice alone.

| Wheel             | Optical tip range | Exported tip |
| ----------------- | ----------------: | -----------: |
| Centre            |         3.93–4.02 |         3.92 |
| Third             |         3.11–3.23 |         3.05 |
| Fourth            |         2.67–2.73 |         2.93 |
| Intermediate      |         2.84–2.92 |         3.02 |
| Chronograph drive |         3.12–3.18 |         3.04 |

The fourth wheel remains about 8% large by this method. The drive reads 198.2 pixels across against 199 in the separate DTK 23 projection. The two results illustrate why fitting one image does not fix a three-dimensional dimension.

## Counterchecks

The 17-point camera is unchanged. In DTK 23 the intermediate error went from 23.06 to 5.52 pixels, the escape from 9.69 to 4.27 and the pallet from 17.89 to 14.31. The third went from 0.99 to 6.39. The five camera controls, including the third, have less independent value than the other twelve marks. The intermediate bridge screw still misses by 31.24 pixels.

Leave each bearing out of the three bare-plate fits. The median errors across camera choices fell from 11.18 to 5.53 pixels for the third, 12.41 to 10.56 for the fourth and 7.94 to 7.58 for the intermediate. These are repeated fits of the same photographs. In the local drive-and-coupling fit, the median intermediate miss fell from 11.71 to 7.88 pixels in DTK 21 and 23. It rose from 6.08 to 18.14 in the second service frames at 346, 348 and 354 seconds and from 4.43 to 9.58 in the uncased reference. The older oblique C reading rose from 20.95 to 38.05 per 1,000. Its previous limit of 23 is exceeded. The build now reports that residual separately. The new registration checks enforce the mounted and lower plate fits. The C discrepancy remains open.

Refitting the detached underside in DTK 30 to the exported axes moves the camera. Four of 17 points exceed the previous maximum differences of 0.07 for centre and 0.13 for third. The centre errors at x = 480 and 500 are +0.084 and +0.117. Third errors at 527 and 538 are −0.237 and −0.189. The replay detects these known discrepancies. The 36 depth rays retain the earlier directions for comparison and add two checks at the overlap of the recesses. The model retains 42 teeth on the crown wheel. The new contrast scan favours 44 in 15 of 27 trials. Centring and masking affect this result. Reconcile the competing fits with the individual gap picks before changing a ratio.

## Reproduction

From the repository root, build the movement and run the following commands with the verified local service photographs and frames. The scripts check source digests. The review folder holds the tools and comparison CSVs. Use a separate output directory.

```sh
yarn moonwatch:build
node scripts/moonwatch/verify.mjs
E=scripts/moonwatch/evidence
python3 "$E/train_wheels.py" "$DTK" "$OUT"
python3 "$E/train_bed.py" "$DTK" "$SERVICE" "$OUT"
python3 "$E/bridge_under.py" "$DTK" "$SERVICE/frame-340.png" "$OUT"
python3 "$E/upper_support.py" "$DTK" "$SERVICE" "$REVIEW/reference.png" > "$OUT/upper-support50.csv"
python3 "$REVIEW/tools/axis-live.py" "$DTK" > "$OUT/axis-live.csv"
python3 "$REVIEW/tools/axis-check.py" "$DTK" --spacing > "$OUT/spacing.csv"
python3 "$E/train_clearance.py"
python3 "$E/gears.py"
node "$REVIEW/tools/gear-views.cjs" "$OUT/wheel-views"
node "$REVIEW/tools/check-candidate.cjs" "$OUT/replay" --renders
```

The local gear check uses both actual starting rotations and the same independent pair table as the full-turn check. The previous local script had a stale 60 to 10 assumption for the second mesh. Its corrected pair is 78 to 13. Both meshes passed 481 sampled positions apiece. The full suite checked 17 pairs over 97,216 sampled positions. A mechanical clearance pass does not establish the shape of a real part.

Against revision 49, 11 of 288 video readings moved closer and four moved farther. Sixteen of the 39 views changed. A repeat against this export matched the sampled poses, 288 readings and all 39 images. Use these as regression references only. Retain the physical discrepancies above with them.
