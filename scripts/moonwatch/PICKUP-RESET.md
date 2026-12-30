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

## Could the existing bar flex instead of sliding on reset?

[Measure the collar, bar and transfer](evidence/pickup_flex.py) at the held −5° reset. Even granting ±0.1° of yaw and all 0.000625 model mm of lateral play, radial alignment with a tooth corner still demands at least **0.01861 mm** of shortening for a straight coplanar finger. The exposed bar runs 1.64580 mm from the collar to the nose center. Compressing that length by the displayed 0.018987 mm would require **1.154%** mean strain.

### A conditional elastic equilibrium

Treat the exposed bar as a uniform planar beam continuous with the collar. Allow the existing staff flats to hold by static friction. Use the rounded nose without the display guard, frictionless tooth contact, linear elastic strain and finite rotations. Measure the bevelled cross section from triangles. Its area is 0.0147092 mm² and its in-plane second moment is 0.0000145895 mm⁴. The modulus cancels when the normal force is expressed as _k_ = _F L² / EI_. There is no chosen metal or assumed spring preload.

Solve axial compression and moment balance together at the incoming corner, along the flat and around the outgoing corner. Repeat in both directions with opposite flats seated. Check each sampled contact against all 320 tooth segments and compare the root curvature with the moment of the nose reaction. Positive bend follows the transfer during the thirteen stationary crossings.

| Sampled quantity                                | Positive bend | Reverse bend |
| ----------------------------------------------- | ------------: | -----------: |
| Peak absolute fiber strain                      |        0.980% |       0.936% |
| Peak transverse displacement, model mm          |       0.16552 |      0.15784 |
| Minimum static coefficient on reaching the flat |        0.5500 |       0.5392 |
| Force parameter _k_ at the trailing turn        |       1.90955 |      1.85897 |

The outgoing contact reaches a maximum wheel angle. Raising _k_ to 2.4 then **reverses** the equilibrium angle by 0.0171° or 0.0203°. At the maximum, no coefficient below 0.68257 can balance the two seated flats. That limit is the ratio of their lever arms. Above it the two friction cones admit opposing internal forces. Their magnitudes and the actual coefficient are unknown.

### Can the bend release?

Hold the transfer fixed at this turning point. Reduce tangent angles and axial strains together toward zero. That direct path cuts into the outgoing tooth by 0.000718 mm, or 0.000689 in reverse.

Next test a path around the same corner. Vary the bearing from the corner to the nose center through 0.2 radian toward release. At 41 positions solve for a beam shape with that endpoint. Integrated strain energy decreases at every sample, from 0.01555 to 0.01445 in units of _EI/L_ for the positive bend and from 0.01413 to 0.01304 in reverse. Reducing all tangent angles and axial strains together from there decreases energy quadratically. All 256 subsequent samples clear the tooth in both directions. The sweep angle is a trial. The endpoint constraint here selects possible shapes only. Its force multipliers do not represent measured contact forces.

Doubling the force and chord grids and tightening the equilibrium residual from 0.00000001 to 0.000000002 changes peak strain by less than 0.000000000001 and peak displacement by less than 0.0000013. The modeled nose is smooth here. The small angular reversals are sensitive to local normals, which differ by about half a degree on the [faceted cap](evidence/pickup_fork.py).

A path with decreasing elastic energy exists in these samples. Following the static equilibria alone cannot carry an advancing wheel through the turn. The test leaves slip, out-of-plane bending, simultaneous wheel motion and snap dynamics unresolved. A free collar can still yield before the bar has to bend. The bar starts straight at zero load. With no force across the 63 seated gaps this mechanism cannot initiate the lift. A high-speed underside view resolving about 0.16 mm of lateral tip motion separately from 0.019 mm of collar translation, plus the unloaded bar section and elastic limit, would test this interpretation.

```sh
python scripts/moonwatch/evidence/pickup_flex.py
```

## Can the staff itself withdraw?

[Section the assembled stack](evidence/pickup_play.py) assuming the runner stays in its straight journals. In a bore bounded by radius _R_, some staff vertex of radius at least _r_ lies within angle _d_ of the displacement direction. The largest possible offset is bounded by √(*R*² − *r*² sin² _d_) − _r_ cos _d_. For an oblique cut, contract along the tilt direction to recover the original staff polygon. The bore still fits inside the same disk. Bound the sine of tilt from the contracted offsets at Z −3.00 and +3.84 divided by 6.84. Restore the secant factor and interpolate between the last narrow center bore at +1.27 and the ruby at +3.84.

With both axes fixed, the offset anywhere across the collar height is at most **0.01810 model mm** from concentric. The required peak is 0.018987. The minute hand has more clearance. The closer sweep socket moves with the staff.

Now allow the center, cannon and minute hand to move together. Freeze the train at sample 617 of 2000 on the 16-minute reset. At the collar midplane displace the staff and sweep by the displayed withdrawal. Tilt both assemblies 0.00085 radian toward the nominal axis at the upper jewel. With no center displacement the staff intersects the center pipe. Moving the center 0.0014 mm inward clears the pipe but hits the barrel teeth. Add 0.0011 mm perpendicular to the withdrawal, 90° counterclockwise from it. All twelve tested pairs clear by at least 0.000238 mm, including the two center meshes and the upper jewel.

These are local clearance trials at one pose. The offsets are trial values. The calculation leaves the runner web, heart, brake, reset forces and return path unresolved. Movement of the transfer or an initial eccentricity also changes the comparison.

```sh
python scripts/moonwatch/evidence/pickup_play.py
```
