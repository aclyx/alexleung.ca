# Does the sweep have to stand still during reset?

The [held reset](PICKUP-LAP.md#can-the-collar-rock-independently-on-the-staff) needs clearance at thirteen successive teeth. The animation withdraws the finger and returns it thirteen times. A moving sweep changes that conclusion. The minute hammer can drive the sweep toward zero through the transfer and a centered pickup in one direction. In the other direction the same proposal encounters a tooth on the way back.

Start the chronograph at zero, stop at 355 beats into minute 16 or 6, then reset 350 ms later. The sweep is at −5° either way. Use the exported triangles, the existing hammer stroke and fixed gear axes. Positive angles are counterclockwise in the model. Distances are in model mm. The trials below change no playback, add no joint and leave the [63 loaded misses](PICKUP-LAP.md) open.

## Minute 16 · Can the first tooth carry the sweep toward zero?

[Release the sweep](evidence/pickup_forward.py). Its brake has lifted and its clutch is clear. Assume the transfer is still on the flank that drove the counter, 0.15387° clockwise of the displayed position. This leaves 0.000886 to the nose when the pickup leads the staff by 0.09516°, on the flats that would drive it forward. Using the displayed transfer angle with that pickup lead intersects the tooth. The initial seating is consequential and unverified.

Hold the transfer while the counter takes up 0.20575° of play. Then let the counter drive the transfer on the opposite flank. Between 30.5% and 31.5% reset progress, the sampled positions of this flank bracket the entire stroke below. Even allowing any rim angle and every heart angle from −5° to zero, minimum clearances in 21 samples exceed 0.682 to the seconds hammer, 0.200 to the brake shoe and 0.109 to the coupling.

Locate first contact. Exclude an earlier collision to 0.000001 rad by bounding the arc swept by every transfer vertex. Solve 257 successive contacts of the same corner against the bar while increasing the pickup angle. In the reflected slot frame resolve normal load at the tip into compression and friction on the two staff flats. Use a frictionless nose and the same [static balance test](evidence/pickup_lap.py) as for the forward lift.

| Quantity                                       |     Entry |  Tangency |
| ---------------------------------------------- | --------: | --------: |
| Transfer travel clockwise from displayed start | 12.14290° | 20.01086° |
| Pickup angle                                   | −4.90484° | −0.02871° |
| Sweep angle                                    | −5.00000° | −0.12387° |
| Moment arm on pickup                           |  +1.66263 |  +0.44034 |
| Opposing arm on transfer                       |  +1.24783 |   0.00000 |
| Minimum static coefficient at flats            |   0.07269 |   0.38451 |

Both angles advance monotonically in these samples. At tangency the tooth reaction passes through the transfer axis. The projected bar then clears the largest tooth circle. The excess is only 0.000000014 at a numerical contact gap of 0.000000095. This is marginal even in the model. The next teeth could pass the stationary bar. The remaining staff motion to zero fits within the collar play.

This is a local path with a specific initial seating. A recording showing the sweep move nearly five degrees before the seconds hammer arrives could test it. There is no measured holding friction, inertia or runner resistance. The test cannot predict that a free sweep will follow the calculated path, remain at tangency or reach the same post-reset registration.

## Minute 6 · Can the hand come back the other way?

[Reverse the transfer](evidence/pickup_reverse.py). There is initially room for it to drive a centered pickup clockwise. At ten contacts from −5° to −9.5° the pickup moment arm is negative, between −1.716 and −0.934. If momentum takes the pickup to −9.75°, the gap to the entire swept transfer circle is 0.000273. The return of the seconds hammer changes the result.

Follow the outer corner nearest the staff at −18° of transfer angle. Compute its bearing in the frame of the nominal pickup slot. Find both allowable transfer flanks by seating the counter. Test the limiting heart angles against the actual hammer faces, bracketing contact by ±0.000001 rad.

| Reset progress |       Transfer range |     Corner bearing | Lowest seconds angle |
| -------------- | -------------------: | -----------------: | -------------------: |
| 52.2%          | −20.471° to −20.153° | −3.180° to −2.952° |             −11.640° |
| 53.9%          | −13.625° to −13.314° | −8.098° to −7.877° |              −7.193° |

Assume the pickup has stayed on the clockwise side of this corner through the first row. In particular a sweep that has stayed at −5° or moved clockwise qualifies, even granting 0.11° of angular play. By the second row, the hammer forces the pickup onto the other side. A continuous motion must bring the corner onto the slot axis at least once. The counter stays between the two tabulated counter poses on the reset stroke. Throughout that interval the transfer cannot pass −21° or −12.9° without striking the counter. Check both barriers in 160 intervals and subtract the worst travel between samples. The remaining penetrations exceed 0.0120 and 0.0090 respectively.

### How much return does the next minute need?

Over this interval the corner’s squared radius about the staff is convex. Its maximum is at an endpoint, giving a radial distance at most 2.302501. Use the [inclined collar bounds](evidence/pickup_rock.py). The midplane of the tip stays within the height of the wheel. Even after lateral play and projection loss, an inscribed disk would cover the corner at alignment unless the collar withdraws at least **0.008154**.

Now seat the next half pitch on the forward driving flank. The closest tooth is 2.308762 from the staff. Give the sweep any angle, all the transverse and tilt allowances and a further 0.0006 of proximity. The collar may still be at most 0.004094 inward. Keeping the full withdrawal leaves a gap of at least 0.004661 before the proximity allowance. The next minute therefore needs **at least 0.00406 outward recovery** in this trial, even with arbitrary timing.

The result assumes a rigid bar, no skipped teeth, the measured hammer limits and a counter driven to its crest by the finger. An earlier independent movement across the corner, an elastic bar, impact or an alternative motion of the hearts would need a separate test. There is still no demonstrated force to return a sliding collar.

```sh
python scripts/moonwatch/evidence/pickup_forward.py
python scripts/moonwatch/evidence/pickup_reverse.py
```
