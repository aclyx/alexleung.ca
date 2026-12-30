# Does the photographed phase explain the minute step?

There is evidence for a small change in the angular position of the transfer teeth relative to the hand at zero. A reset from one side and a reset from the other give **different outcomes** even after that change. The viewer keeps its existing tooth phase. These calculations use the [new port geometry](PICKUP-SEAT.md#clock-the-port-from-the-rim) and [actual carrier entry trials](PICKUP-LAP.md#which-space-can-the-yielding-carrier-actually-enter).

## Direct measurement at the hammer

[Fit the tips at 07:01](evidence/transfer_clock.py) in the [second service](https://www.bilibili.com/video/BV1dUZ4B2EYr/?t=421). As in the port check, estimate tilt with the runner ellipse. Set camera roll from the two raised staff ends. Assume they are at equal height and the hammer is seated. Read both exported tooth phases by taking the circular mean of the highest points modulo one pitch. In each image fit allow the radius, center and orientation of each gear to vary independently. This leaves axial offsets free to translate the two image centers under scaled orthography. Neither the port nor the staff center locates the transfer axis.

- On 36 choices of color threshold and near-peak band the transfer would turn **+1.79° to +2.32°** from the current model. Fit without teeth 12 and 13 under the port. Holding the fitted centers and scales, a +2° turn reduces the median errors at those two peaks from 2.73 and 2.12 px to 1.01 and 0.80 px. One reading on tooth 12 still misses by 5.68 px. The port edge obscures part of that tooth.
- On 17 counter tips and nine choices of threshold and near-peak band the counter would turn **−1.34° to −1.09°**. At a fixed line of centers the 30 to 20 ratio would imply +1.63° to +2.01° on the transfer. Taking the fitted centers themselves as a baseline changes the inferred camera angle by −0.49° to +0.48°.

These are sensitivities to image processing on one compressed frame. They do not include a full camera calibration, optical distortion, gearing backlash, the precise seating of the hammer or the height of the edges catching the light. The loose transfer in dtK 19 can help with profile but supplies no phase at rest.

### Can either spot actually fall on the exported transfer?

The small residuals above allow the fitted centers and radii to move. Restore the two model axes and the measured depth of each rim. Let a full disk of radius 1.65366 mm replace the transfer, so every rotation of all its teeth is included. The two held-out gold points are above the disk center in the rectified frame. The highest cut of the transfer is the most favorable. Moving farther down the staff only increases the miss.

Use the local ellipse correction and the roll from the two staffs. Compare scale from the port distance (38.92–39.01 px per model mm) with scale from the staffs (38.21). The table gives the smallest radial shortfall separately over all 36 image fits at the staff scale, which gives these points the greatest reach. Negative means the projection is inside the generous disk.

| Depth from assumed rim registration plane to top of transfer | First point | Second point |
| ------------------------------------------------------------ | ----------: | -----------: |
| 0.320 mm, top of web at drawn heights                        |     0.07723 |      0.06908 |
| 0.218 mm, bottom of web at drawn heights                     |     0.04588 |      0.02455 |
| 0.13716 mm, bottom with full opposed endshake                |     0.02198 |     −0.01025 |

At the lower end of the port scale, even that last trial gives 0.06360 and 0.03115 mm shortfall. The test ignores obstruction by the port wall, finger, posts and backing. Neither rotating the transfer nor adjusting the hole can move a point beyond this disk.

This is a discrepancy under the selected camera. At the most favorable settings the first gap is less than a pixel. The upper bridge is off in this frame, so installed endshake is a sensitivity test. The limits do not apply to a tilted loose arbor. A head-on image with a scale followed by the same view with the bridge lifted could separate axis position, seating depth and tooth radius. Enlarging the teeth solely to span this projected gap would also change the mesh and the clearance on reset.

### A check on the exposed flanks

[Read the first harmonic](evidence/counter_bearing.py) of the yellow surface within each exposed tooth sector. Keep the windows fixed at the original GLB phases and use radii from 88–95%, 90–97% or 92–98% of the approximate tip circle. Repeat with three color measures. Refit the center for each proposed phase on alternating teeth and score the others, then swap. Each entry below is the median of nine held-out median absolute errors in degrees, using the full three-point calibration for the two installed views.

| Source and wheel                   | Original | +2° transfer | +3° transfer |
| ---------------------------------- | -------: | -----------: | -----------: |
| 07:01 transfer                     |     1.25 |         0.66 |         1.23 |
| 07:01 counter                      |     0.79 |         0.53 |         1.13 |
| [Upright](CASEBACK-FIT.md) counter |     0.85 |         0.33 |         0.15 |
| [Uncased](CASEBACK-FIT.md) counter |     0.90 |         0.29 |         0.13 |

The trial counter shifts are −1⅓° and −2°. In the service frame the separately fitted transfer shifts +1.48 to +1.95° and counter −0.94 to −0.71°. Subtract the latter from the former and multiply by 3/5 to cancel a shared zero-angle error assuming ideal meshing. Across 81 combinations that gives +1.31 to +1.74° on the transfer.

In the other two views, use the two large jewels and the north fitting as in [the jumper check](evidence/minute_jumper.py). Repeat with the skew term suppressed. The upright counter gives −2.10 to −1.98° and uncased −2.04 to −1.85°. Converting them as if seated and linked would imply +2.78 to +3.15° on the transfer.

This conversion assumes that the line of centers matches the model. If that line turns through Δa, the ideal mesh requires ΔT = −1.5 ΔC + 2.5 Δa. Test the [held-out transfer jewel picks](CHRONOGRAPH-AUDIT.md#assembled-positions) against the three-point fits. They give Δa of −0.76° upright and +0.20° uncased. The median implied transfer shifts would then be +1.11° and +3.35°, respectively. This is sensitivity to registration. Neither view establishes hammer seating, flank loading or exact pitch registration. A degree at these tooth radii spans only 0.77–1.68 px. Mixed highlights, tooth sidewalls, lens distortion and depth differences between registration points matter. The three views favor the same direction. Selecting an exact phase from them would overstate the evidence.

```sh
python scripts/moonwatch/evidence/counter_bearing.py /path/to/06.png /path/to/04.jpg /tmp/ref-040.jpg
```

## Seat the whole drive

Try +2° and +3° on the transfer with a corresponding −1⅓° and −2° on the counter. Hold both arbors in place. Keep the staff, hand, heart and finger at their previous registration. Change the counter's relationship to its heart in this trial and grant the jumper a corresponding change of seat. Leaving the jumper untouched would not give the new valley. The two photographs with the bridge lifted do not show this interface.

First keep playback's counter reading at each of nine start phases and seven beats from 353 through 359. Load the fourth, coupling, web, staff, finger, transfer and counter contacts. Use playback's choice of web tooth. Count collisions, small positive gaps up to 0.0006 mm and larger misses separately. A small positive gap says nothing about the direction of the next force.

| Change at transfer | Centered, clash / near / clear | Extended, clash / near / clear |
| ------------------ | -----------------------------: | -----------------------------: |
| None               |                     0 / 0 / 63 |                     0 / 0 / 63 |
| +2°                |                     1 / 0 / 62 |                    12 / 0 / 51 |
| +3°                |                    19 / 1 / 43 |                    31 / 1 / 31 |

Next let the counter timing change. For each trial take the crest at 0.503599 pitch on the nominal pivot, then 0.522482 on the [seated journal](PICKUP-CYCLE.md#is-the-straight-leaf-angle-fixed-by-the-seat). Put the transfer on the loaded flank at each of those counter positions. Find the incoming nose contact, check the negative moment on the transfer, and advance another 0.00001 rad at fixed transfer to verify interference. Compare against a full **input** turn. The held position of the sweep hand can lag a turn of the fourth. A late lift by this test does not imply a skipped step per revolution of the hand.

At full extension with the displayed tooth choice, the +2° shift helps seven of nine starts reach the nominal crest, up from one. The seated journal gives six, up from zero. A local solve at the slowest start would require +2.49804° or +2.83793° respectively just to reach the crest. The +3° trial reaches both crests for all nine. This calculation still grants the initial choice of web tooth.

### After a yielded entry

Use the actual tooth choices from the [36 carrier entries](evidence/pickup_nine.py), including the temporary separation of the fourth on recoil and the unmeasured holding torque. Check the incoming angle at the outer stop. Each cell gives the number of starts reaching the crest on the fixed and seated pivot, in that order. For the first two columns the reset starts 5° either side of twelve, and the web stays stationary until a staff flat pushes it.

| Transfer | From −5°, trailing | From +5°, leading | Centered web | Trial lead +1.45° |
| -------- | -----------------: | ----------------: | -----------: | ----------------: |
| Current  |              0 / 0 |             9 / 9 |        4 / 3 |             9 / 9 |
| +2°      |              0 / 0 |             9 / 9 |        9 / 9 |             9 / 9 |
| +3°      |              3 / 2 |             9 / 9 |        9 / 9 |             9 / 9 |

For example, +2° with the centered web leaves only 0.11137° spare on the seated pivot. The same test with the trailing wall falls short by as much as 2.38815°. The evidence does not select the successful initial web position. Changing the tooth phase alone would mask this dependency.

These are conditions for reaching the crest. They do not prove continued engagement, sustained reaction on the finger, enough energy for the jumper, a single step without bounce or automatic recovery. A decisive sequence would show the port, hand, fourth and transfer marks from the last running beat through both directions of reset and the first two pulses after restart. A view of the underside during the same sequence is needed to distinguish pressure, lost motion and radial restraint.

```sh
python scripts/moonwatch/evidence/transfer_clock.py /tmp/ref-040.jpg
```
