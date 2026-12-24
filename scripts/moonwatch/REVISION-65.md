# Revision 65 · Short escape teeth and operating yoke

## Escapement

The [loose 3861 wheel](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/80/56/j/o1080074715760513427.jpg) and mounted pairs at [344 seconds](https://www.bilibili.com/video/BV1dUZ4B2EYr/?t=344) and [346 seconds](https://www.bilibili.com/video/BV1dUZ4B2EYr/?t=346) put the short gold points ahead of the long ones when measured counterclockwise from the back. The old export had a 1.03° lag. A rigid 8.3° advance of those broad teeth intersected the middle stone in 348 of 721 poses.

Advance the short profile by 0.095 rad and narrow each end from 0.110 to 0.024 rad. This leaves a 4.41° lead. Four installed readings span 5.69° to 6.53°. Moving the shaft pick by three pixels expands the interval to 3.83° to 8.31°. The loose estimate is 7.25°. One loose end spans 3–7 px, compared with 3.85–4.72 in the revised projection. The seated export retains a minimum 0.00887 model mm gap to the middle stone over 721 cycle poses and 201 additional positions per impulse. The animation prescribes the beat. It cannot establish impact timing or transferred force.

## Chronograph

Measure the yoke between its straight edges in [the service sequence](https://ameblo.jp/t-watch-blog/entry-12959707282.html), [removal](https://www.bilibili.com/video/BV1dUZ4B2EYr/?t=119), [reassembly](https://www.bilibili.com/video/BV1dUZ4B2EYr/?t=390) and the [loose layout](https://professionalwatches.com/omega-caliber-3861/). Narrow the free edge from 28.75° to 27.64° relative to the working face. Distance errors decrease in all five views and all 30 registration trials. The contact face, pivot, post and prescribed stroke stay fixed. The contact is hidden.

The dial-side curved strip and the short operating yoke spring are distinct. The exposed dial-side arc is visible in service images. Its pad disappears beneath the hour bridge. The last 0.09 rad of hammer opening remains illustrative. The crown wheel count remains provisional at 42 teeth. Neither a cylinder through the plate nor a wire over the yoke has been added to imply an unseen contact.

## Regression checks

Run `node scripts/moonwatch/verify.mjs` from the site root after building. This checks all eight short ends against the long ones, samples both sides of the yoke edge, and measures both pusher caps relative to the case at transverse stations ±2.96 model mm from their axes. Each projects 2.0886 model mm beyond the mean shoulder. That value pins the rendered geometry. Photographic perspective and case differences limit the accuracy of the measurement.

Run `python3 scripts/moonwatch/evidence/axial_stack.py` for exploded motion. It replaces the rigid catch spring proxy with the bent ribbon drawn by the viewer. Its end is closed and its root meets the stationary guide. A separate sweep takes the pin through 257 positions over the entire guide slot, including travel beyond a full button press. Keep that stress test separate from the operating stroke.

The shared asset supplies all watch views. The release kit includes the camera comparisons, pressure and clearance tests, component register, source measurements and their limits.
