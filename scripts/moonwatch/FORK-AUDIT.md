# Escape wheel and pallet fork · 017 and 018

See [the subsequent shoulder and waist changes](TRAIN-SECTIONS.md) for the latest detached fit. The measurements here describe the earlier fork.

Baseline GLB `82725851`. All distances below are model millimetres unless marked as image pixels. The detached fork test previously admitted **0 of 3,952 triangles**. Its old silhouette scores cannot establish the shape of this export.

## What the 3861 evidence supports

The offline copy of [DTK’s 3861 teardown](https://ameblo.jp/t-watch-blog/entry-12959707282.html) provides installed, loose and after-removal views from one service. I checked the original extracted images 041, 044 and 045 against the [archived annotations](PHOTO-INDEX-31.csv). The pinion overlaps the gold wheel in 041, the balance-side horns straddle a long thin projection in 044 and two adjacent jewel seats and banking pins remain exposed in 045.

| Component            | Recorded observations                                                                                                                                                                                                                                                                                                   | Interpretation and limits                                                                                                                                                                                                                                                                                                                   |
| -------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 017 · Co-axial wheel | [DTK 25](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/ff/39/j/o1080086415760513421.jpg) places a dark pinion over the gold teeth. [DTK 27](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/80/56/j/o1080074715760513427.jpg) resolves the loose assembly, long swept teeth and a smaller star. | The intermediate rim drives the pinion. The two stars turn together. The model assigns locking and direct impulse to the long teeth and indirect impulse to the shorter teeth. The hub and two pivot ends complete the modeled shaft. Exact tooth flanks, spacing between the stars and the method of fixing them to the staff remain open. |
| 018 · Pallet fork    | DTK 27 locates three jewels across an asymmetric web, paired horns, a pivot and a long tail. [DTK 28](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/69/80/j/o1080086415760513429.jpg) locates lower seats after removal.                                                                                   | The two outer jewels lock in turn. The middle jewel receives the indirect impulse. The horns flank the roller pin, the guard works with the safety roller and the tail travels between banking pins. The guard support, heel step and jewel backing depths are reconstructed. The exact underside and working facets remain unresolved.     |

The model already has both stars and all three pallet jewels. Its seven wheel ranges and seventeen fork ranges form two internally connected groups. Those ranges include construction solids such as the ends of one staff. Counting them as separate service parts would overstate the inventory. Neither group adds an explanatory marker. No specific omitted physical part was identified here. The evidence cannot certify a complete parts list.

At the earlier baseline, [the whole-movement check](evidence/well_supports.py) stopped on two components in `centerBridge` before testing the fork. After [#401](https://github.com/aclyx/alexleung.ca/pull/401) it reaches the fork and confirms all seventeen pieces are connected. [The focused test](evidence/test_fork.py) checks both the wheel and fork directly, independently of the bridge.

## Registration and silhouette

[The registration check](evidence/fork_registration.py) holds **both** escape and fork axes out of each affine camera fit on the [archived picks](evidence/well-registration.csv). The four controls are the centre, fourth, intermediate and balance axes. The seven-control fit adds three fixed screw seats. Misses in original pixels are sensitive to the plane of registration.

| DTK view | Escape, 4 controls | Escape, 7 controls | Fork, 4 controls | Fork, 7 controls |
| -------- | -----------------: | -----------------: | ---------------: | ---------------: |
| 23       |               6.06 |               4.05 |             7.54 |             3.85 |
| 25       |              14.45 |              10.35 |            13.40 |             7.45 |
| 28       |               9.10 |               3.32 |             9.63 |             2.68 |
| 31       |              10.54 |               4.76 |            12.65 |             5.81 |
| 46       |               8.37 |               6.78 |             1.44 |             0.86 |

For the [second service](https://www.bilibili.com/video/BV1dUZ4B2EYr/?t=344), the two frames at 344 and 346 seconds share a camera. Register the pivot pair and two seats, then repeat including the balance. Of three trial fork angles (−0.13, 0, +0.13 rad), −0.13 best matches the held-out guard, horns and arm edges. At this angle the guard misses by 0.67–3.63 px and the right and left horns by 5.05–7.38 and 8.63–9.87 px. Arm-edge vertical errors are 0.69–3.86 px. Horn picks against the dark seat are ambiguous. The left horn merits a clearer view before changing the slot around the roller pin.

[Detached](evidence/fork_projection.py) and [installed](evidence/fork_service.py) checks now include the whole fork. The moving web is below local zero. A whole-mesh height filter also loses the guard support batched with the staff. The detached fit uses only the staff and three stone tips. Its four-control RMS is 2.824 px. For each depth sign the projection requires all seven tagged features to contribute pixels to the largest connected component before filling holes. Depth shifts use the median stone top as their datum.

| Depth sign | Filled projection, px | Distal tail, px | Predicted tail end, px |
| ---------- | --------------------: | --------------: | ---------------------: |
| 0          |                17,321 |             923 |            774.59, 593 |
| −1         |                20,481 |           1,161 |            778.57, 594 |
| +1         |                20,570 |           1,162 |            772.21, 593 |

These **pre-trim** areas describe the **model alone** on the 1080 × 747 reference grid. The offline DTK 27 JPEG (044, SHA-256 `2985136a3364ed38aec0b7a23b4b38be27f67094202516ce101a2e97374efcea`) is 800 × 553. Scale only the pixel-centre controls and crops to that native grid. The four-point residual is 2.091 px. With a planar fit and grey threshold 195, whole-outline intersection over union is **0.6466**, distal tail overlap **0.2106**. The predicted end (573.77, 439) misses the observed (567.50, 429) by **11.80 px**. Across thresholds 175, 195 and 215 and all three depth settings, the ranges are 0.5869–0.6739 for the whole fork, 0.1554–0.3504 for the distal tail and 10.90–15.16 px for the end error. The tail is a genuine discrepancy in this projection. A second loose orientation would help separate outline and depth before changing the bank contacts.

### Free end beyond the banks

The revised cap ends at 1.389 from the staff along the tail axis, previously 1.475. Both straight banking faces continue past the working tangencies. The cap depth is an estimate constrained by those faces. The two pins, horns, jewels and motion are untouched.

Using the identical native fit at 195, the distal area drops from 511 to **447 px** against 449 observed. Distal overlap rises from 0.2106 to **0.2308** and whole-outline overlap from 0.6466 to **0.6500**. At (577.24, 435) the end is now 6 px too low and 9.74 px too far right. Its total miss falls only from 11.80 to 11.44 px. Across all nine combinations the whole outline improves each time, the distal overlap improves in six and the end error improves in seven. A depth sign of −1 gives a slightly worse distal overlap at all three thresholds. The new end errors span 10.08–15.00 px. Keep the lateral discrepancy open pending a second view.

[The holdout test](evidence/test_fork.py) also stretches the tip without moving the controls and rejects the resulting excess area. [Banking](evidence/banking.py) checks 721 live poses and 521 uniformly spaced angles. At either end the working gap remains 0.00109–0.00110 and the opposite gap exceeds 0.330. Both 2.5% overtravels foul a pin as intended.

The archived [pinion and long-tooth picks](evidence/pinion_profile.py) give apparent major radii of 42.91 and 142.27 px, a ratio of 0.302 against 0.314 before the [paired train fit](TRAIN-MESH.md) and 0.302 after. Leave-one-out RMS errors are 1.61 and 6.39 px. Different heights, obliquity and the choice of visible tips limit this comparison. Thirteen picks do not prove a factory leaf count.

## Exported stack and motion

From the plate toward the back, the measured working ranges are as follows.

| Surface       | Tips | Maximum vertex radius |   Axial interval |
| ------------- | ---: | --------------------: | ---------------: |
| Long star     |    8 |               1.85720 | −0.449 to −0.366 |
| Short star    |    8 |               1.17917 | −0.348 to −0.271 |
| Driven pinion |   13 |               0.56142 | −0.249 to −0.160 |

Pairing the flat tip corners excludes the asymmetric bevel. All eight short points lead by 6.18°. The [earlier mounted estimates](REVISION-66.md) span 5.69–6.53° while the loose estimate is 7.25°. Each outer jewel overlaps the long star axially by 0.074. The middle jewel overlaps the short star by 0.077. These overlaps make engagement possible. The polished journals on both staffs overlap the mainplate jewel sleeves by 0.169 and the escape bridge sleeves by 0.032. In the exported rest pose their closest sleeve surfaces are 0.01695–0.01789 away. This checks that both pivots reach their bearings. It does not establish the real seating depth, backing or axial play.

[The clearance check](evidence/fork_clearance.py) covers all twelve pairings of three wheel regions against the three jewels and remaining fork. It tests 721 cycle and 2,202 release samples, or 2,031 distinct wheel/fork poses. Outer lock minima are about 0.00000022, a numerical margin at mesh precision. The short-to-middle minimum is 0.006170. Unrelated pairs stay at least 0.014 apart, closest between the long star and the middle jewel. Long teeth clear the fork body by 0.018. Lowering only the middle stone 0.100 forces a collision. Additional controls reject a 3° phase error, missing or duplicate tags and loss of any working feature from the camera.

[Banking](evidence/banking.py) gives minimum stop gaps of 0.001089 and 0.001100 with interference at 2.5% overtravel. [Draw](evidence/draw.py) checks both banks on every long tooth and detects jamming if recoil is omitted. The [roller check](evidence/regulator.py) measures a minimum direct-impulse gap of 0.009934 in 721 samples. Actual energy transfer, contact timing and endshake cannot be inferred from the prescribed poses.

### What each beat can drive

[The impulse probe](evidence/impulse.py) reads 1,101 viewer samples on each release, including the settled locks at either end. It uses the closest points on the exported solids. For a compressive contact to be plausible, a small wheel advance with the follower held must close the gap, and advancing the follower in its own direction must open it. The signs of the two moment arms test this condition. The probe then checks the distances under separate positive and negative angular increments. Feeding it the opposite beat must fail.

| Path                             | Closest gap | Near samples | Compatible | Longest interval in release progress |
| -------------------------------- | ----------: | -----------: | ---------: | -----------------------------------: |
| Long star to direct roller jewel |    0.009928 |          257 |        109 |                          0.502–0.590 |
| Short star to middle pallet      |    0.006170 |          574 |        302 |                          0.104–0.382 |

The 0.016 proximity threshold comes from the earlier roller test. A compatible interval also requires both locking stones and the idle impulse path to be clear, the roller pin between nearby horns and both moment arms away from zero. Other near samples fail one or more of those conditions. Even the compatible samples have positive gaps. This is a kinematic opportunity for impulse under a smaller running gap. It does not show contact under load, a factory impulse duration or a physical transfer of energy. The teardown constrains the two levels and the three stones, but cannot establish their dynamic phases.

## Replay

Use the assembly Python environment, Pillow, SciPy and the project Node version from the repository root.

```sh
python scripts/moonwatch/evidence/test_fork.py
python scripts/moonwatch/evidence/fork_registration.py
python scripts/moonwatch/evidence/fork_clearance.py
python scripts/moonwatch/evidence/regulator.py
python scripts/moonwatch/evidence/impulse.py
python scripts/moonwatch/evidence/banking.py
python scripts/moonwatch/evidence/lock.py
python scripts/moonwatch/evidence/lock.py --beats
python scripts/moonwatch/evidence/draw.py
```

With the native extracted JPEG, run `python scripts/moonwatch/evidence/fork_projection.py img-044.jpg fork.svg` to compare silhouettes at three grey thresholds and three depth signs.

## Horns and guard in DTK 27

The earlier tail study kept the original horns. Here the control is the metal web. On the 800 × 450 image, fit an affine projection to six edge sections around the two stone seats and central waist. Exclude all three jewels, staff, tail, horns and guard. Repeat at gray levels 175, 195 and 215, leaving one section out at a time. The full fit at 195 has section median errors of 0.52–2.57 px. [The exported profile check](evidence/fork_profile.py) freezes its linear part in the fork-to-escape frame. Translation cancels when taking differences.

Use the midline of the guard at columns 747–756 to orient the image. Find the farthest dark pixels in the two outer bands 9–26 px from this axis. Take their centers over the last pixel and repeat at five thresholds from 160 to 220. On the mesh, intersect each tip half a pixel behind its extremity. Measure the outside width five pixels behind their mean.

| Native pixels      |    Teardown | Previous | Revised |
| ------------------ | ----------: | -------: | ------: |
| Tip separation     | 36.35–37.58 |    19.69 |   37.85 |
| Outside width      | 40.85–44.10 |    27.44 |   41.47 |
| Guard beyond horns | 19.13–19.45 |    29.16 |   20.04 |

The flared cheeks keep the inner impulse faces. The guard is broader and shorter. The photograph still puts the tips farther along the fork and the exit jewel center about eight pixels from the projected center. Reflectance, tilt and unknown stone depths limit this fit. Neither the visible color boundary nor a tip pick fixes the working face.

[The extension check](evidence/horn_reach.py) keeps the throat fixed. Each horn clears the pin by 0.00620 model mm at closest approach over 721 poses. An extra 0.025 on either end strikes the pin in eight poses. [The regulator check](evidence/regulator.py) also forces the fork away from a bank when the roller notch is turned away. The guard still blocks the crossover. The simulation does not establish the timing of an actual shock.
