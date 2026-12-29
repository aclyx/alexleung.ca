# 011 · Checking both sides of the mainspring

[DTK 32](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/83/5a/j/o1080060715760513631.jpg) shows the closed barrel. The small leaf on the cover belongs to the hour drive. A [second 3861 service at 2:30–35](https://www.bilibili.com/video/BV1dUZ4B2EYr/?t=150) shows twelve bright ridges on either side of an open drum. [Revision 27](REVISION-27.md) records an inner-to-outer **diameter** ratio of 0.7286–0.7340 from four frames. These are archived readings from one service. The original frames were unavailable for new edge picks.

The former test measured a single radius from the spring terminal inward. Its ratio of 0.7315 concealed a different spacing on the opposite side. The twelfth turn there was already bending away from the wall. Narrowing the free bend from 3.25 to 2.25 turns leaves the twelve outer ridges packed on both sides at the reference diameter. It changes neither the number of turns nor the winding ratio.

## What the rendered strip shows

At the model's zero reserve, draw a line through the outer terminal and arbor center. Count inward from the outermost ridge on each side. Add the two radii at each rank and compare the twelfth diameter with the first. The [offline check](evidence/coil_ridges.py) intersects the actual straight segments between Float32 stations. All dimensions are model mm.

| Measurement                        | Earlier bend | Revised bend |
| ---------------------------------- | -----------: | -----------: |
| First diameter, strip centerline   |       9.9760 |       9.9760 |
| Twelfth diameter                   |       7.1860 |       7.2798 |
| Twelfth / first                    |      0.72033 |      0.72973 |
| Last interval on the terminal side |      0.12257 |      0.12257 |
| Last interval on the far side      |      0.21582 |      0.12198 |

The test also runs the earlier bend as a negative control. Sample 180 diameters one degree apart at 201 levels from empty to full. The highest old ratio is 0.72033 at the centerline. Tracking the inner or outer strip edge consistently gives maxima of 0.71812 or 0.72249. Even changing the reserve and orientation in that sweep misses the archived range.

The revised centerline ratio spans 0.72916–0.72980 from the terminal through 36° clockwise at zero reserve. The 2.25-turn choice keeps all eleven intervals on both sides at the 0.1225 pitch over this sector, allowing 0.003 for chord sag. Diameters farther around the drum can include the free bend. The film does not give a calibrated azimuth or reserve. Shading can move the apparent edge and bright ridges need not mark the strip center. This comparison constrains one visible portion of the winding. The exact bend, strip thickness, hook design and force law remain uncertain.

## Mechanical checks

The solver still targets 55.5 × 2π in length. The revised polygonal centerline measures 348.606–348.665 over the 201 levels. The largest difference between the two shapes at equal reserve is 0.00092. Both eyes and the first eight segments at each end retain identical coordinates. The spring still has 14.5 turns at zero reserve and winds another 300/43 turns. The [strip check](evidence/ribbon.py) compares the default 36-hour GLB with the running function. The minimum sampled radial gap between turns is 0.03928. Minimum gaps to the wall, arbor, dial-side cover and ratchet-side floor are 0.00132, 0.00200, 0.03400 and 0.01700.

From the repository root use the rebuilt model. The final two scripts test the hooks during winding and rundown and their illustrative release during separation.

```sh
yarn moonwatch:build
python scripts/moonwatch/evidence/coil_ridges.py
python scripts/moonwatch/evidence/ribbon.py
python scripts/moonwatch/evidence/anchors.py
python scripts/moonwatch/evidence/end_lift.py
```
