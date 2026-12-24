# Two screws on the hour switch

Follow the small rocker beside the long hour lock on the dial side. Its large screw stays on the plate. The rear yoke acts on the upper end of the rocker. The smaller screw at the opposite end pushes the lock away from the recorder on Start. On Stop it withdraws and the leaf returns the lock. During reset the hammer can lift the lock without moving the switch. The small screw and lock move independently in that last action.

## What fixes the scale

Compare the [assembled plate](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/bd/8c/j/o1080086415760513221.jpg), [uncovered plate](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/e3/6c/j/o1080086415760513225.jpg), [loose switch](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/d6/71/j/o1080060715760513226.jpg) and [empty seats](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/c1/de/j/o1080086415760513229.jpg) from [one 3861 service](https://ameblo.jp/t-watch-blog/entry-12959707282.html). The loose switch keeps the screw at its end. Its central opening is empty. The post on the long leaf beside it belongs to a different part.

Use the horizontal width of each slotted cap divided by twice the distance between their centers. In the 1080 px images, the pivot and tip centers are approximately (220,350) and (222,507), then (225,352) and (222,512). Cap half widths are about 30 and 22 px, then 31 and 22 px. Allow two pixels each for manual placement and edge selection. These are projected ratios. They cannot recover seat depth, shoulder height or preload.

The previous radii divided by the lever span were 0.091 and 0.110. The new ones are 0.190 and 0.140. The two centers stay within 0.00001 model mm of their previous rest positions. A broader land surrounds the pivot. The bearing flat moves with the radius change, preserving a nominal 0.005 model mm display gap along its normal. The head stays on the switch. Its contact flat belongs to the lock. Slot orientation is illustrative.

Keep the opposing result from the [other service at 8:08](https://www.bilibili.com/video/BV1dUZ4B2EYr/?t=488). A fit using only the central pipe and hour recorder misses the two axes by about 18–30 px at 8:08–8:09. Recheck camera tilt, height and scale with another calibrated view before changing the pivots.

## Regression checks

Run `node scripts/moonwatch/build.mjs`, then `node scripts/moonwatch/verify.mjs`. Each head gets 72 pairs of rays just inside and outside its modeled edge. The inner ray must hit the correct moving or fixed surface. The outer ray must miss the cap. The mechanism tests check tangency during switching. Run `evidence/registration.mjs` with Node and repeat the assembly, all-pair, support, fittings, reset and lock-return checks described in the validation guide. Keep the original marks frozen. A repeatable fit on these photographs cannot establish the hidden input path or actual contact pressure.

## Check what the assembled view hides

A first trial passed solid clearance checks but left the dial support projecting over the fixed head. In the assembled photograph, the support edge lies near x = 261 on the horizontal row through the pivot at y = 350. The head ends near x = 250. The model now uses a shallower curve beside that screw, preserving the three support fastenings and the escapement window. The script casts 540 sightlines through the pivot area and checks both sides of the expected plate edge. Run the test with the dial and hands lifted. The solid dial intentionally hides this entire assembly.
