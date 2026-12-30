# Can the minute pickup stay in drive?

[The current runner spring](PICKUP-BEND.md) has a single flat U under the collar. Use the new measurements for calculations involving the pressure distribution. The earlier two-patch results below provide the comparison.

Group 035 remains an inferred joint. In the viewer the runner staff carries the seconds heart, hand and finger. The finger pushes a 20-tooth transfer (034), meshed with the 30-tooth counter (027). The jumper follows the counter and the model lets it finish the step after release. During reset the two rear hearts can turn independently and the finger withdraws along the staff flats. The model **prescribes** that return. The [rear heart fix](REAR-CAM-RETURN.md) removes a separate discontinuity during reset.

[A separate loaded lap](PICKUP-LAP.md) lets the counter follow the incoming tooth and allows the sweep to move off its marks. It finds a conditional path at the outer stop of the existing slot. The initial tooth selection and radial return remain open.

## Contact at the rounded nose

The motion law assumes a circular nose with radius 0.055 model mm, including the bevel. In #457 the exported half circle had 16 edges. The bevel extends a corner farther than the nominal radius while each straight edge falls short near its midpoint. This changes the force direction and where the tooth first bears. Use 180 edges around the working end. Keep the heel, nominal radius, bevel, reach, slide, timing and transfer unchanged. The change targets agreement with that assumed nose. DTK 19 does not resolve its profile.

[Bound all reachable edges](evidence/pickup_fork.py) from the exported outline. Use the perpendicular distance to each supporting line as a lower radius bound and the farther endpoint as an upper bound. Compare each edge normal with the radial directions at both endpoints, including both limiting normals at shared corners. Use the slot flats to establish the slide axis so that changing vertex density at the nose cannot rotate the measurement frame.

[Check the loaded poses independently](evidence/pickup_drive.py). Hold the transfer at each of 63 positions and advance the ideal circle to within 0.0000001 model mm of its nearest exported tooth segment. Clamp projections to segment endpoints. Compare with a separate triangle-distance solve at the same gap. Express both reactions in the rotating finger frame and evaluate the same static friction trial on each.

| Largest discrepancy from the circular nose |      #457 |    Revised |
| ------------------------------------------ | --------: | ---------: |
| Radius bound on reachable edges, model mm  | 0.0002246 | 0.00000194 |
| Normal angle on reachable edges            |    5.627° |     0.518° |
| Incoming contact angle over 63 poses       | 0.016927° |  0.000076° |
| Normal direction over 63 poses             |    5.551° |     0.419° |
| Minimum static coefficient over 63 poses   |  0.027784 |   0.003924 |

Values are rounded up. The revised radial bound is below 1% of the 0.0003 model mm guard. On a nominal 1° facet the normal varies from the radial direction by at most 0.5° before export. The all-edge check allows another 0.05° for rounding two single-precision endpoints about 0.00096 model mm apart. The 63 loaded comparisons use a 0.51° limit. These corrections change a bound on possible motion. The centered phase window now admits at most four starts instead of three. The enlarged trial still excludes at least one start. The missing drive and return remain unresolved.

Run the checks below on the current model. To reproduce the earlier controls separately, use the #457 head as the source for the old mesh.

```sh
git show 0b91e7f:public/assets/moonwatch/movement.glb > /tmp/pickup-457.glb
PYTHONPATH="scripts/moonwatch/evidence:$PYTHONPATH" python - <<'PY'
import trimesh
import pickup_drive, pickup_fork, pickup_crest, transfer_crowns
scene = trimesh.load_scene("/tmp/pickup-457.glb", process=False)
for test in (pickup_drive, pickup_fork, pickup_crest, transfer_crowns):
    test.check(scene, coarse=True)
PY
```

## Which alternatives survive?

1. **Seat the existing flats.** The [original test](evidence/pickup_drive.py) and a [separate triangle-distance calculation](evidence/pickup_limits.py) agree on 2.420° between the web and staff and 0.095° between the staff and collar. Hold the displayed web and transfer, turn both drive faces into contact and leave the finger centered. At all 63 configurations the finger lags by 1.515–3.515°. Its gap grows to 0.038431–0.121990 model mm. A step computed from the displayed finger angle alone cannot establish that the runner drove it.
2. **Let the finger slide outward.** Enclose the entire slot in its outer circle, ignore the flats and project the staff onto the slide axis. Even this generous allowance is only 0.025001 model mm either way. Translation can close a gap by at most the length of that translation. The smallest gap remaining in the seated trial is therefore at least 0.013430 model mm. This excludes radial repositioning alone at the measured drive registration.
3. **Fit a single angular adjustment.** With the finger centered, find the local range of angles between the 0.0006 model mm loaded clearance and first contact on the incoming flank. The largest lower limit is 3.5050°, the smallest upper limit 1.5251°. There is no common adjustment. A different attachment or rephasing the transfer would need a new joint test.
4. **Remove the radial restraint.** At incipient contact the transfer moment arm has the correct sign (−1.260 to −0.788 model mm per unit normal force), but 65–95% of the normal points inward along the free slide. A 0.018987 displacement from reset lets the finger miss every tooth at every angle, leaving at least 0.000286 model mm between bounding circles. The fork and backing each clear the collar by 0.003 axially. Neither surface explains an outward restoring force.

These are tests of the frictionless reconstruction. They do not rule out elastic loading, friction, a different profile or a different registration on a real movement. No spring, stop or fastening has been added.

### Does backlash at the neighboring gears account for the gap?

The [loaded train trial](evidence/pickup_chain.py) uses nine start beats and the seven loaded positions of the pickup. Hold the fourth wheel and minute indication fixed. Rotate the coupling against the drive flank, follow it to the same rim space, then seat the rim under a resisting load. At the opposite end, seat the transfer on the driving side of the indicated counter. Use triangle intersections to bracket each contact, with a final positive gap below 0.0000001 model mm. These local stops are measured in the rigid model.

The coupling moves +0.03469° to +0.03542°, the rim −0.04450° to −0.04323° and the transfer −0.17642° to −0.14272°. Now seat both sets of runner flats. At the displayed tooth selection, all 63 miss by **0.043558–0.127655 model mm**, more than the entire outward allowance. Forcing the web to preserve the displayed finger angle instead intersects the seated coupling at every position.

The required correction lies between zero and two 160-tooth spaces. Also test those neighboring selections as independent reassemblies. Count any positive separation through 0.0006 model mm as near, even without evidence of the correct contact normal.

| Fine spaces advanced | Intersections | Near | Larger gap | Starts near on all seven beats |
| -------------------: | ------------: | ---: | ---------: | -----------------------------: |
|                    0 |             0 |    0 |         63 |                          0 / 9 |
|                    1 |            20 |    1 |         42 |                          0 / 9 |
|                    2 |            49 |    2 |         12 |                          0 / 9 |

This excludes these discrete alternatives with the centered, rigid pickup, given the existing angles and profile. Crossing a tooth space in mesh would itself require disengagement. Backlash in other parts of the movement, a different joint or a yielding tip would require independent evidence.

### Could the counter still advance once on time?

The 63 poses ask whether the finger can follow seven particular positions. [Relax that requirement](evidence/pickup_crest.py). Grant an outward reaction and let the counter follow any path that reaches its crest by one full drive revolution, without forcing the sweep hand past one revolution. Require only a forward, quasistatic drive on fixed axes with the web seated against the staff under load. Ignore the additional time to settle after the crest. These are necessary conditions for this trial. A successful angle alone would not establish a working drive.

At the deadline, seat the coupling and fine rim against the resisting load. Call the resulting web advance beyond a complete turn _x_. The web can lead the staff by 2.41982° before it forces the hand forward. With the collar centered and both drive flats seated, the finger trails the staff by another 0.09516°. Seat the transfer against the counter just as it reaches half pitch. The transfer then leads its nominal angle by 0.15862° in its direction of travel. The incoming nose reaches it at 359.20318° of finger travel, using a numerical contact gap of 0.0000001 model mm. This requires _x_ of at least 1.71816° and at most 2.41982°.

| Fine rim spaces advanced | Can reach crest by a lap | Would force the hand ahead | Pass both angle limits |
| -----------------------: | -----------------------: | -------------------------: | ---------------------: |
|                        0 |                    0 / 9 |                      0 / 9 |                  0 / 9 |
|                        1 |                    6 / 9 |                      4 / 9 |                  2 / 9 |
|                        2 |                    9 / 9 |                      9 / 9 |                  0 / 9 |

Now allow any common change of clocking between the web flats and the rim teeth. Each start can also use any fine gap. Reduce the nine leads modulo the 2.25° fine pitch. Their shortest covering arc is the pitch minus the largest cyclic gap, **1.99916°**. Changing the common clocking turns that arc without changing its length. Even accepting a 0.0006 model mm gap, the centered finger's permitted interval spans only 0.75430°, covering at most four starts.

Grant the full outward and inward slide independently at every instant. The convex hull of the bar at ±0.025001 model mm includes the intervening positions. Allow an additional 0.000625 in any direction for lateral play. At ±0.1° the projected staff width already exceeds the separation of the flats, even with translation. Nevertheless, let the finger lead the staff by 0.1°. Bound continuous approach by subtracting the maximum displacement of any vertex from the midpoint gap on each angular interval, subdividing uncertain intervals. With the counter still on its mark, no loaded pickup is possible through 351°. At the crest even this enlarged envelope stays clear from 350° through 358.3098°. Swapping collar flanks cannot reverse the finger by a degree. The early contact with the adjacent tooth cannot contribute to this stroke.

The enlarged interval spans at most **1.79013°**, covering at most eight starts. That still leaves at least 0.20904° unresolved. The trial excludes a simple change of rim registration with the existing axes, profiles and seated web. A hand jump, eccentric bearing motion, a yielding part or inertial carry could change the result. A synchronized view of the rim, hand and pickup at engagement and across the first minute would test the assumed absence of a hand jump and the timing of the crest.

Run from the repository root with the assembly dependencies and SciPy.

```sh
python scripts/moonwatch/evidence/pickup_crest.py
```

### Could the flats hold by friction?

First grant the missing angular registration at each beat independently. Center the sliding finger, turn the staff forward to seat both corners in its collar, and bring the nose to within 0.0000001 model mm of the transfer. Apply a unit reaction along the measured nose normal. This is a static planar trial with a frictionless nose and two potentially sticking collar contacts. It excludes other restraints, axial forces and inertia.

At each loaded corner combine the two forces at the edges of its friction cone, each with a nonnegative weight. Require the net planar force and the moment about the staff to vanish. A feasible resultant in this three-dimensional space can be expressed by at most three rays. The [drive test](evidence/pickup_drive.py) tries all four triples, then bisects on the shared coefficient. Normal forces alone leave a residual even if they can pull. The minimum static coefficients at the seven loaded beats are **0.07268, 0.06777, 0.07015, 0.07788, 0.09594, 0.12857 and 0.23256**. All nine starts give the same thresholds within 0.000001 once contact is granted.

This quantifies one possible restraint **after contact**. No service photograph establishes that coefficient or the state of lubrication. Sticking cannot close the 63 initial gaps and cannot, on its own, return a stationary withdrawn finger to the center. The viewer still assigns both motions. An underside recording with separate marks on staff, web and finger during drive, unloading and reset could distinguish relative slip, flexure and a positive return.

## Photographic cross-check

At [07:01](https://www.bilibili.com/video/BV1dUZ4B2EYr/?t=421), the transfer wheel and two reset faces are exposed. The runner masks its underside. The audit embeds another encoding of [DTK 19](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/76/02/j/o1080060715760513400.jpg), an oblique view of the loose wheels. It is the same service as the [prior measurement](PICKUP-SEAT.md). Its different sampling does not supply a second camera.

Sample the 1080 × 607 audit JPEG at the prior 800 × 450 coordinate scale. Fit the rim away from the shaft. Register the port, wall and rib while withholding the gray shoulder. Across 96 roll, contrast and thickness choices the 90th percentile rim residual is 0.32–1.02 px. The modeled tip projects 63–72 px above the reference after correcting the port angle (previously 56–66 px). The shoulder lies 20–48 px below. Fit the height on odd rows of the shoulder and evaluate the interleaved rows. The median held-out errors across registrations are 0.197 px for a 2.075 radius and 0.241 px for a 2.311 radius. Nearby rows share edge and compression errors. Those scores cannot select the radius. The small rigid arc misses the transfer by at least 0.217 model mm. The large rigid arc intrudes on the held wheel between beats 135 and 161 across the revised fits (22.5–26.8 s, previously about 23.5–27.8 s). This is a local projection. Unknown depth, lens distortion and uncertainty in landmark identity limit the interpretation.

To resolve the joint, record the underside with marks on the port, staff, finger, transfer and fixed plate during engagement, a full change and resets in both directions. A second, inclined view should separate a radial guide from axial support. Track which surfaces stop relative rotation, what reacts the inward load and what makes the pickup re-engage on the next lap.

## What is visible through the round port?

[At 07:01 in the second service](https://www.bilibili.com/video/BV1dUZ4B2EYr/?t=421) the upper bridge is off and the hammer is present. Use the 891 × 501 JPEG from page 13 of the audit, with (0, 0) at the upper left pixel center. The [port check](evidence/pickup_port.py) fits the fine rim’s local contrast band without assuming a tooth count. The fitted center is (283.69, 193.23). Restoring the ellipse to a circle and fitting the upper and left edges of the port puts it 69.4–69.6 px from this center, 30.87–31.64° clockwise from rectified image right. The transformation preserves horizontal lengths. It does not correct depth differences between the wheels.

Two gold spots in that port are consistent with adjacent tips of the 20-tooth transfer. Fit an affine projection of 20 equally spaced peaks using 14 exposed tips and hold out the port. The nominal fit predicts (345.89, 247.90) and (360.13, 235.07), against observed (345.54, 247.95) and (360.97, 235.02). Vary two edge thresholds and the near-peak band across 36 trials. Median held-out errors are 1.19 and 1.37 px, maxima 6.00 and 2.18 px. Every alternative tooth is at least 12.71 px away. All trials reuse one frame. The first peak partly blends with the port wall.

Median red minus blue in 3 × 3 patches just inside the two spots is 57 and 80, compared with 108 on the exposed transfer, 1 on the dark circle and −1 on the adjacent bright strip. These colors do not identify material or plating. This view offers a sightline for tracking tooth passage. It leaves the direction of load, attachment and return unresolved. Even at the model’s port scale, 0.019 model mm of withdrawal projects to less than one pixel. A close-up through this opening synchronized to the transfer and the port during rollover and reset could test whether the narrow strip moves relative to the web.

[Test the bright diagonal](evidence/pickup_strip.py) against the entire bar in the export. Pick any point in each of two patches, X 352–357 at Y 212–215 and X 347–349 at Y 228–231. Expand every edge by another pixel. Use the same local ellipse and a scaled orthographic camera. Allow the two fitted centers to differ in depth by the web thickness. With the full angular play at both seats the bar would run 28.72–38.17° clockwise from rectified image right. The two patches span at least **10.32 px across** every such direction. The whole bar spans at most **7.45 px** across, even adding the projection of its entire thickness. Moving the collar from centered to its [loaded outer stop](PICKUP-LAP.md) translates the bar by at most 1.01 px without changing that width.

Under these assumptions both patches cannot belong to the same modeled bar. A highlight could cross several surfaces, and the single view leaves perspective and distortion uncertain. This test cannot identify the strip or choose between the two slide positions.

```sh
pdfimages -j "$AUDIT" /tmp/ref
python scripts/moonwatch/evidence/pickup_port.py /tmp/ref-040.jpg
python scripts/moonwatch/evidence/pickup_strip.py /tmp/ref-040.jpg
```

## Where does the counter settle?

The following measurements describe the first seating correction in #453.

The [jumper spring](JUMPER-FIT.md) bears on the heel of 028 with positive moment. Under that load a small disturbance either side of a stable index should lift the shoe. In the previous model the 30-tooth counter could turn **backwards** from each indicated minute and let the shoe descend further. Maximum rocker return in the 512-interval lookup occurred seven intervals early, at −0.1641° on the counter.

The old construction aligned the shoe with the valley **before** swinging the rocker. The center then moved both radially and tangentially. Solve the radius on the valley bisector with both flanks present, using the same 0.006 model mm running clearance as the follower. Transform that seated center back into the rocker frame for the export. The parked center radius from the counter axis changes from 2.24785 to 2.23733 model mm. The return now peaks at the mark. Keep the registered pivot, web and spring pose, both wheel phases, hand angle and timing of the pickup.

[Hold the returned shoe fixed](evidence/minute_jumper.py) and rotate the exported counter by ±0.001 rad about each of the 30 marks. At the zero mark the nearest surface gaps in model mm are as follows. Variation from tooth to tooth stays below 0.0000002.

| Counter perturbation | Previous |  Revised |
| -------------------- | -------: | -------: |
| −0.001 rad           | 0.008085 | 0.003957 |
| On the mark          | 0.006044 | 0.006004 |
| +0.001 rad           | 0.004004 | 0.003958 |

The gap differed by 0.004080 between directions before the correction. The difference is now below 0.000001. With the shoe free, 513 positions over a pitch give a gap of 0.0060005–0.0060689. The minimum web clearance improves from 0.11910 to 0.12617. The spring moment arm stays positive at 0.2134–0.2659 model mm over 144 poses. Mean parked rocker errors in DTK 16 and 17 stay at 3.15 and 1.52 px. Those views constrain the visible rocker and hide the working surfaces. The clearances model a contact allowance. This checks local stability under the assumed spring load. It leaves the exact crest release, spring force and restraint of 035 unresolved.

## One crest under the jumper

At #453 the mark was stable but the flat end of each counter tooth introduced a second shallow seat. The rocker lifted to a peak at about 0.453 pitch, settled slightly near 0.545 and had to climb again to 0.639. The prescribed finger release at half pitch left no positive driver for that second climb. A spring could conceivably coast the mechanism over the barrier by inertia. We have no inertia or preload measurement to justify relying on it.

[Sample seven exposed counter teeth](evidence/minute_crowns.py) in the 891 × 501 print of the 07:01 frame on audit page 13. Normalize the projected rim to a circle in the plane of the teeth. Locate each tooth axis from the upper band of its yellow edge. Measure the mean drop on either side at ±0.018 rad, in units of the local tip radius. The median is 0.00593, compared with zero for the chord and 0.00522 for the revised export. Vary the color threshold, horizontal center by ±2 px and scale by ±2%. The median ranges from 0.00501 to 0.00607. All 27 registrations favor the crown. Across them, the median seven-tooth mean absolute error falls from 0.00625 to 0.00230. This is a **subpixel** signal in a single compressed image. Camera tilt, focus, highlight spread and the approximate ellipse limit the comparison. It suggests rounding but cannot determine the exact curvature or the concealed shoe.

Use an arc tangent to the last two flanks with the existing tip radius. Its radius is 0.08076 model mm. Keep the observed rocker pivot, parked web, spring and wheel phases. Solve the circular shoe as an **inference** conditional on the existing half-pitch release. At rest the shoe center sits on the valley bisector. At the crest the common normal passes through the counter axis, so the shoe center returns to that radial line. Both centers follow one orbit around the pivot. Their midpoint must lie at the pivot projection onto the line, 2.61043 model mm from the counter axis. For a trial shoe radius, solve the two-flank seated distance and add the crest distance (tip radius plus shoe radius plus the existing 0.006 clearance). Setting the sum to twice that projection gives a shoe radius of 0.24849, seated distance 2.55137 and crest distance 2.66950. Peak lift changes from 5.73° to 2.56°.

- Freeze the shoe at each of 510 interior positions, excluding the two seats and the crest. Nudge the exported counter ±1/1024 pitch. Before the crest a positive nudge should close the gap and a negative one should open it. After the crest the signs reverse. The old export and its own motion fail at 69 positions. The new pair passes all 510. The runtime also lifts and returns strictly in both directions, including reverse movement during reset.
- The 513 sampled gaps are 0.0059999–0.0060100 model mm. At all 30 marks the ±0.001 rad probe reduces the gap from 0.006007 to 0.004157 on either side. With the shoe raised, the same probe opens the gap on both sides of all 30 crests, from 0.006010 to 0.006013–0.006014. The spring moment arm stays positive at 0.2134–0.2365. The DTK 16 and 17 mean rocker errors are unchanged.
- [Check the 20:30 mesh](evidence/gears.py) over three transfer turns and two counter turns. At 960 poses the gap is 0.0033169–0.0037793 model mm. All 1,920 flank probes close. This supports a geometric route for spring return after the crest. It does not provide the missing restraint at 035 or show where the real mechanism releases. A side view of the contacting profiles and synchronized runner and counter marks through a change would test the half-pitch assumption.

## Minute spring at the clamp

DTK 17 shows a long steel strip (029) and a separate gold seat (030). In #456 the whole strip rotated as the jumper rose. The front of the clamp is 0.930 model mm from the root. A rigid swing of 0.001663 rad moves the centreline there by 0.00155 model mm. The distance checks could miss this slip because both jaws have drawing clearance.

Keep the registered seated strip through the front of the jaws. Apply the small-deflection cantilever solution to the free span. For a deflection _d_ at distance _L_ from the clamp, the slope there is 3*d*/(2*L*). Iterate the point of support along the circular heel's normal. The span beyond that point is unloaded and follows the end tangent. Use the same 32 free sections for rendering, collision checks and reset in both directions. The seated DTK 17 centreline still has a mean residual of 0.95 px at five marks.

The [exported mesh check](evidence/minute_jumper.py) includes the 513 pitch samples as well as the previous control and reset poses. Across 656 distinct positions the clamp stays fixed, the end moves 0.010594 model mm and the largest incremental centreline strain is 0.00000434. The heel gap stays between 0.006000 and 0.006055 model mm. The moment arm remains positive throughout. A rigid blade fails the stationary clamp and moving tip checks.

The fixed root is an inferred boundary condition. The seated shape already includes any preload. It cannot tell us the unloaded curvature, whether the hidden root is staked, or the force on the shoe. To test the bend, compare the blade at rest and at the tooth crest with the clamp and heel in the same focal plane. This check concerns the jumper after release. It supplies no radial restraint for the pickup.

## Interruption after release

Start at 54 ms and pull the crown at 59,680 ms. At full pull (60,000 ms), the runner has travelled 359.573031 beats and the counter has covered 0.814436 pitch. The previous animation held the counter there indefinitely. Starting with just 60 s of reserve produced the same stall without touching the crown. The existing free-jumper curve had been timed from additional escape releases.

Allow the jumper to use the remaining fraction of that illustrative beat after the train stops. The example reaches 0.928292 pitch at 30 ms after interruption and one pitch after about 71 ms. The runner, barrel and recorded time hold still. Half a pitch or less stays on the finger. An explicit pause freezes the spring as well. The tests compare a single frame through the stop with short advances, a pause, restart and a second minute. This uses the existing assumed release point and duration. The service photographs do not resolve either.

[Check the exported nose and transfer](evidence/pickup_seat.py) with the staff held at 62 positions partway through the last release. In 4,030 samples through the remaining step, their separation spans 0.000302–0.152203 model mm without sliding the finger. Five starts still lie within 0.0006 of the loaded flank. Every later sample at those stops opens a larger gap. This verifies clearance along the prescribed path. The missing radial reaction at 035 is still required for the initial lift.

### Can a queued wind hold the jumper?

Start 54 ms after zero with one minute of reserve. Pull at 59.680 s and push back at exactly 60 s as the reserve runs out. Compare the counter with and without a winding turn requested at insertion. The winding dogs still have to seat. Until then, the train has the same zero reserve and the finger has the same position in both runs.

Previously the requested turn also suspended free settlement. At 100 ms the counter stayed at 0.814436 pitch instead of finishing the minute. A queued turn now prevents automatic pause while the stem returns. Only the time after the last available release goes to the free jumper. A counter held at the crest stays there. No extra work or release is assigned to the train.

[Repeat the comparison](evidence/empty_wind.mjs) on both sides of release and at the crest, at five speeds with direct advance and three display rates. Include stops and two reversals that cancel the wind. The old clock disagrees with its unqueued control in 464 of 960 trials. The new one agrees throughout to within 0.000000000001 pitch. This checks event order in the prescribed settling curve. It supplies no force to retract the pickup.

```sh
node scripts/moonwatch/evidence/empty_wind.mjs
```

### Does the rendered hand follow the released jumper?

After #456 the model could complete the step during a crown pull while the viewer reused the last frame. The escape count, crown position, pusher stroke and clutch were all stationary. The [WebGL check](evidence/held_frame.mjs) holds the camera and view object fixed and reads the minute hand and counter from the scene after each screen render. With 360 releases throughout, both used to stay at 0.814436 pitch. Including the spring's remaining travel in the redraw decision gives 0.894198 at 20 ms, 0.957028 at 40 ms and 1 at 80 ms. At 120 ms the seated frame is reused. The independent visual test uses the same clock for both viewers.

A complete reset can also fit between two frames with a stationary train. Stop partway through pickup at 59 s. With no more releases, draw the watch before pressing Reset and again 300 ms later. The old viewer kept the counter at 0.157624 pitch even though the clock had reached zero. Repeat after automatic reserve exhaustion and then insert a full start and stop after the reset. In that last case the status also returns to Stopped. The viewer now checks the recorder status and the recorded travel when the train is stationary. In all three cases the sweep, minute hand, counter, transfer, hammer and brake match the new pose on the first draw. The rear shadow refreshes once and a second draw reuses the frame.

Run after `yarn moonwatch:pack` with Playwright Chromium or set `CHROMIUM_PATH` to the local executable. Pass the previous `viewer.ts` as an optional argument to reproduce the stale hand.

```sh
node scripts/moonwatch/evidence/held_frame.mjs
```

## A stationary runner between beats

A fractional clutch entry exposes the same interruption during ordinary running. Start at 54 ms with the balance running. At 60 s the finger locks at 359.573031° and the minute counter is already past the crest. In #454, pulling the crown to reach full travel at precisely that lock allowed the counter to finish. Leaving the crown alone held the counter at 0.814436 pitch for the full 160 ms lock. The same finger position cannot account for the two different outcomes. In the #454 mesh the outgoing transfer tooth at that position was already 0.114434 model mm clear of the finger.

![Identical underside views of the finger, transfer, jumper and counter at 60.075 s](evidence/3861-review/minute-dwell.png)

Once past the crest at lock, allow the jumper to use elapsed time on the existing settling curve. Retain the farther of the free and driven positions so that a new impulse cannot push a second time or rewind the counter. If a frame spans several beats, only the last lock can leave an unfinished step. Count its duration from the lock, including a frame that ends in recoil. A finger exactly at the crest still waits. The runner angle, sweep, clutch, time and train energy calculation are unchanged.

[Replay the lock](evidence/pickup_dwell.py) at 124 starts across both impulse types, each paired with a full pull at the same instant. Compare 65 positions in the lock and follow another 128 through recoil and release. In #454 the worst difference was 0.498093 pitch. The revised paths agree to within 0.000000001 rad on the counter, transfer, jumper and finger. At 110 starts the counter finishes before unlocking. The other 14 have less free travel by the time the next impulse starts. All 124 reach a single pitch by the next lock. None of the 23,932 sampled running poses intersect the transfer. The smallest nose gap is 0.000302 model mm.

For each locked runner, also check the entire interval of transfer angles between the first and last lock samples. Subtract the maximum travel of a transfer vertex from the midpoint gap and bisect inconclusive intervals. All 312 resulting intervals have a positive lower bound, at least 0.00002379 model mm. The next impulse is sampled.

This establishes that the exported teeth have room to follow the assigned motion. The 71.2 ms finish for the illustrated start comes from the existing interpolation. An underside high-speed recording synchronized to escapement lock and the jumper crest would be needed to measure the actual duration.

## Stopping exactly on the crest after a long run

Engage and disengage the coupling at the same fractional impulse angle 359 beats apart. The finger should hold the counter at half a pitch. An actual advance past the crest should let the jumper finish. In #456 repeated additions of small frame intervals to hours of elapsed beats could move the stop across this boundary. At one hour, even a 24 Hz replay at impulse phase 0.964 could release a full minute while a single advance held half.

Carry the rounding remainder of each addition into the next running interval. This preserves time through a pause, stop or crown pull. At exhaustion discard the portion beyond the available wind. The tooth profile, spring curve and release threshold are unchanged.

[Compare display rates](evidence/pickup_stops.mjs) of 24, 30, 60, 90, 120 and 144 Hz with single advances. Over 1,254 trials through hour 49, the number of differences larger than a tenth of a pitch falls from 408 to zero. Over another 3,240 comparisons including repeated resumes, full pulls and stops 1 microsecond either side of the target, it falls from 450 to zero. The largest remaining difference is below 1.4 × 10⁻¹³ pitch. This is agreement at identical input timestamps. Constructing many nominally equal intervals in floating point can still put the specified stop just beyond the crest.

```sh
node scripts/moonwatch/evidence/pickup_stops.mjs
```

## Inspecting the crest after a long session

At 900× the remaining fraction of an impulse may be too short to add accurately to the browser timestamp. Start after 24 hours at impulse phase 0.962, select 900× one second later, then inspect the next minute. The first press used to stop at 358.999999793 beats. Further presses tried to reach the same crest and never offered “Finish the step”.

Advance both inspection controls by the computed duration, retaining the current display timestamp. The normal clutch, queued presses, reserve and release calculations still run. The [inspection replay](evidence/inspection.mjs) compares 200 engagement phases at seven session ages and all five speeds. Of 7,000 first presses, 570 missed the halfway indication. Of the second presses, 388 failed to finish the step. Both counts fall to zero with the original thresholds. The largest remaining error at the crest is below 0.00000000005 pitch.

```sh
node scripts/moonwatch/evidence/inspection.mjs
```

## Playback and contact checks

- [Frame cadence](evidence/pickup_cadence.mjs) covers all five playback rates, nine start beats and 49 fractional entries. Compare the four rotating members at 131 times spanning the next minute change. The worst difference between single and subdivided frames is below 0.000000000002 rad. Check the complete turns at laps 1, 2, 30, 719 and 720 from actual engagement.
- In the [new phase tests](../../src/features/moonwatch/__tests__/mechanism.test.ts), stop at beats 353 through 359 for each of nine whole-beat starts. The 160-tooth rim repeats its relative phase every nine beats. Resume at a different phase, cross the first, second and thirtieth laps, reset and complete a fresh lap. At 30 minutes the transfer retains half a turn through reset.
- A second set of 45 starts places engagement inside the release window. Compare one, two and 30 full runner turns from tooth entry. A full lap advances the transfer by −18° and the counter by +12°. The event is measured at the shaft, independently of the time taken to close the clutch.
- The triangle check bounds continuous bar clearance over the first 352° with the transfer held at home. For an interval of width Δ, no vertex can move more than 2R sin(Δ/4) from its midpoint position. Subtract that distance from the gap and subdivide until the bound is positive. Seventeen intervals suffice, with minimum bound 0.000631 model mm. Holding the transfer through 353° causes interference. This verifies the approach of the prescribed bar, separately from the seated drive trial.
- Across 1,028 samples bracketing the two high points in both return directions, the 978 moving poses keep the exported cam within 0.0000014 model mm of the hammer face. Rotating the hammer by 0.000001 rad clears every moving pose in one direction and obstructs it in the other. Replaying these revised angles against the 74bd398 GLB misses the inward probe, exposing the old facet gap.
- The existing [seat test](evidence/pickup_seat.py) exercises seven recoil and return sequences and 1,005 reset poses. Suppressing the withdrawal jams all 31 poses where it exceeds 0.018 model mm. The contact checks do not calculate torque, restitution, preload or angular acceleration.

Run from the repository root with the [assembly dependencies](README.md), SciPy and Pillow. The photograph is optional. The extraction below selects the exact audit JPEG without re-encoding it.

```sh
python scripts/moonwatch/evidence/minute_jumper.py
python scripts/moonwatch/evidence/pickup_drive.py
python scripts/moonwatch/evidence/pickup_chain.py
python scripts/moonwatch/evidence/pickup_seat.py
python scripts/moonwatch/evidence/pickup_dwell.py
node scripts/moonwatch/evidence/pickup_cadence.mjs
python scripts/moonwatch/evidence/pickup_limits.py
python scripts/moonwatch/evidence/pickup.py > /tmp/pickup.csv
pdfimages -f 13 -l 13 -j "$AUDIT" /tmp/p13
python scripts/moonwatch/evidence/minute_crowns.py /tmp/p13-000.jpg
python scripts/moonwatch/evidence/pickup_limits.py --photo /tmp/p13-002.jpg
yarn jest --runInBand --watchman=false src/features/moonwatch/__tests__/mechanism.test.ts
```

## Reset clearance at the flat transfer tips

The 20-leaf transfer has a straight chord between the outer corners of each tooth. Through #454 the reset path treated the space between those corners as a circular arc. Where a tooth passed the nose this withdrew the pickup by up to 0.000620 model mm too much. The revised solver projects the nose center onto the finite chord. Outside the chord it uses the nearest endpoint. The analytic nose radius of 0.055 includes the bevel. The numerical guard remains 0.0003. Forward drive, release timing and the prescribed maximum stroke of 0.019 are unchanged. A [separate trial with rounded transfer teeth](TRANSFER-CROWNS.md) loses drive before the jumper crest.

[Check the reachable faces](evidence/pickup_seat.py) at any relative angle. The nose centre stays at least 1.689956 model mm from the transfer axis. Expand all 320 exported outer edges by the nominal 0.055 radius and 0.0003 guard. A closest point inside a segment lies on its perpendicular. The radial maximum of each parallel offset therefore occurs at an endpoint. Include both normals and grant each lower vertex the full guard disk. Below the 20 tip chords, the offsets reach at most 1.684076 and the vertex disks 1.648141. Only the tip chords and their corners can touch the guarded nose. This bound concerns the circular nose used in the control law.

![Same section at mid-reset, plus the actual gaps at the 56 withdrawn poses](evidence/3861-review/pickup-reset.png)

Measure the gap between the actual exported triangles during withdrawal, including the tessellated nose. The [seat test](evidence/pickup_seat.py) preserves all 1,005 original poses across five resets. The additional sequence at minute 16 contains all 201 original poses of that reset.

| Sample                            | Withdrawn poses | #454 gap, model mm | Current gap, model mm |
| --------------------------------- | --------------: | -----------------: | --------------------: |
| Five resets at 200 intervals each |              56 |  0.000313–0.001098 |     0.000300–0.000302 |
| Minute 16 at 2,000 intervals      |             161 |  0.000259–0.000881 |     0.000300–0.000302 |

All 31 original jam probes still intersect if withdrawal is disabled. The peak **between** the original probes matters because each corner now gives a short local maximum. The five coarse paths reach 0.018948. The denser path reaches 0.018987, preserving the earlier 0.01897–0.01901 witness for the [all-angle bypass](evidence/pickup_drive.py). The [mechanism tests](../../src/features/moonwatch/__tests__/mechanism.test.ts) independently check every segment of the generated outline for both return directions. On #454 their first failing analytic gaps were 0.000739 and 0.000753. The revised gaps are within 0.0000005 of the 0.0003 guard.

## Can the tooth or fork return the finger?

[Track a reset](evidence/pickup_fork.py) from 16 minutes plus 355 beats over 2,000 intervals of hammer travel. The minute heart starts back while the seconds heart waits. During thirteen crossings, the runner, seconds heart and pickup remain at −5° while the pickup slides in and out. The sampled peak withdrawals range from 0.018658 to 0.018987 model mm. The display therefore requires at least 0.24590 model mm of cumulative outward travel **with the runner stationary**.

Two bounds restrict what could drive that motion.

- Across the full height of the nose, the transfer has vertical walls. Project the triangles of the nose onto that plane. At any transfer angle all wheel points are more than 2.29209 model mm from the runner axis. Withdrawing the finger reduces every vertex radius. Only 100 edges of the centered outline can ever reach the wheel. The least inward component of a unit normal reaction on those edges is 0.649510. The same lower bound applies at their shared corners, where the normal lies between adjacent normals. For a normal with inward component _c_, the largest outward friction component per unit normal force is μ√(1 − *c*²). Even the most favorable direction would require a coefficient above **0.85422** for the tooth alone to push the finger outward. This is a necessary bound, with no claim about actual lubrication.
- The stationary fork ends 0.003 model mm below the collar. Even if preload closed that gap, pure outward translation during a stationary reset would produce **inward** sliding friction everywhere the two faces touch. This sign is independent of pressure distribution. The same applies at a stationary backing. Neither sliding interface supplies work for that return.

The fork could help during rotation. In a separate trial, close the gap, assume uniform pressure and hold the radial position fixed. Intersect the two exported fork faces with the underside of the rotating collar. Integrate the opposing local direction (y, −x) / r over both patches. At the 63 displayed loaded poses, 40.1–43.5% of the summed local friction acts outward during forward rotation. Reverse rotation at the same angle reverses that component. Sampling the centered collar every degree over a full turn gives −52.6% to +52.6%. The true preload, contact patch and relative speeds are unknown.

This drag does not select the center. Holding the displayed angles and moving the nose out until the tooth gap reaches 0.0000001 model mm takes just 0.000320–0.000465 model mm. Solving every staff vertex against every slot plane gives an outward stop at 0.025 model mm. That pose intersects the held tooth in all 63 cases. A positive return, a different geometry or another source of stored energy remains to be identified. A stationary reset with a view of the underside would distinguish repeated withdrawal from remaining retracted while successive teeth pass.

## Could a different runner phase align the gray shoulder?

[Fit only the remote rim](evidence/pickup_profile.py) in DTK 19. Hold out the two ends of the original shoulder interval, 20 and 48 px below the reference with the long staff pointing right. Read those edges on the original audit JPEG, using the earlier 800 × 450 coordinate scale. This test leaves the orientation of the bar completely free. The two openings, rib and heart play no part in this registration.

Allow the staff to occupy only its inscribed disk and the slot to fill its enclosing circle. This overestimates radial freedom to 0.081 model mm. With the available lateral clearance included, the bar fits inside a strip 0.11060 wide about a line through the staff, with maximum reach 2.39180. Give both landmarks the most favorable depth independently, down to Z 2.287 where the collar reaches the fork.

The rim tilt and each edge's projected displacement along the shaft give a minimum in-plane depth toward the camera. The upper landmark therefore has a maximum azimuth. The lower landmark's transverse position and the reach limit give a minimum azimuth. Subtract the angular allowance for the half-width of the bar at each depth. A positive remainder rules out a common bar direction.

| Edge allowance in both coordinates | Remaining angular mismatch | Extra axial shift needed to remove this bound |
| ---------------------------------- | -------------------------: | --------------------------------------------: |
| ±2 px                              |                 4.94–6.34° |                        0.0609–0.1044 model mm |
| ±3 px                              |                 1.56–3.57° |                        0.0182–0.0582 model mm |

These ranges cover 32 roll, contrast and web thickness choices on one image. The two points cannot both belong to the present bar at its modeled height under this local orthographic projection. Unknown depth in the loose assembly, perspective and lens distortion limit the inference. Removing the bound would still leave the full outline to check. The shoulder could include several parts, and this view does not identify a hidden spring or guide.

Run from the repository root with the assembly dependencies, SciPy and Shapely 2. The photo check also needs Pillow and the existing page 13 extraction.

```sh
python scripts/moonwatch/evidence/pickup_fork.py
python scripts/moonwatch/evidence/pickup_profile.py /tmp/p13-002.jpg
```
