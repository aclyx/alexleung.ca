# Can drag on the runner return the minute pickup?

[The current runner spring](PICKUP-BEND.md) has a single flat U under the collar. Use the new measurements for calculations involving the pressure distribution. The earlier two-patch results below provide the comparison.

[Continue the stationary calculation through return and the next lift](PICKUP-CYCLE.md).

**There is a conditional route back to the outer end of the slot.** The fixed fork under the collar sweeps different portions of the rotating face. Near the end of a turn its drag can push the collar outward. The same friction that keeps the collar out under a passing tooth can also jam a stationary reset. The result depends on both the loading and the relative motion.

This calculation takes the pickup angle as its input. It leaves open [which tooth space the coupling selects](PICKUP-LAP.md). Seating all the forward contacts in the displayed space still leaves gaps of 0.043558 to 0.127655 model mm in all 63 loaded configurations. Setting the pickup to the displayed angle instead produces a coupling clash in all 63. A later or earlier contact with the transfer would also change the counter and jumper phases. No changes to the simulated counter motion follow from this trial.

## From fully withdrawn to the outer stop

Start at 310° with both forward flats seated. Grant continuous rotation, parallel axes, an axially closed [thrust path](RUNNER-THRUST.md), a backing turning with the staff and uniform pressure over the two actual fork patches. Grant one unit of axial compression. The GLB has running clearances. There is no measured force or spring rate. Neither a step in the viewer nor time spent stationary supplies the rotation in this calculation.

[Slide the collar](evidence/pickup_sliding.py) from −0.02498594 toward +0.02498594 model mm. The profile swept over all intermediate slides remains at least 0.03684 from either initial bank of the transfer through 350°. The loaded nose could first reach the transfer near 351.553° in the extended trial.

In rotating slot coordinates let X point outward and let v be the derivative of slide with respect to angle in radians. At positive angular speed the velocity relative to the fixed fork, divided by that speed, is (v − y, x). Integrate friction in the opposite direction over both contact patches. With r = hypot(x, y − v), the area integrals reduce to the following sums around the oriented boundaries, divided by the combined area.

- The normalized in-plane force is the negative line integral of r times (dx, dy).
- The moment about (0, v) is the negative line integral of r times (x dy − (y − v) dx) divided by three. Subtract v times the X force to refer it to the staff.

At each step solve the two tilt moments for the backing pressure centre, then balance the lateral force and torque with positive reactions on the two flats. The remaining outward force gives a scalar equation for v. During slip the two flats and backing exert inward friction. If the outward force at rest with these shears is nonpositive, try a static balance with reduced shear. This constructs an admissible sticking solution. It does not establish uniqueness.

The [backing check](evidence/backing_support.py) finds a common flat annulus from 0.38 to 0.58 through ±0.025 of motion. Two opposite 90° sectors can support any pressure centre up to 0.43840 from the axis. At a flat coefficient of 0.10 and a backing coefficient one tenth of the fork coefficient, all 1,107 trials across fork coefficients 0.10, 0.20 and 0.30 leave both sectors in compression. The smaller share exceeds 18.1%. This balances the collar. The reaction on the web and any bending of the loaded parts need separate measurements.

| Flat coefficient | Backing coefficient | Result at fork coefficient 0.20 |
| ---------------: | ------------------: | ------------------------------- |
|             0.10 |                   0 | Outer stop at 325.39234°        |
|             0.10 |                0.02 | Outer stop at 333.54314°        |
|             0.10 |                0.06 | Stays withdrawn                 |
|             0.15 |                   0 | +0.023544 at 350°               |
|             0.15 |                0.02 | −0.015005 at 350°               |
|          0.23256 |                   0 | Stays withdrawn                 |

Doubling the quadrature order from 16 to 32, tightening integration tolerances and reducing the step limit moved either arrival by less than 0.00001°. The 0.10/0.02 case also reached the stop from −0.019, zero and +0.019. These are sensitivity trials with unmeasured coefficients.

## After reaching the outward stop

`pickup_extended.py` checks the extended collar at +0.024986 mm. At the loaded angle only two flats and one face of the rounded end touch the staff. In slot coordinates that face pushes (−0.999628, −0.027269) with a +0.008195 mm moment arm about the staff. It can oppose outward fork drag. The reaction on the loaded nose points inward, so the end cannot hold it out on its own.

Assume uniform fork pressure, positive rotation and fork and flat friction coefficients of 0.20 and 0.10. After outward slip ends the backing co-rotates and may carry zero shear for any friction ratio. As a sensitivity check, also impose inward backing shear of 10% of the total fork friction. With unit axial compression, zero shear at the three staff contacts suffices in either case. Sampled flat loads are 0.23136–0.27774 and 0.26035–0.32018, end load 0.05612–0.10667 and required torque 0.09521–0.10185 mm per unit force. From 310° through 360° the lower bound on each load exceeds 0.04973. Balancing both tilt moments leaves over 0.13635 mm of pressure-centre reserve on the two backing sectors. The bounds include motion between 0.1° samples using the area swept by the fork perimeter and midpoint and trapezoid bounds on each boundary integral.

On the loaded flank, any additional compressive nose load can be balanced by adding a solution on the two flats alone, preserving the end reaction. This assumes normal contact with all side reactions at collar mid-height. The 145 sampled poses from first touch to jumper crest require 0.03824–0.07068 flat friction and another 1.69455–2.05172 mm of staff torque per unit nose force. Between poses the possible supporting vertices stay over 0.0065 mm inside the same transfer flank. Opposite signs of the two gap derivatives give a continuous contact, and the flat friction requirement stays below 0.071. The nose load can fall to zero at release. With the finger held, the gap to that supporting plane opens at over 0.8245 mm per radian of forward transfer rotation and all faces protruding beyond it stay more than 0.0375 mm away throughout the rest of the step.

Forcing a residual inward backing shear at zero nose load eventually defeats this construction. At the sampled angles the limit is 0.6063–0.7071 of total fork friction. Both flats saturate outward as the end unloads. The ratio describes an imposed shear at rest. The backing is free to carry less. The GLB still has axial gaps. These conditional force balances establish neither spring preload, available drive torque, engagement phase nor a dynamic handoff at the crest.

## Can the transfer push an extended pickup inward?

[Hold the sweep at −5°](evidence/pickup_retract.py) and give the collar the full +0.02498594 model mm extension. At the displayed stopped counter angle, a transfer vertex would already lie at least 0.00327 model mm inside the nose, even allowing the transfer its angular backlash and the collar 0.10° of yaw. A physically timed counter could have advanced farther before Stop.

Allow a different starting counter angle. Approach from a clear transfer position in each reset direction. At first touch, the minute 16 transfer turns clockwise and applies a positive moment to the pickup. The minute 6 transfer turns counterclockwise and applies a negative moment. Check the sign at both limits of the collar's angular play, then use the corresponding pair of staff corners. The minute 16 counter position lies within its reset arc. The minute 6 contact requires the counter to begin 0.201° beyond the displayed stop.

| Reset     | Pickup angle | Nose moment arm, model mm | Flat friction needed to hold without fork shear |
| --------- | -----------: | ------------------------: | ----------------------------------------------: |
| Minute 16 |    −4.90484° |                  +1.87599 |                                         0.05437 |
| Minute 6  |    −5.09516° |                  −1.88930 |                                         0.05316 |

With flat friction 0.10 **both starts self-lock in this trial**. For pure inward slip, friction on the flats, fork and backing points outward. Balance both forces and the moment about the staff under one unit of axial compression. At fork friction 0.20 and backing friction 0 or 0.02, the equations require a tensile tooth force in either direction. The tooth can only push.

Lower the flat coefficient and keep backing friction 0.02. These are required nose forces divided by the axial load, assuming the stationary sweep and purely radial motion. Each cell gives the entry value and the highest sampled value.

| Reset     | Flat friction 0.04 | Flat friction 0.05 |
| --------- | -----------------: | -----------------: |
| Minute 16 |      1.389 / 1.434 |      4.509 / 4.996 |
| Minute 6  |      1.652 / 1.717 |      6.948 / 8.126 |

At minute 16, one staff reaction turns tensile between slides −0.018343 and −0.018422 model mm. A different contact or motion would be needed before the limiting corner at −0.018699. At minute 6 both reactions stay compressive through the last approach sample. The first corner permits withdrawal to −0.01865895, within 0.00000006 of the all-angle tangency at −0.01865900. That difference is comparable to rounding of the exported teeth. It leaves no demonstrated positive margin. These calculations establish neither the available hammer force nor a passive return.

## Can the lower coefficients also carry the forward load?

[Check all 145 incoming stations](evidence/pickup_capacity.py) at the lower flat coefficients. Use the same unit compression and fork coefficient of 0.20. The reported load is the largest constant nose normal that can be supported at every sampled station with the stated shear. Apply the shear at the backing pressure centre. During outward slip the backing opposes outward motion. At rest the shear can have either sign. The rightmost column allows the backing to oppose inward motion.

| Flat coefficient | Arrives with backing coefficient 0.02 | Inward shear 0.02 | No shear | Outward shear 0.02 |
| ---------------: | ------------------------------------: | ----------------: | -------: | -----------------: |
|             0.04 |                              322.514° |             0.274 |    0.346 |              0.417 |
|             0.05 |                              323.446° |             0.434 |    0.541 |              0.648 |

For each flat coefficient μ let x and y be the positive extents of the two seated contact points in the slot frame. Dot the wrench (force X, force Y, moment) with (1, −μ²y/x, −μ/x). This vanishes on both limiting outward friction rays. It is nonpositive on the other rays and negative on the inward end reaction. Every negative projection of the nose load then gives an upper bound. The tightest occurs at 358.352°. Check it by solving for three nonnegative contact forces at zero load and the common limit, then increasing the load by 0.00001 to violate the bound at that station. Intermediate loads follow by linear interpolation. Side forces are still applied at mid-height. These sampled limits allow a different contact force at each station. They do not bound every possible time-varying load.

The two lower coefficients allow extension and a finite forward load. Reset may require several times that force. The hammer and going train are different actuators, so the ratios alone cannot exclude either case. A stiff enough hammer would still need to negotiate the change in contact and the clearance at the corner.

## Discriminating evidence

Track the collar and web relative to the heart through a reset in each direction, the first subsequent turn and a stop before contact. Measure the time and direction of any radial motion while the staff is stationary. An outward return in that interval needs a source beyond the rotating fork calculation. A side view of the leaf, web and upper bearing under load, free and installed leaf heights, torque versus angle and a close view of the counter jumper would test the assumptions about thrust, drive and release. Repeat across beat phases and record the coupling at engagement. A single frame of an extended collar cannot resolve these alternatives.

Run from the repository root with the assembly dependencies installed.

```sh
python scripts/moonwatch/evidence/pickup_sliding.py
python scripts/moonwatch/evidence/pickup_extended.py
python scripts/moonwatch/evidence/pickup_retract.py
python scripts/moonwatch/evidence/pickup_capacity.py
```

## Can one remaining corner guide the pickup?

[Continue the minute 16 trial](evidence/pickup_yaw.py) after one staff reaction vanishes. The other corner permits clockwise yaw with a transverse shift of −0.18040 model mm per radian in the reflected slot frame. At 1.83° of clockwise transfer travel, yaw alone closes the gap by 0.19690 model mm per radian. With the tooth held still this would require an extra 0.19781 model mm of inward slide per radian.

Allow both motions. At each pressure point oppose its local slip, combining translation and rotation. Use the same uniform fork pressure and two backing sectors. Update the backing pressure center to balance the tilt moments. Solve for the slide speed, the remaining corner force and the tooth force, then advance yaw from equality of the normal velocities.

This gives a compressive solution locally. In four trials with flat friction 0.04 or 0.05, transfer steps of 0.005° or 0.002° and starting positions 1.825° or 1.823°, the remaining corner would need tension by 1.915°. The pickup has turned about 0.0054° and slid to −0.018619 model mm. Even granting ±0.10° yaw and ±0.000625 model mm of transverse motion, at least one bar point remains more than 0.00003 model mm inside the transfer's swept disk. No single resting pose at that withdrawal clears every transfer angle.

Release the second corner in both trials with flat friction 0.04, keeping the sweep and backing stationary. At 1.915° the solution with free transverse and radial velocities opens a gap at the departing corner at 0.03668 model mm per radian of clockwise pickup yaw. The tooth force is 0.20553 per unit axial load. Subsequent samples clear all staff flats up to the change in sign of the opposing transfer moment. The finer trial brackets that change between 2.005° and 2.007° of transfer travel, reaching 0.01008° yaw and −0.0186987 model mm of slide. The residual overlap with the swept disk in that sample falls below the 0.000000095 model mm proximity allowance. This is evidence for a possible escape near tangency. Neither the exact corner transition, positive clearance for all subsequent teeth nor the actual pressure distribution is established.

```sh
python scripts/moonwatch/evidence/pickup_yaw.py
```

## Where does the upper jewel carry the load?

A pressure distribution that balances the collar can still tip the runner. [Test the complete rotating stack](evidence/runner_load.py) at unit axial load with no tooth load, a pure drive torque about the staff and a single balancing lateral force. This last simplification is intentionally restrictive. Actual reactions at separated bearings or the drive teeth could provide another tipping couple. The test grants the external torque. It does not solve the force at a coupling tooth.

With fork pressure centred at c and in-plane friction force F on the rotor, apply −F at a height h above the fork face. Balance of the two transverse moments requires the jewel pressure to be centred at c + hF. The upper jewel covers the outer vertices of the actual flattened shoulder. Their convex hull gives the allowable centres of pressure. A projection normal to F is independent of h. If c is already outside the shoulder on this projection, no single balancing height works. Conversely, if the required centre lies inside the hull at both the fork and the jewel, all intermediate heights work.

With zero backing shear the collar loads the backing at c + half the collar thickness times F. This same centre can transmit normal pressure through the web to the heart. Both faces of the web, its backing and the pierced boss cover a common radial band from 0.33 to 0.35 at every relative rotation. Two opposite 90° sectors on this band can transfer the load at any offset through 0.297. This construction leaves open the shaft fit, web torque and side loads in the bearings.

Use two independent integration methods. Triangulate the actual contact patches, integrate the local force and moment over each triangle and compare the result for uniform pressure with the boundary integral. Then grade the pressure linearly on the stationary fork. Along the direction from the axis to the centroid of both prongs, take pressure proportional to 1 − k x / 0.634986, where x is the projection of position along that direction. The denominator covers the farthest collar radius including full travel. Normalize each pressure field to the same compression.

| Gradient k | Result at the extended stop, 201 samples from 310° to 360°                                          |
| ---------: | --------------------------------------------------------------------------------------------------- |
|          0 | Every sample needs an extra tipping couple. Even the smallest projected excess is 0.00229 model mm. |
|       0.50 | Mixed results. Some samples still exceed the support.                                               |
|       0.75 | Both end heights clear the hull boundary by at least 0.01304 model mm.                              |
|          1 | Both end heights clear the boundary by at least 0.04840 model mm.                                   |

The two flats and the end of the slot stay in compression in all four unloaded trials. For k = 1 and fork friction 0.20, the same pressure distribution changes the earlier return result.

| Flat coefficient | Backing coefficient | Result from full withdrawal    |
| ---------------: | ------------------: | ------------------------------ |
|             0.10 |                   0 | Only +0.00317 at 350°          |
|             0.10 |                0.02 | Remains withdrawn              |
|             0.04 |                   0 | Reaches the stop by 330.25706° |
|             0.04 |                0.02 | Reaches the stop by 344.69405° |

In the 0.04 trial with zero backing shear, the required jewel centre stays inside the boundary by at least 0.04115 across 586 integration evaluations, including refinement from six to ten quadrature nodes per direction. The backing centre stays within 0.17861 of the axis. With backing shear the simple axial construction no longer applies. These are sampled feasibility results under trial loads. The loaded drive, stationary reset and yaw trials above used uniform pressure. Combining their preferred outcomes into one cycle would change the mechanical assumptions mid-turn. Measure the two prong loads and the bearing reactions before choosing a pressure field for playback.

```sh
python scripts/moonwatch/evidence/runner_load.py
```
