# Revision 53 · Screw slots and the intermediate bridge seat

[DTK’s 3861 service](https://ameblo.jp/t-watch-blog/entry-12959707282.html) shows the [balance installed](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/41/94/j/o1080086415760513406.jpg), the [train with the balance off](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/7f/30/j/o1080086415760513412.jpg) and the [detached pallet bridge with two loose screws](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/b2/7c/j/o1080060715760513417.jpg). These are different stages of one watch. A second watch is visible at [5:46](https://www.bilibili.com/video/BV1dUZ4B2EYr/?t=346), [5:48](https://www.bilibili.com/video/BV1dUZ4B2EYr/?t=348) and [5:54](https://www.bilibili.com/video/BV1dUZ4B2EYr/?t=354). Each frame supplies a different angle or illumination. The supplied uncased still shows the intermediate screw under the drive. The first screenshot is the earlier reconstruction.

## Visible cuts

Measure the median brightness along 47 parallel samples through the middle 62% of the head diameter. Search clockwise from image horizontal in 3° steps, then refine the direction with the greatest contrast across the cut. Direction repeats every 180°. Transfer the DTK 23 direction back to the model with the local derivative of the frozen rim projection. Render again and measure in the other direction. This is a check against the image used to set the angles. Tightening a screw can change its final orientation.

| Slot                           | DTK 23 | Previous | Revised |
| ------------------------------ | -----: | -------: | ------: |
| Intermediate bridge            | 175.0° |   126.7° |  175.7° |
| Pallet bridge beside the wheel |  70.9° |   134.9° |   70.8° |
| Pallet bridge at the rim       |  65.1° |   167.3° |   65.1° |
| Runner friction spring         | 117.5° |    84.7° |  117.6° |
| Train bridge rim               | 110.0° |   128.0° |  110.5° |
| Inner bridge screw             |  11.0° |   177.0° |   11.1° |
| Outer ledge                    |  40.6° |    65.9° |   40.5° |

The same two pallet slots are 5.2° apart in DTK 21 and 5.8° apart in DTK 23. Reflections change their apparent width. Report two troughs only if the crest clears both by over 12 grey levels and both minima are inside the search windows. The outer pallet cut in DTK 23 fails this test. In 21 the apparent separation is 14% and 16.5% of the two dark rim diameters. The model gives 12% in this render. Exact slot widths remain open.

Model the groove as two polished flats above a steel floor. Recess depth stays at 0.087 model units. Local coordinates on the floor follow the two walls, so the edge shadow rotates with the cut. The nominal clear width is 13.5% of head diameter on the pallet bridge and 12% on the other five. The bevel at either end slightly increases the finished width. Three sections on each head check the depth, walls and flats on the exported mesh. The silhouettes of the two loose screws still support a common head radius near 0.726. No head or wheel diameter changed.

## Where the screw lands

Fit a dark rim to 240 angular samples with a robust first and second harmonic. Fit a reflected similarity from the drive centre D, the coupling pivot P and the intermediate jewel I. Estimate D from 3,600 radial samples by the method in revision 42. The screw itself has no weight. At the middle colour threshold of 30, the average of the two installed estimates is (10.102, 6.466). Independently use twelve controls on the stripped plate, seven bearings and the other five screw seats. The coordinate medians in DTK 34, 36 and 46 give (10.242, 6.588). The midpoint of those two estimates rounds to (10.17, 6.53). This compromise moves the head, shank, shoulder, bridge steps and mainplate holes together. The depth of the shank and the step below the head remain estimates.

| Position check                                      | Previous error, px | Revised error, px |
| --------------------------------------------------- | -----------------: | ----------------: |
| DTK 23, fitted rim of screw and three near controls |               6.01 |              3.99 |
| DTK 23, earlier hand pick and entire plate rim      |              31.24 |             29.61 |
| DTK 23, six shafts                                  |               8.37 |             10.46 |
| DTK 25, six shafts                                  |              10.61 |             12.45 |
| DTK 34, empty plate hole                            |               3.59 |              5.78 |
| DTK 36, empty plate hole                            |               4.07 |              4.96 |
| DTK 46, empty plate hole                            |               3.99 |              1.80 |
| DTK 45, opposite face                               |              13.42 |             12.60 |
| Supplied uncased watch, D P I                       |               4.07 |              2.71 |
| Second service, 346 seconds, D P I                  |              19.68 |             16.94 |
| Second service, 348 seconds, D P I                  |              13.20 |             10.81 |
| Second service, 354 seconds, D P I                  |              13.40 |             10.88 |

The fixed rim comparison retains (428, 748). The fitted shadow centre in the same photo is (425.73, 750.14). Lighting, perspective and the heights of the controls affect both measurements. Two of the three training holes get worse. The held-out cases improve but still disagree. The camera fitted to the other sixteen features misses the marked screw by 9.42 px. The modelled shadow spans 57 px against 52.5 in DTK 23. The pallet screw shadows span 47 and 50 px against 44 and 46. The fit changes with the camera. Use the loose parts and a second oblique view to separate the physical head, countersink and cast shadow.

## Repeat the measurements

From the checkout after building the movement, supply the numbered original DTK files, the second service frames and the review directory. Source digests are checked before use. Keep both raw render sets, train tables and rim-camera.json. The slots and screw registration tables are regenerated in the review directory.

```sh
python scripts/moonwatch/evidence/screw_study.py "$DTK" "$SERVICE" "$REVIEW"
python scripts/moonwatch/evidence/upper_support.py "$DTK" "$SERVICE" "$REVIEW/reference.png"
python scripts/moonwatch/evidence/well_registration.py public/assets/moonwatch/movement.glb
node scripts/moonwatch/verify.mjs
```

The two-control study retains the earlier screw, revision 42 proposal and current fixing in separate columns. Check the 104 registration rows, including eight-control fits, all two-point omissions and four drive thresholds. Repeated fits share images. Treat the 34 slot observations as optical measurements. The model’s assembly checks establish internal clearance at the tested poses. They cannot establish factory dimensions.
