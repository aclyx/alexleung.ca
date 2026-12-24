# The exposed movement and the chronograph brake

## What the photograph can establish

[DTK 23](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/7f/30/j/o1080086415760513412.jpg) shows a 3861 after the balance, seconds runner and upper chronograph parts have been removed. It still has the five-spoke drive, the two smaller bridges and the spring just above the centre bushing. Compare those features with [the rest of the service](https://ameblo.jp/t-watch-blog/entry-12959707282.html), particularly 25, 28 and 29. A visible edge in the assembled photo can belong to a different layer.

The 17-point check uses the exported pivots, bearings and screw seats. The first fit uses the five train axes from the earlier bridge study. The second predicts each point from the other sixteen across the plate. The two projections give different errors in the source photograph. For example, the spring screw misses by 2.17 and 5.70 pixels. The brake post misses by 8.05 and 6.37. The screw at the end of the curved bridge misses by 30.66 and 6.47. The centre of the five-spoke drive contributes to the first fit. Its error with that point omitted in the wide fit is 8.03 pixels. The wider fit allows perspective, but surfaces in the movement are at different heights. Some marks also informed construction. These are sensitivity checks on the same photo.

The outer silhouette of the train bridge agrees better than its visible steps, openings and finish. The model exposes gold teeth at the top that are hidden in 23. The apparent diameter of the drive exceeds the projected model by about 10 to 18 pixels when scaled on the train bridge. The closer fit on the plane of the chronograph wheels is described in revision 37. Changing the pitch radius in isolation would also change tooth engagement. The discrepancy remains open.

The balance is absent from 23. In the assembled export, rays through the rim meet the centre wheel above it 75 times, the seconds runner above it 69 times and the intermediate wheel below it 54 times. The smallest sampled gap between the centre wheel and balance is 0.028 model units. These are order and interference checks on the reconstruction. They supply no real stack heights.

## Identifying the two pieces

[DTK 13](https://ameblo.jp/t-watch-blog/entry-12959707282.html) shows the upper lever with one large hole and a stud, and a separate yoke with two holes. The second 3861 service shows [the brake before removal](https://www.bilibili.com/video/BV1dUZ4B2EYr/?t=134) and [the yoke on its post](https://www.bilibili.com/video/BV1dUZ4B2EYr/?t=136). We used the hole centres to predict the hook position without fitting to the hook. At 136, 138 and 140 seconds the predicted tip missed by 6.27, 7.83 and 8.75 pixels. The reflected orientation missed by 119.40, 119.28 and 113.80 pixels. Consecutive frames come from one service. Glare, tilt and the nearby plate make the nearest high-contrast edge alone ambiguous.

We projected each plate from the GLB onto the source image using the same holes. At three brightness thresholds the area of the intersection divided by the union is 94.3–95.6% for the upper lever and 91.4–94.2% for the lower yoke. This includes the openings. The median distance between outer edges is 1.0–1.4 pixels. This tests the tracing against its source. The model projects a 19.54 pixel stud hole. The bright opening measures 16.96–18.44 pixels, while the steepest gradients across 90 diameters give a median of 18.63 pixels with a 5th to 95th percentile range of 17.65–20.40. The small hole may be oversized. The photograph cannot distinguish the width of the running bore from the bevel and its shadow.

The [older steel brake discussion](https://omegaforums.net/threads/speedmaster-pro-delrin-brake.44982/page-2) and [863 parts sheet](https://gleave.london/content/TECH/Omega%20863.pdf#page=2) help with terminology. The profiles use the two loose 3861 parts. The model carries both on one pivot and connects them with the stud. A short reconstructed arc on the hook follows a calculated cam surface. The underside of the curved nose extends down to the rim. Those two contact profiles, the clearances, shoulder heights and the assumption of no relative movement at the stud remain estimates.

## Motion and limits

Compare [Start](https://www.youtube.com/watch?v=j0BzS9nggaw&t=239s), [Stop](https://www.youtube.com/watch?v=j0BzS9nggaw&t=244s) and [Reset](https://www.youtube.com/watch?v=j0BzS9nggaw&t=246s). The motion study tracks the stud in 22 stills with five patch sizes and two registrations. Angles are relative to the stopped frame at 244.8 seconds. The median running angle is 1.54° and the reset angle is 2.80°. The two sets of estimates span 1.16–1.91° and 2.46–3.27°. Each endpoint used to be 8.02°. These ranges describe tracking sensitivity. They are not confidence intervals.

The model moves from reset clearance to running clearance on the first start. Stop brings the curved end to the rim. A resume lifts it again. We checked 481 poses and swept a full tooth pitch in 161 steps at each of the three endpoints. At Stop the ideal faces remain 0.00112–0.00124 model units apart. The minimum sampled release gap is 0.12624 running and 0.22661 after reset. The stud stays at least 0.119 from the hammer in this test. The reset motion is prescribed. A load path, spring force and exact instant of release are still unverified.

## Where registrations disagree

The brake post moved toward the positions in photos 11, 12, 14, 23 and 28. We measured the spring fixing separately in seven views, excluding that screw from each bridge registration. An early trial at (−4.10, −2.04) intersected the centre wheel. The fitted screw now sits at (−4.16, −2.17). Its support clears the wheel by 0.040 in the exported pose. At the reconstructed height the displaced fork intersects the post at whole degrees from 50 through 75. The four photographed angles in 21, 23, 25 and 28 all fail the rigid trial. Only the teardown comparison parks the spring at 49°. The operating spring stays above the bushing.

Six pivot marks in the original film get worse, by up to 4.74 pixels. One lever feature improves by 10.8 pixels. The older construction image now gives 10.59 per thousand RMS for 13 points and 4.59 for the twelve excluding the cock screw. The latter exceeds the previous limit of 4. The report retains both scores. The eleven unaffected landmarks must still meet that limit. The new brake check requires all five service offsets below 0.17 model units, the three installed offsets below 0.10 and an improvement on the old post in every view. This change favours the service stills. It does not reconcile the cameras.

## Repeating the checks

Run these commands from the project root with the project dependencies and the Python environment in the validation guide. The two film directories contain the original player frames. The images remain with their publishers. See the filenames and checksums in the scripts and tables.

```sh
node scripts/moonwatch/verify.mjs
python3 scripts/moonwatch/evidence/exposed_train.py
python3 scripts/moonwatch/evidence/brake_axes.py
python3 scripts/moonwatch/evidence/brake_profiles.py DTK_DIRECTORY
python3 scripts/moonwatch/evidence/brake_service.py DTK_DIRECTORY SERVICE_FRAMES
python3 scripts/moonwatch/evidence/brake_motion.py OPERATING_FRAMES
python3 scripts/moonwatch/evidence/brake_pair.py
python3 scripts/moonwatch/evidence/runner_leaf.py
```
