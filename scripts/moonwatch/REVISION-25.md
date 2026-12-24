# Two guides for the upper pusher

The upper pusher slides a blade past two fixed shoulders. Lift the hammer in the exploded view to see the inboard screw. Its head now matches the one nearer the case. The shoulders underneath have different jobs and retain their previous diameters. Both slots, the axes, the press distance and the spring return are unchanged.

## What we measured

The [first exposed view](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/86/2b/j/o1080086415760513243.jpg) and [second view](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/47/47/j/o1080086415760513245.jpg) come from [one 3861 repair](https://ameblo.jp/t-watch-blog/entry-12959707282.html). Look along the slotted strip near the top of the frame. The two heads are visible at once. The screw that remains visible with the hammer fitted is the outer one.

For each face, sample a radial intensity drop every two degrees. Fit a tilted ellipse to the strongest falling edges in a narrow band around the rim. Discard weak gradients and boundary peaks. Require at least 90 of the 180 rays to land within 1.5 approximate pixels of the fit. Repeat for three bands and three starting points. These are sensitivity checks on two photographs. The lip, reflection, slot, tilt and relative height can shift the edge.

The inner to outer radius ratios span 0.9525 to 1.0053 horizontally and 0.9862 to 1.0064 vertically. The old 27/35 ratio was 0.7714. We kept the existing outer radius of 0.945 model units and used it for both heads. Equal nominal sizes are a reconstruction. Neither the absolute diameter nor the hidden shoulder dimensions have a calibrated measurement.

## Why the axes stayed put

Moving the guide by 0.7274 and 0.5056 model units improves four frames of the same service. In a separate [uncased view](https://www.bilibili.com/video/BV1dUZ4B2EYr/?t=118), the discrepancy rises from 10.31 to 35.58 pixels. In the [running watch](https://www.youtube.com/watch?v=j0BzS9nggaw&t=238s) it rises from 6.03 to 14.30. These distances use each image’s own scale. We rejected the translation. A square-on image of both exposed guides in another 3861 would help.

## Repeat the checks

From the repository root, run the following with the packages listed in the [movement guide](README.md). Supply the two original images as 11.jpg and 12.jpg and the verified-sources.json from the review archive. The script checks the source hashes before measuring.

```sh
python3 scripts/moonwatch/evidence/guide_rims.py /path/to/photos /path/to/verified-sources.json
yarn moonwatch:build
node scripts/moonwatch/verify.mjs
python3 scripts/moonwatch/evidence/operating_guides.py
python3 scripts/moonwatch/evidence/all_pairs.py
```

The old ray at (183, 463) now sees a polished flat through the hammer opening. At (175, 459) the support remains visible. Check both and measure the two exported steel rims independently. Across 1,052 sampled poses, the smallest inboard gaps are 0.004 to the ledge, 0.011 to the hammer, 0.04415 to the blade and 0.05752 to the return spring, in model units. The test reuses identical transforms. It checks exterior triangle distances at sampled states. It cannot certify manufacturing tolerance, wear, force or continuous contact.

The comparison against [revision 24](REVISION-24.md) changed 12 of 39 camera images. All 288 projected marks and sampled mechanism values stayed unchanged. The marks measure position and selected radii. They missed the relative head width, which now has its own check.
