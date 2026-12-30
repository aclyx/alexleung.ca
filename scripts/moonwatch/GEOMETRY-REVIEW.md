# Moonwatch 3861 geometry review

The model now places the seconds-stop post close to the sliding groove in both installed service views. The centre stack clears a better fit to the loose cannon's stepped profile. The three reset cams make continuous contact near their high points in the tested reconstruction. **The passive stop, total cannon length and minute pickup remain open.** Those limits matter when interpreting the explorer.

[Illustrated comparisons](evidence/3861-review/README.md) · [All 103 dispositions](GROUP-REVIEW.md) · [Measured geometry and motion](evidence/group-sections.csv) · [Part shapes and photographic sources](evidence/components.csv)

## Baseline and evidence

The comparison is against `74bd398`, the head of main at review, including [#451](https://github.com/aclyx/alexleung.ca/pull/451). The later PR found at review, #452, concerned the blog. No later movement changes were on main. The starting export has SHA-256 `5606ba9afe282d4f5c67a1b4b0ff9d44cc1926f8488c28ba172ad24e4c9a83e1`. Use the GLB from that commit, since earlier investigations often use different geometry.

- Keep the fork and stones from #424, the hour rocker from #425, the supported selector from #426, the hammer pair from #427 and the full winding and anchor sweep from #430. The later #431 assembly and #443 fourth-wheel work supersede several early section drawings. Keep the split drive, fourth pivot and case visibility controls. The [revision notes](README.md) give the older camera assumptions.
- The 26-page _Moonwatch 3861 geometry audit_ supplies the register, hypotheses, player frames and service prints. The [dtK service](https://ameblo.jp/t-watch-blog/entry-12959707282.html) and [disassembly video](https://www.bilibili.com/video/BV1dUZ4B2EYr/) are distinct watches. Direct retrieval from both hosts was blocked during this review. Measurements use embedded photographs and frames extracted without re-encoding, with the original links and earlier [landmark index](PHOTO-INDEX-31.csv). There is no newly observed service motion between frames. A resized copy or another view of one service is correlated evidence.
- For the assembled exterior use the matching steel 310.30.42.50.01.004 [catalogue and review](DIAL-FIT.md) photographs. The dark registers in the service video belong to a different dial. The two [additional rear views](CHRONOGRAPH-AUDIT.md) check exposed axes. Earlier use in the repository limits their independence. A held-out landmark tests the camera fit locally. It does not make an image independent of prior model decisions.
- Measurements below use model mm, catalogue units or pixels at the stated image scale. A plate similarity preserves angles, an affine fit permits foreshortening and shear, and a homography can represent a tilted plane. None recovers height from a single image, or corrects unknown lens distortion, curved sapphire or a partially hidden edge. Use the actual assembly state. The blade photographed loose, the stop with a pinion fitted and an empty bearing are different constraints.

## What passed and what did not

| Audit criterion                                                              | Evidence from this revision                                                                                                                                                                                                                                                                                                                                | Limit                                                                                                                                                                                                                                                                     |
| ---------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 1. [Stop joint](KEYLESS-REVIEW.md), pp. 3–6, 25–26                           | Absolute axial error on the 800 px scale falls from 8.60 to 0.60 in dtK 31 and 7.59 to 0.48 in 34. The blade’s mean edge error on the current camera falls from 6.08 to 4.26 px. Two loose edges on interleaved sections improve from 12.86 and 11.71 to 2.94 and 2.34 px at native width.                                                                 | The whole folded end improves in 34 from 8.79 to 7.44 px, while the high face alone worsens to 10.40. Depth could explain this. Its contribution remains unknown. The 02:52 raw image and the short free horn at 05:32 remain counterevidence.                            |
| 2. [Selector](evidence/keyless_contact.py)                                   | 360 controls and 532 additional reversal samples retain 0.666 stem and 0.540 pinion strokes, neutral samples 9–22, toe support and 0.007 journal floor. All 2,128 extra probes reach the active shoulder. The [interval check](evidence/groove_sweep.py) bounds both arcs at any pinion rotation.                                                          | At full pull the modeled rim gap is 0.00474 in playback, 0.02257 driving the horn directly and 0.07259 taking up play throughout the selector. Hacking and release are prescribed.                                                                                        |
| 3. [Centre stack](CENTER-REVIEW.md), p. 7                                    | The three normalized diameter errors fall from 0.05313 to 0.00449 RMS and the shoulder errors from 0.03919 to 0.00425. All 36 like-for-like camera trials improve. Both receivers clear the new bands through rotation. Both meshes pass 4,351 positions each.                                                                                             | The greatest projected aspect under the tested approximation is 1.342 versus over 1.84. The shaft tip on 013 agrees within 1 px, but the broad segment projects about 35 px too far. A revised length needs a common section. Friction and end restraint remain inferred. |
| 4. [Minute pickup](PICKUP-REVIEW.md), p. 13                                  | Nine starting phases times seven loaded beats reproduce 63 misses with the drive surfaces seated. Even the generous slide bound leaves at least 0.013525 of gap. Required angular intervals have no common point. The counter jumper now seats on both flanks at every mark. Stop, restart, reset and 45 additional phase tests check prescribed indexing. | An unconstrained slide can evade every tooth. The images hide the restraint and restoring force. No attachment has been assumed to remove that discrepancy.                                                                                                               |
| 5. [Rear](REAR-CAM-RETURN.md) and [hour](HOUR-CAM.md) returns, pp. 14–16     | The largest jump over four rear tip brackets falls from 1.61548° to 0.000434°. Closing the hour hammer by 0.000001 rad now reaches the cam at 510/510 moving positions, up from 268/510.                                                                                                                                                                   | These are numerical and geometric improvements to inferred cam laws. Final hour opening, pusher retention and return under load are unresolved.                                                                                                                           |
| 6. [Spacer](SPACER-WINDOW.md) and [minute hand](MINUTE-REACH.md), pp. 11, 17 | The spacer bevel no longer covers 4.83% and 7.95% of the two retainers. The minute hand and insert move inward together. Maximum error across six photo comparisons falls from 9.49 to 1.88 catalogue units.                                                                                                                                               | Port centres still disagree. A similarity fit to dtK 0 slightly favours the old window. Two oblique views favour the former hand length.                                                                                                                                  |

### Independent checks on other axes and teeth

[Third wheel](THIRD-SPOKES.md) spoke width increases from 0.36559 to 0.45699 model mm. The calibration spoke now projects to 19.92 px against 20.58 px in dtK 33. The other four improve on average in 21 of 27 sensitivity trials. One favors the old fit in the primary view. The wheel identification remains provisional.

[service_frames.py](evidence/service_frames.py) reproduces the p. 26 camera comparisons. At 05:18, fit the fourth and escape axes and hold out the intermediate. Its error is 4.07 px, or 3.92 adding the balance to fit an affine camera. At 08:04 the setting wheel and motion axis predict the idler 11.91 px away. Adding the yoke gives 12.12. The same test on two rear photographs fits the runner and counter first, then adds the cam. Held-out transfer errors are 3.55 / 2.29 and 3.03 / 2.63 px. Brake errors are 3.15 / 2.95 and 3.94 / 0.73. These readings support keeping the train triangle while investigating the idler and adjacent mesh pair together.

The eight p. 18 repeat scans use 1,440 angular samples, 35 radial tracks and 27 perturbations per ring. The 20-period transfer wins every trial. The motion rim favours 36 in 17 trials. A two-pixel change of centre reverses the motion pinion preference from 12 in 24 trials to 11 in 21. Another service view at 03:04 favours 12 in 72/81. The two setting wheels favour 14 in 18 and 21 trials. The coupling favours 59 in just nine, against seven each for 60 and 61. The runner has no stable peak. These are sensitivity checks on repeated intensities. Tooth counts on hidden or partial rims still need stronger evidence.

[Winding click](CLICK-CAPTURE.md) release now tests whether the reverse reaction lifts or seats the nose. At 1.995 pitches the clock retains 1.995 instead of 1.000. A new wind supplies the last 0.005. Recoil dynamics and actual preload remain unknown.

### What the motion tests mean

1. **Prescribed** means the clock function sets a pose. A stopped balance, a minute jump and a returning pusher can all pass this test with a missing mechanical link.
2. **Geometrically possible** means the exported surfaces clear, bear or obstruct a small perturbation in the stated way. This includes the rear and hour cam corrections. A sampled collision screen can miss containment or interference between samples. All-angle radial bounds and explicitly bounded approach intervals have stronger scope where given.
3. **Mechanically driven** also requires an input reaction, the correct sign of force, a constrained path and a return. Backlash, spring stiffness, friction and any lost motion matter. A positive flank probe demonstrates a possible load path. It cannot measure torque. Nothing here certifies the factory movement or a dynamic simulation.

## Measurements to obtain next

1. **035, 026, 034, 027.** Film the underside during a full minute transition and reset in each direction. Mark the staff, web, shoulder, finger and transfer against a stationary plate. An inclined second camera must reveal axial support, radial reaction and re-engagement. Test any candidate against all 63 misses and free travel before changing the solver.
2. **071–083, 001–002.** Film pull, dwell, partial reversal and release with both shoulders, yoke, post and balance visible. Get a calibrated side elevation of the folded end, pinion seam and free horn. A same-pose oblique pair would separate the visible bend from the high face. Check the stem-release route through both plates.
3. **013, 058–060, 090–092.** Obtain both sides of the loose cannon with a scale and a mounted axial section showing dial, hand sockets, runner, centre web and barrel overlap. Measure friction land, bore depth, endshake and retention at 059. The larger photographic aspect cannot be accommodated by scaling one tube.
4. **039–056, 061–068, 097–102.** Track both rods, caps, catch, brake, slide and hammer heel relative to fixed case and plate marks through press and release. Remove the hour cover for a second series. Find what supplies the last 0.09 rad of hammer opening and 0.572 of rod-only travel. Inspect both cap retainers.
5. **Train, oscillator and exterior.** Measure fourth staff and split foot together, the fork guard and roller in profile, and the hairspring stud over a beat. Photograph the spacer on and off without changing camera or focus. For the dial compare a detached hand against a ruler and the same watch with the crystal removed. The [register](GROUP-REVIEW.md) lists the other specific open questions.

## Reproduce the review

Use the [project setup](README.md) with Node 24.14.0 and Yarn 4.13.0. The geometry studies use Python with NumPy, SciPy, Pillow, trimesh, Shapely, rtree and python-fcl. Run from the repository root. The generator writes the original and packed exports. The latter is ignored by Git.

```sh
yarn moonwatch:build
yarn moonwatch:verify
yarn jest --runInBand --watchman=false src/features/moonwatch
yarn build

e=scripts/moonwatch/evidence
python "$e/component_coverage.py"
python "$e/third_spokes.py"
python "$e/group_sections.py" | diff -u "$e/group-sections.csv" -
python "$e/service_frames.py"
for test in stop_joint stop_blade keyless_contact groove_sweep stop_drive center_profile center_stack hands minute_reach click click_capture minute_jumper pickup_drive pickup_limits pickup_seat recorder_faces hour_contact chrono_states reset_input hour_release dial_blade; do
  python "$e/$test.py" || exit 1
done
node "$e/work.mjs" > /tmp/3861-work.csv
python "$e/gears.py"
python "$e/all_pairs.py"
```

The last two tests are expensive. For service images, set `AUDIT` to the supplied PDF. The page-specific tests explain which extractions belong to each fit. [MINUTE-REACH.md](MINUTE-REACH.md) identifies the two additional dial images.

```sh
work=$(mktemp -d)
pdfimages -j "$AUDIT" "$work/ref"
python "$e/service_frames.py" "$work"
git show 74bd398:public/assets/moonwatch/movement.glb > "$work/main.glb"
python "$e/center_profile.py" --before "$work/main.glb" \
  --dtk5 "$work/ref-016.jpg" --dtk33 "$work/ref-026.jpg" --installed "$work/ref-018.jpg"
python "$e/pickup_limits.py" --photo "$work/ref-042.jpg"
python "$e/dial_blade.py" --before "$work/main.glb"
```

### Negative controls

Replaying the earlier GLB against these new checks produces the following failures. The last row tests contact with the **revised** return law, separately from the sustained pickup failure. The earlier drive and seat diagnostics intentionally confirm that failure on both exports.

| Check, with the earlier GLB as input | Failure that distinguishes the two exports                                          |
| ------------------------------------ | ----------------------------------------------------------------------------------- |
| `stop_joint.py`                      | Both stem spacings, the projected post positions and the transferred spacings miss. |
| `stop_blade.py`                      | The installed edge and loose tab miss their bands.                                  |
| `center_profile.py`                  | Diameter and shoulder residuals exceed 0.012 and 0.022.                             |
| `dial_blade.py`                      | The full-depth window obscures part of the balance setting.                         |
| `hour_contact.py`                    | The closing perturbation misses the hour heart in 242 of 510 moving poses.          |
| `minute_reach.py --model`            | All six comparisons miss by more than four catalogue units.                         |
| `pickup_limits.py --model`           | A closing perturbation misses a rear heart near its high point.                     |

Use the earlier GLB path as the positional argument or immediately after `--model` as indicated. For normal verification leave those arguments out. An expected baseline assertion failure is useful only after checking that the diagnostic reached the named condition.
