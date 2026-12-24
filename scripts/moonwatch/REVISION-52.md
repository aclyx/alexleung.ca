# Revision 52 · The shoulder above the balance and the pallet fork

## What the photograph actually shows

The exposed view corresponds most closely to [DTK 23](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/7f/30/j/o1080086415760513412.jpg) from [this 3861 service](https://ameblo.jp/t-watch-blog/entry-12959707282.html). The balance and chronograph mechanism are off. The gold five-spoke drive, pallet bridge and broad train bridge remain. The earlier screenshot has a different orientation, missing drillings and a much simpler bridge outline. A similar wheel diameter alone cannot verify the surrounding parts.

The working view uses the same movement as the assembled watch. The train bridge and its upper bearing face lift together. They represent different levels of one plate in [the loose part](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/86/27/j/o1080060715760513821.jpg). That photograph shows a continuous edge from the arch toward the right shoulder. It also shows two diagonal bands across this area. Their exact finish and the thickness above the balance remain unresolved.

## A missing section of the bridge

The raised face stopped at a straight line across the cut for the balance rim. That left a V in the combined outline. I extended the face to the shared outline above the recess and tapered it next to the steel ledge. The first extension crossed that ledge. I rejected it after 33 contacts outside the mating plane. The current joint has 65,825 touching triangle pairs at 2.066 model units. The lower rim clearance and the positions of the shafts are unchanged.

I compared 21 vertical sections per photo, five pixels apart. The outer edge is the strongest light-to-dark transition across three columns in the installed views. The loose part has a dark edge against white, so the sign reverses. The search windows are fixed in source pixels. The code checks the file digests. It projects the exported bridge and bearing face together. The camera uses the perimeter, centre and train axes. I repeated the fit at grey thresholds 175, 205 and 225. The edge picks do not set the camera.

At 205, the mean absolute vertical offsets in source pixels changed as follows.

| Photograph                                                                                        | Earlier | Revised | Largest remaining offset |
| ------------------------------------------------------------------------------------------------- | ------: | ------: | -----------------------: |
| [23](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/7f/30/j/o1080086415760513412.jpg) |    9.33 |    2.15 |                     4.45 |
| [25](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/ff/39/j/o1080086415760513421.jpg) |    7.07 |    3.08 |                     7.85 |
| [28](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/69/80/j/o1080086415760513429.jpg) |   11.43 |    3.89 |                     6.40 |
| [29](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/86/27/j/o1080060715760513821.jpg) |   14.85 |   10.05 |                    11.90 |

At column 725 of photo 23 the bevel ends at row 479.5. The model changed from 454.1 to 478.0. Subtracting a line through the endpoints removes vertical offset and linear tilt. The largest difference in that profile fell from 24.57 to 1.06 pixels. The loose bridge retains a 4.15 pixel shape error under that test. Three readings in 25 got worse. All four photographs come from one service. The separate [service frame at 2 minutes 56 seconds](https://www.youtube.com/watch?v=gJDGvSYPijA&t=176s) has an existing bridge mark at (430, 273) whose distance fell from 14.21 to 9.86 pixels. The mark only checks proximity to projected metal.

## Three working stones

In [DTK 27](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/80/56/j/o1080074715760513427.jpg) the outer stones slope in opposite directions. I replaced rounded bars with straight sides, separate inclined faces and small bevels. The middle stone sits in the web between the curved arms. The long teeth alternate between the two locking stones. The shorter teeth pass the middle stone during the indirect impulse. The model samples prescribed motion and leaves small positive gaps. It does not calculate impact forces.

The reference uses the staff and three tip picks. Both projections below use intensity 195 and the flat depth hypothesis. Overlap is the intersection of filled silhouettes divided by their union. The first comparison freezes the registration from revision 51, so moving a tip cannot move the camera.

| Projection                   | Whole fork | Tail only | Tail endpoint error |
| ---------------------------- | ---------: | --------: | ------------------: |
| Revision 51                  |     65.26% |     9.26% |            24.78 px |
| Revision 52, previous camera |     70.70% |    23.82% |            18.99 px |
| Revision 52, refitted camera |     71.65% |    61.39% |            10.18 px |

The refit changes the map because the tip positions changed. The height of the staff relative to the tips is uncertain. The alternate depth signs and grey thresholds remain in the CSV. Neither comparison is independent of the photograph used to shape the part.

I measured visible ruby using the smaller of red and blue minus green at thresholds 10, 14, 16, 18 and 20. Inside each 34 pixel search radius, the first principal axis gives the apparent angle and the 1st to 99th percentiles give the spans. At 14, the projected centre errors fall from 4.59, 8.89 and 13.35 pixels to 3.54, 4.69 and 6.28. The exit angle error falls from 43.06° to 1.43°. The entry angle gets worse, from 2.09° to 3.43°. Its apparent width is 14.47 against 19.73 pixels. The middle stone is partly covered by its setting. Its overlap varies from 27% to 51% across thresholds.

## Stops, horns and guard

I fitted an affine camera to the fork and escape bearings and two screw seats. Back-projecting the two post centres in DTK 28, 31, 34, 36 and 46 gives a median midpoint direction of 1.224 radians and distance of 1.272 from the fork axis. The tail shares that direction. Pin spacing follows the modelled swing of ±0.13 radians, tail half-width 0.115 and post radius 0.303. The measured median post error falls from 3.89 to 1.38 pixels in these five photos.

I checked against [5 minutes 44 seconds](https://www.bilibili.com/video/BV1dUZ4B2EYr/?t=344) and [5 minutes 46 seconds](https://www.bilibili.com/video/BV1dUZ4B2EYr/?t=346) of another service. The four post errors have a median of 4.89 pixels, down from 6.81. Adding the balance seat as a fifth control gives 5.32, down from 7.44. The two frames show nearly the same pose. They cannot verify the full swing.

I compared the centre and both limits. The negative limit fits the visible guard and tail best. At that limit, four controls and intensity 110, the six tail centre errors have a median of 1.61 pixels, up from 0.80. The metal edges at columns 393 and 475 go from 1.18 to 3.26. With five controls the arm error changes from 1.69 to 1.43. The guard misses by 3.33 pixels with four controls and 1.15 with five. The horns meet the balance seat in projection. The manual picks suggest another 0.14 to 0.23 model units of reach.

I tested straight extensions in steps of 0.025. Even the first step intersects the roller pin at seven sampled poses per horn. At 0.20 the counts are 36 and 37. The published candidate keeps the original tips. Investigate the throat shape, the roller pin path, depth and phase together before extending the horns. The images leave the precise contact faces unresolved.

## Repeat the measurements

Run from the source root after the movement build. OLD points to the GLB in the revision 51 source package, DTK to the numbered photographs, and VIDEO to the 898 × 505 service frames. Supply a fresh destination for each SVG. Keep the camera and image inputs unchanged.

```sh
E=scripts/moonwatch/evidence
python3 "$E/train_shoulder.py" "$DTK" "$OLD" > shoulder.csv
python3 "$E/fork_projection.py" "$DTK/27.jpg" prior.svg "$OLD" "$OLD" > prior.csv
python3 "$E/fork_projection.py" "$DTK/27.jpg" frozen.svg "$OLD" > frozen.csv
python3 "$E/fork_projection.py" "$DTK/27.jpg" current.svg > current.csv
python3 "$E/pallet_stones.py" "$DTK/27.jpg" "$OLD" > stones.csv
python3 "$E/bank_registration.py" "$DTK" "$VIDEO" > posts.csv
python3 "$E/fork_service.py" "$VIDEO" "$OLD" > installed.csv
python3 "$E/horn_reach.py" > reach.csv
python3 "$E/regulator.py" > regulator.csv
python3 "$E/banking.py" > banking.csv
```

The guard check forces a mistimed crossing. The banking check forces overtravel at each end. Both must be blocked. Keep these controls alongside the 721 working poses and 521 evenly spaced fork angles. The shoulder study, fork study and the earlier [pivot and underside measurements](REVISION-51.md) test different parts of the reconstruction.
