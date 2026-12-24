# Revision 51 · Pallet bridge, fork and train bridge pockets

The [service photographs](https://ameblo.jp/t-watch-blog/entry-12959707282.html) establish the visible layout. The most useful pair is the [installed bridge](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/7f/30/j/o1080086415760513412.jpg) and the [loose part with its screws](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/b2/7c/j/o1080060715760513417.jpg). The photos show the pivot spacing, visible holes and overlapping edges. Heights, hidden contact faces and working clearances remain model estimates. Coordinates below use model units and original image pixels.

## Two pivots on the curved bridge

I previously rotated the escape and pallet pivots as a pair about the balance. That preserved a spacing of 2.32063. I then measured the two jewel centres relative to five other features on the bridge. Two screws or seats, two round holes and the oblong slot define one affine projection per image. The jewels have no role in fitting that projection. The mounted and loose parts give spans of 2.10438 and 2.07267. The same measurement in the second service gives 2.10053, 2.11593 and 2.14450. These are estimates at the scale of the modelled controls.

The loose pallet jewel had been marked near y = 245. The coloured region puts it at y = 234.2 using a threshold of 16 on red minus green. At that threshold the four centres in the two photos are within 1.20 pixels of the new manual picks. The higher threshold of 32 leaves just 28 pixels on the loose escape jewel and moves its centroid away from the bore. Retain the full threshold sweep.

For each pivot, average the two photo positions transformed back into the bridge plane. Use the direction from the balance to that mean, retaining the previous distance to the balance. Relative to revision 49 the resulting rotations are +0.03326 radians for the escape wheel and −0.04175 for the fork. The model uses +0.033 and −0.042. Their new separation is 2.12554. The banking posts follow the fork. The contact geometry and model pivots share these axes in all views.

On the mounted bridge the local errors fall from 10.12 to 0.68 pixels at the escape and 3.43 to 0.92 at the fork. The detached errors fall from 24.67 to 5.39 and 8.74 to 4.81. Both photos contributed to the fit.

I reserved the three frames of the second service for checking these two angle changes. The figures below are distances to image picks in the 898 × 505 player. The three images are correlated and other parts of the reconstruction already use this service.

- [5 minutes 50 seconds](https://www.bilibili.com/video/BV1dUZ4B2EYr/?t=350) gives escape 10.37 → 1.58 and fork 3.11 → 1.61.
- [5 minutes 52 seconds](https://www.bilibili.com/video/BV1dUZ4B2EYr/?t=352) gives escape 11.43 → 1.67 and fork 2.57 → 1.49.
- [5 minutes 54 seconds](https://www.bilibili.com/video/BV1dUZ4B2EYr/?t=354) gives escape 9.29 → 2.63 and fork 3.57 → 1.62.

## Why the whole movement still differs

Keep the original rim camera frozen for the 17-point comparison. The errors at the escape and fork increase from 4.27 to 12.64 pixels and 14.31 to 15.68. The older escape reference uses y = 638, one pixel above the local hand pick. The intermediate screw misses by 31.24 pixels, the largest offset. Fitting a projective transform to the other 16 points predicts the same three targets to 1.71, 1.39 and 9.55 pixels. A five-point affine camera on the upper train gives 16.29, 22.85 and 25.78 pixels. These projections use controls at different heights. The spread limits what can be inferred about the global position from a single image.

The 288-point comparison with the earlier video cameras also gets worse at six landmarks, including the escape and intermediate radius. Two move closer. Keep those results in the record. The camera and the geometry need separate checks.

## Screw size and outline

The six head widths of the two loose screws range from 106.72 to 113.57 pixels. Their median of 111.82 pixels divided by twice the local major scale of 77.05 gives a common model radius of 0.726. The two loose screws cannot be assigned to seats from this photo alone. The model keeps the threaded axes fixed and reduces the two surrounding recess edges to 0.774 and 0.779. The apparent dark widths on the mounted bridge change from 49.5 and 52 pixels to 47 and 50. The photograph gives 44 and 46. The apparent rim includes the countersink and shadow. The intermediate screw stays unchanged because its unprojected rim and its projected rim suggest different corrections.

The loose bridge outline overlaps the export by 85.98 to 93.47 percent across the sampled depth signs and thresholds. This silhouette test uses the jewels and seat rings as controls. The outline and the six openings are scored separately. The outline score alone says little about the shape of each opening.

## The metal behind the middle stone

[DTK 27](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/80/56/j/o1080074715760513427.jpg) shows three stones. The middle stone projects beyond the web. Place each outer stone relative to its locking tooth at the corresponding bank. Transform both endpoints to the escape frame, rotate with the escape assembly and transform back to the new lever frame at that bank. Shorten the reach of the middle stone by 0.195, the change in span. The first assembly check then caught the short teeth touching the backing in eight of 721 samples. Shortening the web by the same distance removes that interference. The minimum mesh gap between escape and fork is now 0.00494. This gap belongs to the simulation. Actual running clearance is unknown.

The detached fork still has a large outline discrepancy. At the middle threshold a flat fit to the pivot and three tips misses the tail by 24.78 pixels, with 65.26 percent mask overlap. Varying the sign of the inferred vertical offset still leaves more than 22 pixels. A new fork profile needs an independent view that establishes the direction of the tail relative to the horns and banking stops.

The intermediate wheel drives the escape pinion. Keeping the 78 and 13 teeth in mesh as their separation changes increases the modelled outer radius from about 3.02 to 3.16. [DTK 25](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/ff/39/j/o1080086415760513421.jpg) suggests 2.83–2.92. The fourth wheel remains at 2.93 against 2.67–2.73. Resolve shaft positions, pitch and tip heights jointly before reducing either rim.

## The underside of the train bridge

[DTK 30](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/19/5f/j/o1080060715760513824.jpg) shows two arcs cut for the centre and third wheels. Five bearing positions register the photograph. The centre pocket fits a circle at (−0.090, −0.026) with radius 4.301. The third fits (3.7735, −1.8725) with radius 1.634. Keep the bores on the wheel axes. The offsets apply only to the visible walls. The next level retains a 0.2 land. The metal thickness is inferred.

The export now meets all 17 measured edges with the original 0.07 and 0.13 limits. The worst absolute profile errors are 0.04249 and 0.03217. Previously four points missed. Refitting without each point in turn leaves one failed prediction at (519, 206), with error 0.08955 against 0.07. This endpoint constrains the fit and needs separate confirmation.

## Reproduction

Run the normal Moonwatch build. From the checkout, run [pallet_study.py](evidence/pallet_study.py) with the numbered DTK folder, the independent service frame folder and an output directory. It verifies the image hashes, reads the exported axes, measures the jewel colours and tests the arc fits. Use [bridge_under.py](evidence/bridge_under.py) with the photos, frame 340 and the output directory to measure the actual mesh. The 34 rays in verify.mjs bracket those photographed edges. Run [exposed_train.py](evidence/exposed_train.py) for the alternate camera fits. The [regulator](evidence/regulator.py), [assembly](evidence/assembly.py) and [gear](evidence/gears.py) checks cover different interactions. A positive result on the stones alone missed the collision with the web.
