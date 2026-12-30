# Centre wheel, cannon and hand seats

**The revised centre stack now accommodates the long cannon profile on page 7.** The end-centre fit at the unchanged gear diameter adds 1.350 model mm toward the crystal to 058, 060 and the hand end of 026. Their three sockets move together. The tooth planes, arbor, register hands, dial, barrel mesh and playback stay in place. This is an inferred installed height. The separate loose runner in DTK 19 favours a shorter staff.

Compare the original audit baseline `74bd398`, the [#453 review](https://github.com/aclyx/alexleung.ca/pull/453) export at `deaa038` and the current export. #453 corrected diameters, shoulder proportions and both hour receivers while retaining the earlier length. All dimensions below are model mm unless marked otherwise. Positive Z points to the caseback.

## Recovering the axial dimension

Use the 1080 px audit copies of [DTK 5](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/f3/ad/j/o1080060715760513231.jpg) and [DTK 33](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/db/d3/j/o1080060715760513632.jpg) from pages 7 and 9. The audit JPEGs differ from the archived originals and earlier 800 px print. The views show the same service. The independent [03:04 frame](https://www.bilibili.com/video/BV1dUZ4B2EYr/?t=184) shows 060 in place and hides the cannon bands.

Fit the centre line of 058 between image columns 101 and 339. Across grey cutoffs 154, 184 and 210 the axis slopes 4.21–4.23° and the transverse tooth span is 183–185 px. Use the opening centre at the wide end and correct the lip extremity by its projected radius. At grey 184 the measured axis coordinates are 396.70 and 82.45 px. The dark opening suggests a side tilt of 11.55° if circular. Adding 9.08 px to the lip extremity gives 305.16 px of projected axial span. Scale by 2.21349 / 184.05 and divide by the cosine of the tilt.

This gives **3.746** at the median cutoff and 3.732–3.764 across the three. Testing 8–16° with an orthographic camera and a pinhole 100 model mm from the opening gives 3.726–3.815. These are sensitivity cases. The internal walls can obscure the opening and the true focal length, distortion and leaf count are uncertain.

The measured **silhouette** aspect of 1.847–1.856 includes the two projected end radii. Multiplying that by the tooth diameter as if it were the axial span gives over 4.08. The end-centre calculation above avoids counting the rim twice. At the old hand levels even zero end clearance allowed only 2.421 from the pocket floor to the minute roof. Shrinking the gear to fit would lose mesh at the 3.872 centre distance. The [profile test](evidence/center_profile.py) and [joint test](evidence/stack_height.py) instead hold the tooth faces fixed and test the taller installation.

| Observable                                |               DTK 5 |             74bd398 |                #453 |           Joint fit |
| ----------------------------------------- | ------------------: | ------------------: | ------------------: | ------------------: |
| End-centre length at model scale          |               3.746 |               2.396 |               2.396 |               3.746 |
| Side aspect                               |                   — |               1.082 |               1.082 |               1.692 |
| Projection upper bound                    |                   — |               1.342 |               1.342 |               1.892 |
| Lip / tips                                |               0.493 |               0.483 |               0.483 |               0.483 |
| Forward band / tips                       |               0.593 |               0.558 |               0.587 |               0.587 |
| Waist / tips                              |               0.524 |               0.447 |               0.522 |               0.522 |
| Rear band / tips                          |               0.600 |               0.562 |               0.595 |               0.595 |
| Toothed opening / tips                    |               0.429 |               0.430 |               0.430 |               0.430 |
| Shoulder fractions from lip to tooth base | 0.118, 0.506, 0.765 | 0.172, 0.482, 0.731 | 0.116, 0.513, 0.764 | 0.118, 0.506, 0.765 |
| Mean silhouette IoU at 8°                 |                   — |               0.620 |               0.636 |               0.934 |
| Mean silhouette IoU at 11.55°             |                   — |               0.639 |               0.652 |               0.955 |
| Mean silhouette IoU at 16°                |                   — |               0.647 |               0.657 |               0.964 |

Use half-height crossings for the shoulders and the outer wall midpoints to locate the tooth base. The three diameter ratios retain the 0.00449 RMS error from #453, down from 0.05313. The three shoulder residuals fall from 0.03919 via 0.00425 to 0.00003 RMS. These fractions set the model and cannot validate it independently. Project the actual triangles at 12 rolls across one 30° pitch at each tilt with the opening fixed, tooth span calibrated and no axial stretch. All 36 matched silhouette comparisons improve. The loose-part camera still uses the fitting image.

## Held-out tests and counterevidence

**060 on the same bench.** Fit its tooth envelope separately as a tilted finite cylinder. At grey 195 the fitted rim centre is near (695, 292). Hold out the pipe opening near (693, 205), midway between its edges around y = 149 and 261. With the model's 0.160 tooth thickness the axial scale is 28.15 px per model mm. The observed offset is 86.93 px. The old 1.508 reach from tooth midplane predicts 42.45 px and the revised 2.858 predicts 80.46 px. Varying threshold 176–210, thickness 0.08–0.24 and opening centre by ±3 px gives an apparent reach of 2.884–3.289. **The pipe still reads slightly short.** A separate adjustment would change the hour socket level or its engagement. The apparent lower edge reflects the bright bore, and the bench perspective is unknown.

**Assembled dial.** Use the archived [Xbiao](https://www.youtube.com/watch?v=aXo58ITFG7c&t=85s) picks at 85, 86, 91, 96 and 101 s in [reverse_panda.py](evidence/reverse_panda.py), plus the two [.004 photographs](DIAL-FIT.md) measured in [minute_reach.py](evidence/minute_reach.py). The five video views are correlated. None set the 058 length. [cap_parallax.py](evidence/cap_parallax.py) solves the camera from the three register centres at radius 6.777 and holds out the centre hand button. Append a height column to the measured two-axis projection so its rows are perpendicular and equal in length. Both signs of tilt are possible. Report the smaller cap error independently at each height.

| Native image            | Apparent height above register caps | #453 error, px | Joint fit error, px |
| ----------------------- | ----------------------------------: | -------------: | ------------------: |
| Xbiao 85                |                               1.943 |           9.08 |                2.16 |
| Xbiao 86                |                               2.020 |           7.53 |                1.16 |
| Xbiao 91                |                               1.991 |           5.92 |                0.54 |
| Xbiao 96                |                               2.212 |          22.56 |                1.99 |
| Xbiao 101               |                               1.761 |           4.96 |                2.52 |
| Monochrome 04           |                               2.012 |           9.03 |                1.42 |
| Catalogue, nearly axial |                               0.542 |           2.24 |                3.45 |

Raising the cap from 0.748 to 2.098 above the register buttons lowers RMS from 11.47 to 1.76 px in the six oblique views. The catalogue gets worse. Its measured scale difference between axes is under 1%, so small errors dominate its tilt estimate. Perturbing each coordinate by ±2 px individually and taking the worst per oblique view gives 13.09 and 3.60 px RMS.

Refit on the same three pivots for each camera trial. Trace rays through two spherical sapphire surfaces of radius 200, vertices at Z −7.748 and −6.680, approximating the central glass out to radius 12. With refractive index 1.76 the orthographic RMS is 11.43 and 1.75 px. With the lens centred over the stack at distances 250 and 100 model mm along the viewing axis, the pairs are 11.13 / 1.87 and 10.75 / 2.58 px. Adding ±1% radial distortion at radius 15 in the closer view gives 10.73–10.77 / 2.56–2.61 px. This checks sensitivity to plausible optics. Neither lens calibration nor the apparent depth of a reflected button is known.

**026 fails the loose length test.** In [DTK 19](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/76/02/j/o1080060715760513400.jpg) on page 13, align the shaft along (428, 117) in the 1080 px image. Calibrate on the fine rim alone. Use strips beyond 56% of the rim radius to avoid the heart, solve tilt from both walls and hold out both shaft ends. Across grey cuts 150–210 and trial rim thicknesses 0.102, 0.25 and 0.35, the apparent rim-midplane to hand-tip reach is 7.154–7.278. The previous 7.166 lies inside it. The revised 8.516 projects **65–73 px too far**. Total staff length reads 8.264–8.413 against 8.473 then 9.823.

The earlier [staff-width study](TRAIN-SECTIONS.md) used both shaft ends for registration and could not expose this error. Retaining the old runner with the new sockets leaves over 1 mm of open space at 092. Matching total length by rim scale alone would require a radius around 3.46–3.52, consuming more than the 0.110 radial gap to the withdrawn coupling at 5.327 centre spacing. The [coupling geometry](REVISION-37.md) and the upper bearing stay fixed. No extra sleeve is assumed. The 058 profile, 060 opening and assembled dial favour the shared rise, while **the staff length remains unresolved**. Measure the loose rim and staff together with a scale and obtain an installed section through the rear pivot, rim, dial and hand seats. Check whether the upper train levels or assumed rim scale account for the conflict.

## Axial section and load path

**Loose 013.** Calibrate on the 80-tooth rim alone with the [earlier rim method](TRAIN-SECTIONS.md). At grey 185 the held-out tip reaches 236.40 px in the photograph and 237.17 in the GLB. In lanes 26–34 px either side of the axis the broad pinion reaches 62.29 versus 97.24 px. The excess stays between 34.78 and 35.48 px across three cutoffs. Keep the lower reach, 0.600 friction land and runner path. Lifting the toothed end to Z +0.850 loses the 0.210 barrel engagement. Dropping the web 0.866 hits bridge 004. The section checks replay both failures.

**Installed 059.** Around (283, 286) in the 891 × 501 frame, vary both coordinates by ±1 px, foreshortening from 0.90 to 0.98 and inner radius from 18 to 22 px at an outer radius of 31 px. The dominant intensity period from 6 to 24 is twelve in 72 trials and eleven in nine. This supports the [pinion study](EXTERIOR-AUDIT.md). It cannot count the hidden 058 leaves.

| Interface                    | Z or span                   | Radial or axial result                                                                                          |
| ---------------------------- | --------------------------- | --------------------------------------------------------------------------------------------------------------- |
| 013 in 058                   | −3.230 to −2.630            | Radius 0.3836 inside 0.384. Minimum chord allowance 0.000194.                                                   |
| 058 lip and 091              | −5.630 to −5.479 overlap    | Radius 0.535. Closest surface 0.00050. Roof at −5.637 clears the lip by 0.00700 axially.                        |
| 058 front band               | −5.235 to −3.940            | Radius 0.650. The 090 hub now surrounds the lip. Its through opening clears even the band by 0.01964.           |
| 058 waist                    | −3.940 to −3.074            | Radius 0.578. Running bore remains 0.384.                                                                       |
| 058 rear band                | −3.074 to tooth base −2.290 | Radius 0.658. The 0.680 passage through 060 clears it by at least 0.00893 including the polygonal gear opening. |
| 058 teeth and 001/007 pocket | −2.290 to −1.884            | Mouth radius 0.476. Closest skin gap 0.01491. Pocket floor at −1.866.                                           |
| 059 on the post of 007       | −2.510 to −2.140            | Overlap 0.370 and at least 0.01166 radial allowance. Moving the post 0.020 sideways strikes the wheel.          |
| 058 to 059                   | −2.290 to −2.183            | 12 to 36, flank gap 0.003490–0.004147.                                                                          |
| 059 to 060                   | −2.510 to −2.350            | 12 to 48, flank gap 0.002777–0.003238. Broad hour face remains 0.664 of the tip span.                           |
| 060 and 090                  | −5.288 to −5.210 overlap    | Seat radius 1.097. Minimum at rest 0.00050.                                                                     |
| 026 in 013 and 091           | −5.454 shoulder, −5.787 tip | Shoulder clears minute roof by 0.183. Only the 0.097 tip passes through the 0.127 eye.                          |
| 026 and 092                  | −5.787 to −5.722 overlap    | Overlap 0.065. Minimum at rest 0.00050.                                                                         |

The [centre checks](evidence/center_stack.py) probe the hour hand radially at the seated lip and again opposite the wider front band, with ±0.002 bracketing contact in each direction. The shortest gap at rest is now diagonal (0.09076). The comparison against `74bd398` rejects both old hour receivers. The comparison against #453 rejects extending either pipe alone into its previous hand. The old runner also fails to reach the revised sweep socket.

The 4,351 poses per mesh cover 12 hours of running, 12 hours of setting in each direction, short corrections, a selector reversal, release and two chronograph resets. The actual teeth stay clear. Forced rotation by ±6% of a pitch reaches a flank every 16th sample. Both gear pairs can transmit motion geometrically. During ordinary running the centre and cannon turn together. During setting 059 back-drives 058 with the centre stationary. Friction, slip, retention and hand phases are prescribed. No preload or torque is solved.

At 16 tooth phases, forcing 059 toward the plate by 0.049 clears 007 and 0.051 strikes it. Toward the dial, 0.059 clears and 0.061 makes the large wheel strike 060. Identifying an actual thrust bearing requires a side view of the post with 059 seated and the dial support in place. The grip and taper on 013, 058 wall thickness, washer at 060 and actual hand press depths still need direct measurements.

The [export verifier](verify.mjs) bounds every hand and glass triangle by its whole axial interval across 0.04-wide radial bins, including bent tips, inserts and bevels. These bounds hold through arbitrary rotations and reversals. The conservative glass clearances are 0.1952 sweep, 0.4153 minute and 0.8720 hour. Minimum inter-hand bounds remain 0.034 sweep to minute, 0.076 minute to hour and 0.345 sweep to hour. All three hands clear every register.

## Reproduce

Use the repository Node version and the Python assembly environment with SciPy, Shapely, Pillow and rtree. The first checks run offline. The last two use the original audit as a local input. Passing the #453 export as the positional model to either new check reproduces its failure.

```sh
e=scripts/moonwatch/evidence
for check in center_profile center_stack stack_height pinion_stack train_sections minute_leaves hour_face hands minute_reach; do
  python "$e/$check.py" || exit 1
done
python "$e/cap_parallax.py" --optics
yarn moonwatch:pack
yarn moonwatch:verify

work=$(mktemp -d)
git show 74bd398:public/assets/moonwatch/movement.glb > "$work/audit.glb"
git show deaa038:public/assets/moonwatch/movement.glb > "$work/pr453.glb"
pdfimages -j "$AUDIT" "$work/ref"
python "$e/center_profile.py" --before "$work/audit.glb" \
  --dtk5 "$work/ref-016.jpg" --dtk33 "$work/ref-026.jpg" --installed "$work/ref-018.jpg"
python "$e/stack_height.py" --before "$work/pr453.glb" \
  --dtk5 "$work/ref-016.jpg" --dtk19 "$work/ref-042.jpg"
```
