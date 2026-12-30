# Can the pickup carry one minute on a different schedule?

The [63 misses](PICKUP-REVIEW.md#does-backlash-at-the-neighboring-gears-account-for-the-gap) reject the displayed timing with the drive flats loaded. They leave a separate question open. If the sweep can move off its marks and the minute counter can follow the actual tooth contact, can the modeled parts complete a step?

**Yes, conditionally.** Both positions tested below admit a sequence of contacts through the crest and room for the counter to finish its step. At the outward stop all nine start phases can reach the crest within one drive turn with a particular initial choice of tooth space. This requires the collar to be there, stay there under load and return there after reset. Only the holding condition has a candidate force balance here. The trial changes no dimensions or playback timing.

## One sweep of the hand

[Measure the raw export](evidence/pickup_lap.py) with the web driving the staff and the staff driving the collar. The staff leads the pickup by 0.09516°. Compare a centered collar with the outermost position allowed by the slot. To find that stop, rotate the staff into contact with both flats, then slide the collar until a staff vertex first meets an end wall. Another 0.00001 model mm violates the bore. The wall prevents further extension. It cannot hold the pickup out against an inward force.

Start with the counter seated and the transfer resting on the flank that the counter drove at the end of the previous step. In the export the transfer can rotate 0.31467° before it must lift the counter. Sample this free travel in 16 intervals, then advance the counter in 128 increments through half a pitch. Seat the transfer on its driving flank at each increment. Find the incoming finger angle by approaching the exported tooth to within 0.0000001 model mm. At every contact advancing the finger a further 0.00001 radian at fixed transfer causes interference.

| Quantity                                         |         Centered |     Outward stop |
| ------------------------------------------------ | ---------------: | ---------------: |
| Collar displacement, model mm                    |                0 |        +0.024986 |
| Sweep at first contact                           |       352.05576° |       351.64782° |
| Sweep as counter begins to lift                  |       352.25999° |       351.86038° |
| Sweep at half pitch                              |       359.29834° |       358.44684° |
| Moment on transfer per unit nose force, model mm | −1.263 to −0.719 | −1.383 to −1.370 |
| Inward fraction of nose reaction                 |      0.650–0.964 |      0.437–0.669 |
| Highest minimum static coefficient at collar     |          0.27952 |          0.07068 |

The finger, transfer and counter progress monotonically through the lift. The nose always resists the finger and drives the transfer in the required direction. The transfer and counter contact normals also give the correct torque signs, with moment arms above 1.31 and 2.00 model mm respectively. Resolve the two collar reactions in the frame of the slot. For the centered trial the closed form in the script agrees with the [independent friction cone calculation](evidence/pickup_drive.py). The worst of the seven displayed positions required only 0.23256. A test limited to those beats misses the more radial load at the actual centered crest.

Now hold the finger still. Grant the [jumper](JUMPER-FIT.md) positive torque just past dead center and sample the remaining half pitch in 128 increments. The counter first crosses the available backlash, then drives the opposite transfer flank. Both moments change sign. The transfer ends one pitch beyond its initial position. There is room for the finger to depart, with more than 0.07 model mm clearance when centered and more than 0.05 at full extension. The approach and departure checks bound angular intervals by maximum vertex displacement. The loaded contacts and the counter return are sampled, so this is a candidate path. It does not bound friction between teeth, losses at the bearings, the time required to finish or a spring's ability to overcome those losses.

## One turn of the fourth wheel

A sweep turn and a drive turn need not end together. At one drive turn use the actual loaded coupling and rim phases from the [crest test](evidence/pickup_crest.py). Seat the web 2.41982° ahead of the staff. Compare three initial choices of tooth space at each of nine whole-beat starts. Each choice is held for that turn. No tooth is skipped in mesh.

| Initial web registration               | Hand error at drive lap | Centered reaches crest | Extended reaches crest |
| -------------------------------------- | ----------------------: | ---------------------: | ---------------------: |
| Displayed space                        |      −3.464° to −1.463° |                    0/9 |                    1/9 |
| One further 2.25° space at every start |      −1.214° to +0.787° |                    6/9 |                    9/9 |
| Minimize absolute loaded hand error    |      −0.964° to +1.036° |                    7/9 |                    9/9 |

With one further space, extension leaves at least 0.33884° past the crest. With the nearest loaded space the centered hand falls short by 0.01188° and 0.26213° on two starts. As a sensitivity check, allow the hand to lead by up to one beat (1°), allow any common clocking of the web and choose any gap separately at each start. The centered window is 1.70166° wide. The nine loaded phases span at least 1.99916° modulo pitch. Even that allowance leaves 0.29750° uncovered. No reference establishes that one-beat tolerance.

The registration test uses loaded endpoints. It cannot establish which space captures during the carrier swing. A recording resolving the sweep, web port and fourth wheel through multiple starts could test the hand offsets. An underside recording indexed to those marks through pickup, unloading and reset could distinguish a centered slide from a normally extended one. The static calculation uses two sticking flats and a frictionless nose. It does not identify the actual material pair, lubrication or a radial return. A stationary reset can still require [repeated withdrawal](PICKUP-REVIEW.md). No spring or fastening has been added.

Run from the repository root in the assembly environment with SciPy.

```sh
python scripts/moonwatch/evidence/pickup_lap.py
```

### Can the entering teeth select the next space?

[Try a start three beats after zero](evidence/pickup_capture.py). Let the web rest at zero until contact could move it. Keep the carrier on its pivot, allow angular play in the existing fourth-wheel mesh and allow the web any continuous rotation after contact. Assume rigid teeth and fixed journals. The display itself starts adjusting the web before contact.

Measure carrier angle from first tip-circle tangency (0%) to full mesh (100%). The fourth wheel stays still through the first 80% in this start. Reconstruct the outer profiles from the vertical walls of all three exported gears. First bound how far the coupling can turn relative to its rolling angle. At both ±0.04° through 80% of the approach, and at both ±0.40° from there on, a coupling vertex necessarily lies inside a driving tooth. These are outer limits. Passing either would require interference.

Now follow the web angle halfway between the displayed and the next space, accounting for carrier roll and rotation of both center lines. The web at zero still has at least 0.00088 model mm clearance through 15% of the approach. By then this halfway angle is positive and already obstructed. From 15–80% a coupling vertex penetrates at least 0.00338 model mm at that angle. From 80% through full engagement and the lap, allowing every drive phase, the overlap remains at least 0.01679. Each bound subtracts the maximum travel of the vertices to the edges of its sampling interval, plus the allowed coupling play. The test also accounts for rounding of the repeated teeth.

There is no way to cross this moving angle continuously from zero. At a drive turn it stands at 361.875° of web rotation, between the two loaded alternatives at 360.70615° and 362.95615°. In the displayed space the staff reaches 358.28633°, **0.16051° short even at full extension**. This counterexample leaves other initial conditions open. A different resting angle, a separate source of motion before tooth contact or a change in the carrier path would need a new test. A film through engagement should show whether the web port moves before the first tooth can reach it.

```sh
python scripts/moonwatch/evidence/pickup_capture.py
```

## Can the sweep throw the pickup back out?

[Replay the first second after reset](evidence/pickup_inertia.py). Stop at 16 minutes plus 355 beats, reset 350 ms later and restart two seconds after stopping. The runner holds still throughout the last idle second. Centrifugal force vanishes then and during the thirteen stationary crossings. Use the model’s 1× waveform during the next second. Both alternating releases last 6.667 ms with 160 ms locked. The peak speed is 3.927 rad/s, much higher than the mean 0.105.

Assume a rigid, symmetric finger with uniform density. Bound the overlap of the two exported solids by the box where the bar enters the collar. The radial center of mass at zero slide is 0.17613–0.18327 model mm from the axis. Include the full 0.024986 extension. Peak centrifugal acceleration is at most 3.212 mm/s², about **0.033% of gravity**. At an illustrative density of 7.8 mg/mm³ the assembly has a mass of about 1.58 mg and the peak outward force is at most 5.11 nN. Gravity can exceed that along the slot in either direction. For the following test hold the dial level, support its weight without drag and remove the tooth load.

With free radial motion, integrate radial acceleration equal to radius times squared angular speed. Use 5,000 constant-speed intervals per pulse and coast through lock. Halving the sample count changes the result by less than 0.0000001 model mm. Starting at rest in the displayed reset position gives 0.02489–0.02590 of free travel in one second, straddling the outward stop. Starting at rest 0.018987 inward gives 0.02220–0.02322 of travel, enough to reach center. These are unconstrained distances. The exercise grants perfect angular drive while removing the friction that the [loaded lift](#one-sweep-of-the-hand) requires.

Now suppose the staff flats alone deliver torque, the finger follows the staff without impacts and both flats have the same kinetic coefficient during outward slip. Grant free travel through every lock, both recoil regions and the middle tenth of each release. Even these generous upper bounds miss a full return to center within one minute.

| Assumed kinetic coefficient | Upper travel in 1 s, model mm | Upper travel in 60 s, model mm |
| --------------------------: | ----------------------------: | -----------------------------: |
|                        0.07 |                      0.000219 |                        0.01312 |
|                        0.28 |                      0.000217 |                        0.01300 |

The two remaining intervals each occupy 37% of the release. There the cubic sweep gives at least 235.6 rad/s² of angular acceleration in magnitude. Let _r_ be the current centroid radius, _v_ the outward speed, _ω_ the angular speed, _α_ its derivative and _I_ the polar inertia about the staff. Required torque per mass is (_I_/_m_)_α_ + 2*rωv*. The collar alone gives _I_/_m_ ≥ 0.20578 mm². Even allowing both friction and normal force, torque per unit summed normal load cannot exceed the staff radius times √(1 + μ²). This sets a minimum normal load and hence a minimum inward sliding friction. At μ = 0.07 the net braking exceeds 7.36 mm/s² in both intervals, enough to arrest even the upper incoming speed each time. The calculation lets the last 8% build speed again and carries it freely through the next 160 ms.

These are conditional bounds on a co-rotating slide. The static coefficients needed to hold the tooth give no measurement of sliding friction. Backlash impacts, stored energy, other torque paths, actual mass distribution and the real release waveform remain unknown. A useful test would record the first six releases through the port after a reset with the dial level and then vertical.

```sh
python scripts/moonwatch/evidence/pickup_inertia.py
```

### Let the collar cross its angular play

[Drive only the staff](evidence/pickup_impacts.py). Let the pickup coast at constant angular speed between the measured limits of ±0.09516°. At each sample clip any overrun to the contacting flat and use the resulting angular increment for the next sample. Assume no rebound, no radial impulse at collision and no feedback of the small radial displacement into angular speed. Test the center and both limits as initial angles on each of six release waveforms.

In this trial the pickup coasts past the peak of the pulse. It reaches the opposite flat about 95.64% of the way through the release. Allow free radial motion except during two intervals of sustained drive, 30–45% and 96–98.7% of the pulse. The smallest sampled angular accelerations in magnitude there exceed 230 and 1,720 rad/s². At both trial coefficients the same torque bound gives enough opposing friction to stop outward motion within each interval. Allow the residual angular coast into the lock and carry the resulting radial speed through the whole lock.

The resulting estimates for outward travel over 360 pulses are at most **0.00920 model mm at μ = 0.07** and **0.00857 at μ = 0.28**. Halving the grid from 5,000 to 2,500 samples per pulse changes either estimate by less than 0.000002. By contrast, the zero-friction control can regain center within six beats even counting only the velocity gained from 30–95% of each pulse and travel during the locks. Transfer forces, different impact laws and lateral play could change the outcome. The two sliding coefficients remain hypothetical.

```sh
python scripts/moonwatch/evidence/pickup_impacts.py
```

## Could relative spin or staff tilt return the stationary slide?

[Bound both alternatives](evidence/pickup_tilt.py) for the thirteen returns measured by [the fork test](evidence/pickup_fork.py). On a backing rotating relative to the collar, let _x_ run along the slot and _y_ across it. During outward sliding at speed _v_, the radial component of the backing’s relative velocity is −*ωy* − _v_. For equal pressure at (_x_, ±*y*) the two normalized radial components cancel at rest and their sum is nonpositive during extension, for either sign of _ω_. Even allowing all pressure on the favorable side, positive radial drag requires _v_ ≤ 0.610 |_ω_|. Quasistatic return over 0.24590 model mm would require at least 23.09° of cumulative relative spin. One complete traversal of the web play (±2.420°) plus the collar allowance (±0.100°), counting collar travel twice against backing and fork, permits at most 0.05579 mm. The displayed crossings hold all three angles fixed.

Section the center pipe and upper ruby at Z −2.30 and +3.90. Their opening radii are 0.228 and 0.101. The corresponding straight staff sections contain disks of radii 0.209747 and 0.081978. With both journals seated on fixed axes, sum the two radial clearances and divide by 6.20. The resulting upper bound on tan _θ_ for whole-staff tilt is 0.006013. Even granting preload that follows the moving collar, the horizontal fork face can supply at most sin _θ_ of its normal force along the slot, against sliding friction of at least μ cos _θ_. This excludes a net outward push from that face for μ ≥ 0.006013 at this interface. The fork coefficient and preload are unknown. Independent rocking of the collar, bevel contacts, repeated reversals and impacts would need separate tests.

```sh
python scripts/moonwatch/evidence/pickup_fork.py
python scripts/moonwatch/evidence/pickup_tilt.py
```
