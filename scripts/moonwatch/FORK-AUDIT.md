# Escape wheel and pallet fork · 017 and 018

The first measurements describe an earlier fork. See [the web and waist study](TRAIN-SECTIONS.md), [the seats and horn roots](#seats-and-horn-roots) and [the open fork and roller pin](#the-open-fork-and-roller-pin) for subsequent changes.

Baseline GLB `82725851`. All distances below are model millimetres unless marked as image pixels. The detached fork test previously admitted **0 of 3,952 triangles**. Its old silhouette scores cannot establish the shape of this export.

## What the 3861 evidence supports

The offline copy of [DTK’s 3861 teardown](https://ameblo.jp/t-watch-blog/entry-12959707282.html) provides installed, loose and after-removal views from one service. I checked the original extracted images 041, 044 and 045 against the [archived annotations](PHOTO-INDEX-31.csv). The pinion overlaps the gold wheel in 041, the balance-side horns straddle a long thin projection in 044 and two adjacent jewel seats and banking pins remain exposed in 045.

| Component            | Recorded observations                                                                                                                                                                                                                                                                                                   | Interpretation and limits                                                                                                                                                                                                                                                                                                                   |
| -------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 017 · Co-axial wheel | [DTK 25](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/ff/39/j/o1080086415760513421.jpg) places a dark pinion over the gold teeth. [DTK 27](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/80/56/j/o1080074715760513427.jpg) resolves the loose assembly, long swept teeth and a smaller star. | The intermediate rim drives the pinion. The two stars turn together. The model assigns locking and direct impulse to the long teeth and indirect impulse to the shorter teeth. The hub and two pivot ends complete the modeled shaft. Exact tooth flanks, spacing between the stars and the method of fixing them to the staff remain open. |
| 018 · Pallet fork    | DTK 27 locates three jewels across an asymmetric web, paired horns, a pivot and a long tail. [DTK 28](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/69/80/j/o1080086415760513429.jpg) locates lower seats after removal.                                                                                   | The two outer jewels lock in turn. The middle jewel receives the indirect impulse. The horns flank the roller pin, the guard works with the safety roller and the tail travels between banking pins. The guard support, heel step and jewel backing depths are reconstructed. The exact underside and working facets remain unresolved.     |

The model already has both stars and all three pallet jewels. The earlier seven wheel ranges and seventeen fork ranges formed two internally connected groups. Those ranges include construction solids such as the ends of one staff. Counting them as separate service parts would overstate the inventory. Neither group adds an explanatory marker. No specific omitted physical part was identified here. The evidence cannot certify a complete parts list.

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

## Horns and guard in DTK 27 · first fit

The earlier tail study kept the original horns. Here the control is the metal web. On the 800 × 553 image, fit an affine projection to six edge sections around the two stone seats and central waist. Exclude all three jewels, staff, tail, horns and guard. Repeat at gray levels 175, 195 and 215, leaving one section out at a time. The full fit at 195 has section median errors of 0.52–2.57 px. [The exported profile check](evidence/fork_profile.py) freezes its linear part in the fork-to-escape frame. Translation cancels when taking differences.

Use the midline of the guard at columns 747–756 to orient the image. Find the farthest dark pixels in the two outer bands 9–26 px from this axis. Take their centers over the last pixel and repeat at five thresholds from 160 to 220. On the mesh, intersect each tip half a pixel behind its extremity. Measure the outside width five pixels behind their mean.

| Native pixels      |    Teardown | Previous | Revised |
| ------------------ | ----------: | -------: | ------: |
| Tip separation     | 36.35–37.58 |    19.69 |   37.85 |
| Outside width      | 40.85–44.10 |    27.44 |   41.47 |
| Guard beyond horns | 19.13–19.45 |    29.16 |   20.04 |

The flared cheeks keep the inner impulse faces. The guard is broader and shorter. The photograph still puts the tips farther along the fork and the exit jewel center about eight pixels from the projected center. Reflectance, tilt and unknown stone depths limit this fit. Neither the visible color boundary nor a tip pick fixes the working face.

[The extension check](evidence/horn_reach.py) keeps the throat fixed. Each horn clears the pin by 0.00620 model mm at closest approach over 721 poses. An extra 0.025 on either end strikes the pin in eight poses. [The regulator check](evidence/regulator.py) also forces the fork away from a bank when the roller notch is turned away. The guard still blocks the crossover. The simulation does not establish the timing of an actual shock.

## Seats and horn roots

The first horn fit at `357bfee` left three intersecting bars between the heel and the cheeks. DTK 27 shows a continuous, asymmetric shoulder. Its span 35 pixels behind the guard tip is about 43.8 px. To measure that section, use gray 195 and the guard midline above. For each outline measure back from its own tip along the midline. This isolates the local shape from the absolute placement of the guard. Retain the earlier web projection throughout.

| Native pixels       |      DTK 27 | First fit | Revised |
| ------------------- | ----------: | --------: | ------: |
| Shoulder span       |        43.8 |      33.5 |    42.6 |
| Horn tip separation | 36.35–37.58 |     37.85 |   36.84 |
| Outside width       | 40.85–44.10 |     41.47 |   43.37 |
| Guard beyond horns  | 19.13–19.45 |     20.04 |   19.41 |

The revised web curves farther around the exit setting. The staff passes through a bore with a smaller rim above the web. The photograph gives a rough diameter of 21 px, with an uncertain boundary in shadow. The tail widens before stepping down to the same straight banking lands. At 0.95 from the staff the width changes from 0.286 to 0.354. Three registrations of the same image at gray 195 suggest 0.374–0.392 in model units. Their centerlines disagree. The flare is constrained by the inactive pin at each bank. Aligning the end independently puts the positive edge at 0.166 at station 0.75, close to the revised 0.169.

The earlier solid web occupied 91%, 63% and 86% of the projected entry, middle and exit jewel footprints where their heights overlapped. These are planar area fractions. The revised web and stepped heel have channels around the actual exported jewel walls, including their bevels. The 15 remaining fork ranges include the same three jewels. No service part has been added or removed. The seat depths, stepped joint, far side of the pivot and guard attachment remain inferred.

[The seat and shoulder check](evidence/fork_seats.py) screens every pair of fork ranges with common thickness. The largest projected intersection is below 0.000000011 mm². Each stone shares at least 0.77 mm of boundary with its slot, and the exit also shares 0.64 mm with the lower heel. Moving any jewel sideways by 0.020 fouls its seat. Seven sections check both sides of the lower shoulder, including the bend away from the roller.

In the fixed web projection the guard end still misses by about 10 px and the center of the exit jewel color by about 8 px. The roller pin limits horn reach. At `31f2820` the cheeks cleared it by 0.006198. An extra 0.025 on either end strikes it in 13 of 721 samples. The locking facets and motion are unchanged. In the [clearance sweep](evidence/fork_clearance.py), translating only the exit jewel by (0.12899836, 0.02015871) in the fork-to-escape frame would center the projected color. Applying that offset before each fork rotation fouls the long star in 626 of 2,031 poses. A quarter of that shift still fouls it in 190.

At gray 195 the whole-outline intersection over union in the frozen web fit rises from 0.7887 to 0.7937 for a flat projection and from 0.8242 to 0.8661 for depth sign −1. Registering on the staff and three jewels instead lowers the flat score from 0.6755 to 0.6629. The distal mask covers 476 px in that registration, with 411–481 px observed across thresholds. A second loose orientation is still needed to resolve tilt, backing heights and the absolute positions of the extremities.

```sh
python scripts/moonwatch/evidence/fork_profile.py
python scripts/moonwatch/evidence/fork_seats.py
python scripts/moonwatch/evidence/horn_reach.py
python scripts/moonwatch/evidence/train_sections.py
```

### Draw and the rotated export

The [draw check](evidence/draw.py) failed at `357bfee` and on the revised fork. The calculated equal-phase bank was 0.129972792034 rad against a live dwell of 0.12997278. Before the rigid −5° rotation in `8884339`, the same calculation on the exported contacts gave 0.129972778242 rad. Rotating those earlier vertices about the balance and comparing nearest vertices both ways gives a maximum difference of 0.000000106 mm across both stars and three jewels. Float32 positions and separate triangulations explain the scale of the difference. All five sets of vertices match exactly between `357bfee` and this revision.

The shift in the recovered bank, 0.00000001379 rad, exceeds the former 0.000000010 rad fit limit. Allow one Float32 angular step at this bank, 0.00000001490 rad, for the recovered value. The viewer still uses double precision. Test its motion directly for drift below 0.000000000001 rad through each dwell and a difference below 0.000000010 rad in the two seated wheel phases. The measured difference is 0.00000000124 rad. The gap, recoil, draw and forced advance checks still use the exported solids, the live poses and their original limits on all eight teeth.

## The open fork and roller pin

The steel horns form the U. The gold guard runs on another level between them. At `31f2820` the tips had plausible spacing but the steel curved into the opening. The projected guard hid the throat. The revision carries two straight inside edges back to a rounded root and gives the ends short slopes. The working passage is wider, the gold bar is slightly slimmer and its tip still reaches 2.36027 from the fork axis. The pivots, motion, bank faces and pallet jewels are unchanged.

### What the images constrain

Use DTK 27 (img-044.jpg, 800 × 553) and the same web projection as above. Rotate the image into the guard frame and line up the end of the gold bar for this local comparison. That adjustment of approximately 8.9 px horizontally and 5.2 px vertically removes the absolute guard error from the comparison. It cannot validate the position of the whole part.

| Native px                      |      DTK 27 | At 31f2820 | Revised |
| ------------------------------ | ----------: | ---------: | ------: |
| Tip separation                 | 36.35–37.58 |      36.84 |   37.55 |
| Outside span 5 px behind tips  | 40.85–44.10 |      43.37 |   42.36 |
| Guard lead over mean tip       | 19.13–19.45 |      19.41 |   19.45 |
| Inside span 29 px back         |    about 18 |      11.92 |   17.00 |
| Guard width there              |    about 12 |      13.32 |   11.84 |
| Clear length on the upper side |   34.0–35.7 |      24.67 |   35.36 |
| Stagger of the ends            |   0.25–0.55 |       4.51 |    4.22 |

For the upper gap, fit a line through the midpoints of the dark strip at x = 747–755 and find the tip along that line. At gray 195 the tip is near (761.75, 338.39) and the outward direction is (0.9941, −0.1088). Repeat at 160 and 175. Bilinearly sample a parallel line 7 px above the axis every 0.05 px. Take the last bright sample going back from the end. At 215 the line merges with the guard. On the lower side even gray 195 merges the walls at some stations. A line 6.2 px below the axis stays bright to 34–35 px at 160–175 but only 23 px at 195. The model gives 37.07 px at 7 px below. These are sensitivity checks on one blurred photo. The affine fit itself staggers the tips. Absolute placement and the lower edge are still uncertain.

Using the archived [installed picks](evidence/fork_service.py) from the second service at 344 and 346 seconds with four and five controls, the −0.13 rad pose gives a right horn error of 4.31–6.25 px, previously 3.73–5.62. The left changes from 3.92–5.24 to 3.84–5.24 and the guard stays within 3.74–4.80. These are projections against existing annotations. The source frames were unavailable for new pixel measurements. The installed right endpoint is a slightly worse fit.

### Why the pin changed with the U

DTK 22 (img-038.jpg, 800 × 450) shows an elongated red feature and a separate round red feature on the loose balance. The [pin measurement](evidence/pin_reference.py) uses nine sections of the elongated feature. Across five axis angles the two dark lines are 6.15–6.20 px apart, while the outer gradients span 8.55–8.60 px. Gray thresholds 80–125 give 7.6–9.5 px. Moving the origin by half a pixel expands the range to 7.6–10.2. Under the balance rim fit the old 0.18172 width projects to 6.24–6.39 px and the revised 0.25016 to 8.59–8.80. Tilt across the modeled height can add about one pixel before beveling. The outer silhouette supports the broader trial. These data cannot identify the working face.

Keeping the narrow pin in the wider fork leaves 0.04534–0.04560 gaps at samples 353 and 713, outside the 0.016 impulse limit. Putting the wider pin in the earlier throat intersects both horns. An elliptical end keeps the pin reach at 1.02089 (previously 1.02093). The fitted pair gives 0.01150–0.01191 at these two samples and a minimum of 0.00658 through the stroke. The long star clears the pin by 0.03126 and the guard clears the safety roller by 0.07740. A forced crossover away from the notch is blocked. Extending either horn by 0.025 causes interference in 13 left and 11 right samples out of 721. These are model checks, with no inference about real forces or timing.

Run these offline from the repo root. The profile check also rejects an obstruction in either side of the slot that leaves all four outer measurements intact. Supplying the earlier GLB with `--model` should fail.

```sh
python scripts/moonwatch/evidence/pin_reference.py /path/to/img-038.jpg
python scripts/moonwatch/evidence/fork_profile.py
python scripts/moonwatch/evidence/fork_seats.py
python scripts/moonwatch/evidence/regulator.py
python scripts/moonwatch/evidence/horn_reach.py
python scripts/moonwatch/evidence/impulse.py
```

## The curved neck and the two installed stops

DTK 27 shows the long arm narrowing as it sweeps away from the pivot. In this fit, bend both sides of 018 in the same direction and carry the thinner neck back to the two original straight lands. Leave 019, the guard, horns, jewels and motion unchanged. No new physical part is needed.

With the shaft and three tips as camera controls, [test_fork.py](evidence/test_fork.py) measures both edges at eight levels on the loose arm. Take the connected fork at gray 195 in the 800 × 553 JPEG, rows 382 to 403 at intervals of 3 px. The measurement is independent of the registration. It informed the contour. Mean absolute error over the sixteen points drops from 5.56 to 3.00 native px. The left edge still misses by 5.25 on average, the right by 0.75. Distorting the middle of the neck fails with the controls and terminal cap unchanged. [Seven transverse sections](evidence/train_sections.py) include both straight contact lands.

Planar intersection over union rises from 0.648 to 0.770 over rows 382–404 left of column 620, from 0.233 to 0.257 in the distal region and from 0.663 to 0.677 for the whole fork. Repeating the neck comparison with the two depth signs gives 0.553 → 0.634 and 0.789 → 0.896. The terminal cap still misses by 9.69–14.97 px at thresholds 175–215. Its planar error changes from 11.09 to 11.24 px at gray 195, within raster rounding. The large local miss at the opposite guard in this projection also persists. A planar fit cannot resolve the depth of that separate level.

A more pronounced bend gave 0.919 in the neck region but left less than 0.300 model mm to the open bank. Turning the whole tail by −0.14 rad brings the loose planar endpoint within about 3.4 px but strikes a pin even at neutral. Moving the pins with the arm preserves relative banking at the expense of installed alignment. Fit the fork and escape axes and two screw seats, then repeat including the balance. Use the archived pin center picks on DTK 28, 31, 34, 36 and 46 without including them in these fits. The mean errors for the two pins rise from 1.49 and 1.39 to 7.01 and 6.61 px respectively on the 1080 px reference grid. These are repeated observations from one teardown.

[Banking](evidence/banking.py) still checks all 721 live poses, 521 uniform angles and both directions of overtravel. Minimum model gaps are 0.001140 and 0.001118. Opposite-bank gaps are 0.30757 and 0.33255. The changed silver web clears the escape assembly by 0.01800 and the roller assembly by 0.05984 over the live poses. These checks constrain the reconstruction. A second loose orientation would help resolve the end independently.

## Can the guard reach farther with this stack?

Keep the guard, banking tail, pivots and motion unchanged. Extending the guard to match its installed position fouls the safety roller. A smaller extension increases the error relative to the horn tips in the loose view. The endpoints still need a better registration.

[The depth check](evidence/fork_depth.py) uses the exported heights of the controls as well as the full contact meshes. It fits a weak perspective camera with one scale, rigid rotation and image translation. Start with both possible depth directions of the planar fit. Neither the guard, the horns, the tail nor the two stops sets the camera. Angles below are trial poses, not observed bank angles.

### Installed ends and the safety roller

In DTK 25 (offline 041, 800 × 640), the balance is off and the fork is in place. On the dark lower setting, find the highest bright pixel row of the guard at columns 457–461. Between the stops find the lowest dark row of the tail at columns 447–452. Take the mean column of the qualifying pixels in each row. At gray thresholds 130 and 110 the ends are (460, 466) and (450.5, 552). Repeating at 115/100 and 145/130 moves either row by at most one pixel. Shadow near the tail and the blurred horn edges limit the reading.

Fit the two exposed arbor ends and both empty screw seats. That camera has only 0.38 px control RMS but misses the lower balance jewel by **23.86 px**. Adding this fifth, deeper control gives 1.98 px RMS. At +0.13 rad the two ends miss by 4.02 and 2.91 px. At neutral they miss by 6.33 and 4.24 px, at −0.13 by 13.15 and 8.25 px. The test moves each control coordinate by ±1 px and requires the two errors at +0.13 to stay below 6 and 4 px respectively. Moving each end 0.30 model mm toward the staff independently fails its bound.

For the [second service](https://www.bilibili.com/video/BV1dUZ4B2EYr/?t=344) use the archived annotations at 898 × 505. The original video frames were unavailable for new measurements. Both frames favor −0.13 rad using the combined errors of the guard and horns. They come from one service. For each camera, project the guard error onto the bar axis to estimate a trial extension. This leaves a transverse residual. The ranges perturb only the controls, with the end picks and pose held fixed.

| View   | Guard miss, px | Extension, model mm | ±1 px trials, model mm | Samples hitting the safety roller out of 721 |
| ------ | -------------: | ------------------: | ---------------------: | -------------------------------------------: |
| DTK 25 |           4.02 |              0.1455 |          0.1069–0.1838 |                                          626 |
| 344 s  |           8.03 |              0.1807 |          0.1629–0.1984 |                                          649 |
| 346 s  |           6.28 |              0.1479 |          0.1299–0.1659 |                                          628 |

The trial moves the rounded end, preserving the near end, support, width and height. The original minimum gap to the safety roller is **0.077403** model mm. Adding 0.090 leaves 0.005087, while 0.100 already intersects in 610 poses. In the independent web projection of DTK 27, 0.090 would increase guard lead over the two horns from 19.45 to 24.48 px against an observed 19.13–19.45. Lengthening the bar alone takes the loose profile farther from the observed lead. The collision screen applies to the existing model and prescribed poses.

### Detached staff and banking tail

Fit the three jewel tips on the caseback flats and try two interpretations of the pivot in DTK 27 (offline 044, 800 × 553). The archived eye center at web height gives two fits near 44.5° tilt and 2.2 px RMS. Their projected upper pivots miss the small dark dot at (625, 356) by 82–90 px. The guard misses by 14–39 px and the tail by 12–15 px. Treating that dot as the upper pivot instead yields about 12.1° and 2.38 px RMS, but the guard misses by 23 px and the tail by 37 px. These trials use the outermost column of the guard and row of the tail at gray 195. The identity of the dot, the visible jewel facets, the staff length and the true inclination remain uncertain.

On DTK 28, 31, 34, 36 and 46 use the exposed lower bearings in place of the two arbor ends. Fit with and without the balance. Comparing the top centers of the two posts to the archived dark circles gives mean errors of 2.59 and 1.66 px on the 1080 px grid. Turning both posts with the tail by −0.14 rad raises these to 7.98 and 7.62 px. The circles may include the bases. Their exact heights remain unresolved.

Run the diagnostic from the repo root. Omit the directory to use the archived picks alone. The photos are optional and the trial meshes stay in memory.

```sh
python scripts/moonwatch/evidence/fork_depth.py /directory/with/offline/jpegs
python scripts/moonwatch/evidence/fork_profile.py
python scripts/moonwatch/evidence/banking.py
python scripts/moonwatch/evidence/regulator.py
```
