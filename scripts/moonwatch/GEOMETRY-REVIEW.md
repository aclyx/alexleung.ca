# Moonwatch 3861 geometry review

The model now places the seconds-stop post close to the sliding groove in both installed service views. The centre stack clears a better fit to the loose cannon's stepped profile. The three reset cams make continuous contact near their high points in the tested reconstruction. **The force paths for hacking and minute pickup remain open. The new hand height conflicts with one loose runner.** Those limits matter when interpreting the explorer.

[Illustrated comparisons](evidence/3861-review/README.md) · [All 103 dispositions](GROUP-REVIEW.md) · [Measured geometry and motion](evidence/group-sections.csv) · [Part shapes and photographic sources](evidence/components.csv)

## Baseline and evidence

The first comparison is against `74bd398`, the head of main at review, including [#451](https://github.com/aclyx/alexleung.ca/pull/451). The later PR found at review, #452, concerned the blog. No later movement changes were on main. The starting export has SHA-256 `5606ba9afe282d4f5c67a1b4b0ff9d44cc1926f8488c28ba172ad24e4c9a83e1`. Use the GLB from that commit, since earlier investigations often use different geometry.

- Keep the fork and stones from #424, the hour rocker from #425, the supported selector from #426, the hammer pair from #427 and the full winding and anchor sweep from #430. The later #431 assembly and #443 fourth-wheel work supersede several early section drawings. Keep the split drive, fourth pivot and case visibility controls. The [revision notes](README.md) give the older camera assumptions.
- The 26-page _Moonwatch 3861 geometry audit_ supplies the register, hypotheses, player frames and service prints. The [dtK service](https://ameblo.jp/t-watch-blog/entry-12959707282.html) and [disassembly video](https://www.bilibili.com/video/BV1dUZ4B2EYr/) are distinct watches. Direct retrieval from both hosts was blocked during this review. Measurements use embedded photographs and frames extracted without re-encoding, with the original links and earlier [landmark index](PHOTO-INDEX-31.csv). There is no newly observed service motion between frames. A resized copy or another view of one service is correlated evidence.
- For the assembled exterior use the matching steel 310.30.42.50.01.004 [catalogue and review](DIAL-FIT.md) photographs. The dark registers in the service video belong to a different dial. The two [additional rear views](CHRONOGRAPH-AUDIT.md) check exposed axes. Earlier use in the repository limits their independence. A held-out landmark tests the camera fit locally. It does not make an image independent of prior model decisions.
- Measurements below use model mm, catalogue units or pixels at the stated image scale. A plate similarity preserves angles, an affine fit permits foreshortening and shear, and a homography can represent a tilted plane. None recovers height from a single image, or corrects unknown lens distortion, curved sapphire or a partially hidden edge. Use the actual assembly state. The blade photographed loose, the stop with a pinion fitted and an empty bearing are different constraints.

The follow-up compares the merged [#453](https://github.com/aclyx/alexleung.ca/pull/453) export at `deaa038` with the next reconstruction. The merge and its reviewed head `13e827f` have identical trees. The raw GLB changed from `0bc7e809ec3687c040ac516fd1d2445fa1e13e922d235748bf673dcc13f14633` to `51e6149fde207f7ffa101b7139d6d9e3474d98649ecdc0773c57c41a0b88da0d`. The measured envelopes or motions of ten groups changed.

The next comparison begins at [#454](https://github.com/aclyx/alexleung.ca/pull/454), merged as `0c3d120` with the same tree as `2a8e885`. The new raw GLB has SHA-256 `b27e2c3e159b19c1165e6ac3161434cc84d06e1dd8a36de1a4e73a18598887d7`. The [paired captures and contact sections](evidence/3861-review/README.md#after-the-merge-of-454) distinguish changes in shape, deformation and timing.

### What changed after #454

- [Minute advance and reset](PICKUP-REVIEW.md#a-stationary-runner-between-beats). Fractional starts exposed a stalled counter during the lock even after the finger had cleared. Use elapsed time for the released jumper. Use the exported tip chords and corners to prescribe the minimum withdrawal on reset. Both tests retain the same full-step timing convention and tooth counts. Seating all adjacent drive flanks still leaves 63 gaps. The [rounded transfer trial](TRANSFER-CROWNS.md) loses the crest at the present engagement depth.
- [Seconds stop](KEYLESS-REVIEW.md#continuity-of-the-bent-blade). Join the two parts of the bend at full gauge. Fit the higher edge to the loose tongue in DTK 35, then check the installed bend in DTK 34. Projected outline overlap in the installed view changes from 36.9% to 37.8% with the new fold and to 44.6% with the wider face. The latter change worsens one bend residual by 0.04 px. The pulling shoulder still leaves the tip 0.02257 model mm from the held rim even before including upstream play.
- [Detent and return](KEYLESS-REVIEW.md#how-much-does-the-yoke-spring-stretch). Clamp the heel of 069, bend its neck and spread the imposed extension of 082 over the loop and legs. The exported setting bridge now flexes as the lever moves. The calculated deflections assume the observed supports. The models still require independent preload and reversal measurements.

### What changed after #456

- [Minute indexing](PICKUP-REVIEW.md#minute-spring-at-the-clamp). The root of 029 stays in the jaws while its free end follows the heel. Stopping at the crest no longer depends on the frame rate in 4,494 comparisons. A released jumper can now finish its stroke on screen after the balance stops. Minute and escapement inspection use the requested duration directly, including at 900×.
- [Hour lock](HOUR-SWITCH.md#clamp-the-spring-during-both-lifts). The spring flexes between its fixed heel and its formed hook. Even at the maximum tested lock angle, the pin cannot drive the final 0.0835 rad of hammer opening in the rigid model.
- [Keyless works](KEYLESS-REVIEW.md#can-the-stop-hold-when-the-post-actually-seats). Five journal shifts at each of 16 pinion angles permit simultaneous contact at the post, boss, bend, horn and rim. Whether the lever can stay there depends on the load and on which way the pinion turns. The packed viewer also preserves the moving detent's surface normals as it flexes.
- [Catch spring](GROUP-REVIEW.md#catch-spring-and-return-bend). Collision tests now use the same flexible leg as the viewer. The former gap to 046 came from a straight proxy in the export.
- [Pickup restraint](PICKUP-REVIEW.md#could-the-counter-still-advance-once-on-time). Even allowing slide, play and a different choice of fine gap at each start, a common rim adjustment can satisfy the timing bounds for at most eight of nine starts. The model still prescribes drive and return.

### What changed after #457

The [paired views and post measurement](evidence/3861-review/README.md#after-457) start from [#457](https://github.com/aclyx/alexleung.ca/pull/457), merged as `0b91e7f`. The generated model is now `3983d844a487232f0d17161dd4e0f02ff67944558d1d0f4ec3a13ad07f1a4fd2` (SHA-256). The packed file grew from 18,453,304 to 18,487,160 bytes, or 0.18%. Most of the increase comes from resolving the pickup nose. Both flexing blades also need writable floating-point normals.

- [Restart](evidence/3861-review/README.md#brake-release-on-a-restart). Hold the fine rim through the brake dwell. Early rotation fell from 560 cases to zero across 630 starts. Tooth registration during engagement is still prescribed.
- [Pickup](PICKUP-REVIEW.md#contact-at-the-rounded-nose). The worst discrepancy between the mesh normal and the inferred circle under load fell from 5.55° to 0.42°. The centred timing window admits at most four starts instead of three. Even allowing collar travel, only eight of nine can fit. The seated drive misses all 63 configurations.
- [Crown](KEYLESS-REVIEW.md#what-happens-if-the-crown-reverses-between-meshes). Repeated reversal in the neutral interval no longer winds up the stem. The 60° frame-dependent discrepancy vanished in 6,760 half-strokes.
- [Stop](KEYLESS-REVIEW.md#what-keeps-the-stop-post-in-its-bore). In #458 the short journal could leave its seat at five fixed crown positions. Two scale estimates suggested the post was too short if the dark projection in dtK 35 was its end. The longer journal in the following revision addresses this.
- [Cam jumper and hammer spring](HAMMER-PAD.md#hold-the-shared-clamp-through-start-stop-and-reset). The blades now flex from a common fixed mounting. All 650 cap triangles keep their orientation across 2,806 samples. This leaves the toe path, preload and source of reset torque separate questions.

### What changed after #458

- [Crown through seconds stop](KEYLESS-REVIEW.md#seconds-stop-after-458). Five moving parts now take up real play and retain it across reversals. The revised fold gives 0.000101 model mm of clearance in playback. With every drive face seated separately on a vertical post, the gap falls from 0.072589 to 0.001346. The raised face fits dtK 34 less well. Two registrations still disagree about the sign of the axial correction, so the pivot stays put.
- [Retention and load](KEYLESS-REVIEW.md#does-the-post-stay-in-the-plate). Two service images favor a wider bearing. Extending it to the next plate deck makes the existing bridge intercept the stop before it can lift free. The inferred depth needs a section. The post can tip into a five-contact configuration. Both signs of holding torque are possible with enough static friction. Turning the pinion rules out this floor-supported equilibrium in one direction. An [alternative elevated seating](KEYLESS-REVIEW.md#what-if-the-post-rises-off-the-floor) admits both directions at all 16 rolls under specific friction assumptions. It requires a sustained load on the horn. The model leaves the source of that load open. The [tilted stroke](KEYLESS-REVIEW.md#can-the-stop-reach-the-lifted-seat-through-a-reversal) admits a sampled path. Its four active contacts before the hold cannot by themselves maintain static equilibrium at the tested friction cap.
- [Loaded minute step](PICKUP-LAP.md). Let the counter find its own path after transfer backlash. Full extension and one further space could cross the jumper crest at all nine whole-beat starts. A passive start three beats after zero cannot get to that space. The stationary slide still needs an outward reaction. Two [held-out teeth](evidence/3861-review/pickup-port.png) help locate the transfer. They cannot identify the restraint. The prescribed index remains unchanged.
- [Runner backing](PICKUP-SEAT.md#two-bright-edges-below-the-heart). A flat joining the visible edges under the posts brings nominal RMS outline error from 0.06461 to 0.00743 in the upright caseback and 0.06824 to 0.01340 in the service frame. The implied continuity and layer are uncertain. The backing cannot accompany the full slide or account for the loose shoulder at its current height.
- [Matched starts after reset](PICKUP-LAP.md#does-the-last-reset-matter). In a passive model the two reset directions change which fine space can enter. At the same drive phase the seated hand angles would differ by 4.5°. The advancing and returning flanks both push the nose inward.
- [Paused viewer](evidence/held_frame.mjs). Two reversals can restore the same crown lift with a different contact history. The draw and shadow caches now track the selector. In the regression at half lift, the old cache missed a 0.01751 rad change in stop angle and a 0.02996 mm shift of the pinion. The next stationary frame is still reused.

## What passed and what did not

| Audit criterion                                                              | Evidence from this revision                                                                                                                                                                                                                                                                | Limit                                                                                                                                                                                                              |
| ---------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| 1. [Stop joint](KEYLESS-REVIEW.md), pp. 3–6, 25–26                           | Absolute axial error on the 800 px scale falls from 8.60 to 0.60 in dtK 31 and 7.59 to 0.48 in 34. The blade’s mean edge error on the current camera falls from 6.08 to 4.26 px. Two loose edges on interleaved sections improve from 12.86 and 11.71 to 2.94 and 2.34 px at native width. | The earlier 34 registration of the high face worsens from 8.87 to 9.71 px with the revised bend, or 10.29 including insertion play. Depth could explain this.                                                      |
| 2. [Selector](evidence/keyless_contact.py)                                   | The original 360 controls and 532 centred reversal poses still run. Two 812-pose [replays](KEYLESS-REVIEW.md#arrest-and-release) check play, contact, reversal and changes of tooth phase.                                                                                                 | A rigid vertical post leaves 0.001346 at the rim under drive. Playback gates a prescribed arrest on full-pull contact. Braking torque, compliance and release under load remain open.                              |
| 3. [Centre stack](CENTER-REVIEW.md), p. 7                                    | At fixed tooth span the longer cannon raises mean DTK 5 silhouette overlap from 0.652 to 0.955 at 11.55°. Across six oblique views cap RMS falls from 11.47 to 1.76 px. Both meshes pass 4,351 positions. All three hands clear the curved crystal.                                        | Head-on error rises from 2.24 to 3.45 px. The new 026 tip projects 65–73 px past the loose DTK 19 staff. The broad pinion on 013 still projects about 35 px too far. Heights, friction and restraint are inferred. |
| 4. [Minute pickup](PICKUP-REVIEW.md), p. 13                                  | The counter now has one crest per pitch. All 510 interior flank probes and both sides of 30 seats and crests agree with the intended motion. Stop, restart, reset and 45 additional phase tests check prescribed indexing.                                                                 | With drive surfaces seated all 63 positions still miss. A generous slide allowance leaves at least 0.013430 of gap. The static friction test assumes contact first. It cannot explain pickup or return.            |
| 5. [Rear](REAR-CAM-RETURN.md) and [hour](HOUR-CAM.md) returns, pp. 14–16     | The largest jump over four rear tip brackets falls from 1.61548° to 0.000434°. Closing the hour hammer by 0.000001 rad now reaches the cam at 510/510 moving positions, up from 268/510.                                                                                                   | These are numerical and geometric improvements to inferred cam laws. Final hour opening, pusher retention and return under load are unresolved.                                                                    |
| 6. [Spacer](SPACER-WINDOW.md) and [minute hand](MINUTE-REACH.md), pp. 11, 17 | The spacer bevel no longer covers 4.83% and 7.95% of the two retainers. The minute hand and insert move inward together. Maximum error across six photo comparisons falls from 9.49 to 1.88 catalogue units.                                                                               | Port centres still disagree. A similarity fit to dtK 0 slightly favours the old window. Two oblique views favour the former hand length.                                                                           |

[Hour lock spring](HOUR-SWITCH.md) registration improves on DTK 37, 45 and the independent DTK 2 screw. The lower mark in DTK 2 worsens by 5.18 px. At 72 wheel angles the shoe could seat within the available rocker travel. The normal moment about the wheel reverses sign, so the geometry alone cannot explain a brake.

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

1. **035, 026, 034, 027.** Film the underside from neutral engagement through a full minute transition and reset in each direction. Repeat at the nine whole-beat phases and resolve the port before first tooth contact. Mark the staff, web, shoulder, finger and transfer against a stationary plate. An inclined second camera must reveal axial support, radial reaction and re-engagement. Test any candidate against all 63 misses and free travel before changing the solver.
2. **071–083, 001–002.** Film pull, dwell, partial reversal and release with both shoulders, yoke, post and balance visible. Measure journal diameter, depth, lean and endshake during both directions of pinion rotation. Get a calibrated side elevation of the folded end, pinion seam and free horn. A same-pose oblique pair would separate the visible bend from the high face. Check the stem-release route through both plates.
3. **013, 058–060, 090–092.** Obtain both sides of the loose cannon with a scale and a mounted axial section showing dial, hand sockets, runner, centre web and barrel overlap. Measure friction land, bore depth, endshake and retention at 059. Resolve the contradictory runner length using both rim diameter and tip-to-seat distance on the same watch.
4. **039–056, 061–068, 097–102.** Track both rods, caps, catch, brake, slide and hammer heel relative to fixed case and plate marks through press and release. Remove the hour cover for a second series. Find what supplies at least the last 0.0835 rad of hammer opening and 0.572 of rod-only travel. Inspect both cap retainers.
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
python "$e/hour_spring.py"
node "$e/pickup_cadence.mjs"
for test in pickup_dwell pickup_chain pickup_fork setting_finger; do python "$e/$test.py"; done
python "$e/stop_drive.py" --offset --tilt
python "$e/stack_height.py"
python "$e/cap_parallax.py" --optics
python "$e/group_sections.py" | diff -u "$e/group-sections.csv" -
python "$e/service_frames.py"
for test in stop_joint stop_blade keyless_contact groove_sweep center_profile center_stack hands minute_reach click click_capture minute_jumper pickup_drive pickup_limits pickup_seat recorder_faces hour_contact chrono_states reset_input hour_release dial_blade; do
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
python "$e/minute_crowns.py" "$work/ref-040.jpg"
python "$e/stack_height.py" --dtk19 "$work/ref-042.jpg"
python "$e/pickup_limits.py" --photo "$work/ref-042.jpg"
python "$e/pickup_profile.py" "$work/ref-042.jpg"
python "$e/transfer_crowns.py" "$work/ref-042.jpg"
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

### Controls against the merged #453 export

Substitute `deaa038` for the baseline in the extraction command. The follow-up checks below reject that model. These controls use its actual triangles or clock output.

| Input and test                                                            | Finding on #453                                             | Revised result                                   |
| ------------------------------------------------------------------------- | ----------------------------------------------------------- | ------------------------------------------------ |
| GLB as positional input to `stack_height.py`                              | 058 measures 2.396 against a DTK 5 fit of 3.746             | 3.746 with both mesh planes preserved            |
| GLB as positional input to `cap_parallax.py`                              | 11.47 px oblique RMS                                        | 1.76 px, with poorer head-on agreement           |
| GLB after `--model` in the `minute_crowns.py` command                     | 0 of 27 perturbations favour the exported tips over a chord | All 27 favour curvature                          |
| GLB as positional input to `hour_spring.py`                               | Screw misses by 21.62 px at vertical scale 0.90             | 6.25 px, lower mark worse                        |
| #453 `selector_reversals.mjs --drive` poses in the new `stop_drive.check` | Winding phase changes with up to 0.00791 axial overlap      | Minimum 0.01361 clear at the same 2.5 ms cadence |

The first two checks use different photographs. The hand level is fitted from DTK 5 alone. The other views test the resulting predictions. The gear and bearing fits alone could also pass at the previous height.
