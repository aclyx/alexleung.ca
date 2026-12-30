# Can the pickup carry one minute on a different schedule?

[Reset in both directions](PICKUP-RESET.md) tests free sweep motion and the minimum recovery needed before the next minute.

The [63 misses](PICKUP-REVIEW.md#does-backlash-at-the-neighboring-gears-account-for-the-gap) reject the displayed timing with the drive flats loaded. They leave a separate question open. If the sweep can move off its marks and the minute counter can follow the actual tooth contact, can the modeled parts complete a step?

**Yes, conditionally.** Both positions tested below admit a sequence of contacts through the crest and room for the counter to finish its step. At the outward stop all nine start phases can reach the crest within one drive turn with a particular initial choice of tooth space. This requires the collar to be there, stay there under load and return there after reset. The [separate reset and return study](PICKUP-CYCLE.md) also tests re-extension and the loaded crest at 0.503599 pitch. Here crest means the nominal halfway point. The trial changes no dimensions or playback timing.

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

### Half a pitch at entry

The displayed space used to depend on frame cadence at an exact half-pitch. Starting at 219.13270354489845 ms, a single 200 ms advance and a 75 Hz sequence could produce rim offsets of opposite sign, one full tooth (2.25°) apart, with the same recorded time. The display now applies the forward rounding tie within its existing beat precision. The regression also checks starts one microsecond earlier and later, which must still select opposite spaces. This is a deterministic convention for playback. The entering tooth still needs a physical capture test.

### Can the entering teeth select the next space?

[Try a start three beats after zero](evidence/pickup_capture.py). Let the web rest at zero until contact could move it. Keep the carrier on its pivot, allow angular play in the existing fourth-wheel mesh and allow the web any continuous rotation after contact. Assume rigid teeth and fixed journals. The display itself starts adjusting the web before contact.

Measure carrier angle from first tip-circle tangency (0%) to full mesh (100%). The fourth wheel stays still through the first 80% in this start. Reconstruct the outer profiles from the vertical walls of all three exported gears. First bound how far the coupling can turn relative to its rolling angle. At both ±0.04° through 80% of the approach, and at both ±0.40° from there on, a coupling vertex necessarily lies inside a driving tooth. These are outer limits. Passing either would require interference.

Now follow the web angle halfway between the displayed and the next space, accounting for carrier roll and rotation of both center lines. The web at zero still has at least 0.00088 model mm clearance through 15% of the approach. By then this halfway angle is positive and already obstructed. From 15–80% a coupling vertex penetrates at least 0.00338 model mm at that angle. From 80% through full engagement and the lap, allowing every drive phase, the overlap remains at least 0.01679. Each bound subtracts the maximum travel of the vertices to the edges of its sampling interval, plus the allowed coupling play. The test also accounts for rounding of the repeated teeth.

There is no way to cross this moving angle continuously from zero. At a drive turn it stands at 361.875° of web rotation, between the two loaded alternatives at 360.70615° and 362.95615°. In the displayed space the staff reaches 358.28633°, **0.16051° short even at full extension**. This counterexample leaves other initial conditions open. A different resting angle, a separate source of motion before tooth contact or a change in the carrier path would need a new test. A film through engagement should show whether the web port moves before the first tooth can reach it.

```sh
python scripts/moonwatch/evidence/pickup_capture.py
```

### Does the last reset matter?

Compare starts at the **same drive phase** after a reset from 10 s and one from 50 s. Apply the exported heart motion to the staff. Allow the web to stay still until either flat pushes it. With the carrier clear, sample 201 positions on each reset. The staff travels +60° to zero or −60° to zero. Every initial position within the play reaches the same limit for a given direction, +2.41982° or −2.41982°. The displayed web returns to zero both ways. Rest between contacts is a trial assumption. Friction, inertia or another connection could move it.

Start again at 60 s plus the indicated number of beats from clock zero. Before the first possible tooth contact, the stationary web has at least 0.00198 model mm clearance through the first 5% or 15% of approach, depending on start. By then **both** angles separating the chosen tooth space from its neighbors are obstructed. The same interval bounds used above apply to each boundary, accounting for pitch repetition error in the export. If engagement succeeds, these are the seated hand angles at one complete **drive** turn, in degrees from reset.

| Beat | Initially neutral | After 10 s reset | After 50 s reset |
| ---: | ----------------: | ---------------: | ---------------: |
|    1 |         358.53694 |        360.78694 |        356.28694 |
|    6 |         359.03621 |        361.28621 |        356.78621 |
|    8 |         358.78569 |        361.03569 |        356.53568 |

The two reset directions put the hand **two tooth spaces (4.5°) apart**. All three 50 s cases fall short of even the extended crest at 358.44684°. This is a necessary condition on the final space. It does not prove the incoming teeth can complete engagement without jamming. On the eighth neutral start the display has already turned the web −2.07119° at 108 ms while the two tip circles are still 0.00183 model mm apart. The entering teeth alone cannot explain that motion. Film the port relative to the heart through both resets, brake release and first contact to test for an additional torque or a different fit.

## Could the other tooth face restore the pickup?

[Check the exported faces](evidence/pickup_snap.py) with the finger held at the loaded crest in each trial. Let the counter carry the transfer through the remaining 8.68887° of transfer motion. Then allow the counter to run **past** its next mark. Find first contact on the opposite side of the nose, seating the counter on its driving flank. The angular interval between the two contacts is clear in either direction. Subdivide wherever the midpoint clearance fails to exceed the maximum travel of a transfer vertex. The two contacts use the 0.0000001 model mm numerical gap.

| At the next contact                          | Centered | Outward stop |
| -------------------------------------------- | -------: | -----------: |
| Extra transfer rotation past seat            | 4.54462° |     2.53408° |
| Extra counter rotation past seat             | 3.03115° |     1.69575° |
| Jumper lift as a fraction of the full stroke |   78.06% |       52.21% |
| Normal moment arm on finger, model mm        |  +1.2775 |      +2.0364 |
| Radial force per unit normal                 |  −0.8241 |      −0.4505 |

The torque changes sign. Both normals still push the finger inward. The overshoot is a trial, with no evidence that the counter can actually climb this far back up the next tooth. The lift fraction measures rocker angle. It cannot establish spring energy. A [later trial across the 60 pairings](PICKUP-CYCLE.md#can-the-next-tooth-hit-a-stopped-pickup) estimates the elastic energy needed with a specified free leaf and both flanks of the gear play.

### Can friction reverse that result during reset?

Consider sustained contact while the bar translates outward at speed _u_ along the slot. Fix its angle and lateral position during each trial. Allow all such positions within the modeled play, including extension. Use _n_ for the unit normal from the bar into a tooth, _d_ for the vector from the transfer center to contact and _ω_ for signed transfer speed. Positive rotation is counterclockwise. The entire bar lies between the transfer's two axial faces. Its convex projected outline gives _nₓ_ > 0.19 at every reachable contact.

Equal normal velocities require _u nₓ_ = _ω_(_nᵧ dₓ_ − _nₓ dᵧ_). Substitution gives the tooth’s sliding speed along (−*nᵧ*, _nₓ_) relative to the bar as _ω dₓ_ / _nₓ_. The triangle joining the two axes and the contact, enlarged by the bar’s width and lateral play, puts the ray back to the transfer center within 18.624° of the outward slot direction. Thus _dₓ_ is negative. Three conditions follow.

- For friction to act outward, _ω_ and _nᵧ_ must have the same sign.
- For positive _u_ as well, _dᵧ_ must have the opposite sign and |_nᵧ_| / _nₓ_ must be smaller than |_dᵧ_| / |_dₓ_|.
- Overcoming the inward normal then requires a sliding coefficient greater than _nₓ_ / |_nᵧ_|, hence greater than 2.967 at any fixed angle. A stationary force cone alone misses the direction of sliding.

During the [thirteen stationary passes](evidence/pickup_fork.py), the runner holds at −5° and the transfer turns clockwise. Even allowing ±0.10° at the collar, the transfer center lies at least 0.00195 model mm above the slot axis. A contact with negative _nᵧ_ can lie at most 0.000625 above it, including lateral play. Such a contact cannot also lie above the transfer center. This excludes tooth-powered extension in that direction for any coefficient.

Grant a reversal. Now a candidate must lie below the center, with positive _nᵧ_. The normal must lie between the slot direction and the ray back to the transfer center. Only the flat tooth tops and their corners can meet that condition. For each vertical face compare its distance from the transfer axis with the minimum reachable radius times the cosine of the ray bound. Allow all normals at reachable vertices. The remaining contacts would require a coefficient above 101 and can occur only with the slide at least 0.01783 model mm **inward**. They cannot carry it to center.

These limits apply to rigid, sustained sliding with fixed axes. Simultaneous finger rotation, lateral movement, elastic recovery and impact impulses would need other tests.

```sh
python scripts/moonwatch/evidence/pickup_snap.py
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

## Can the collar rock independently on the staff?

[Allow tilt and translation together](evidence/pickup_rock.py). Keep the displayed axes, a straight staff, and the fork and backing at their installed heights. Begin with the collar level. Before it can tilt 0.02 radians, move its center 0.03 model mm sideways or 0.01 vertically, its upper face still covers a circle of radius 0.57 on the backing. The lower face still covers two opposed points on the fork. Some point on the circle rises by 0.57 times the slope of the face. At least one lower point drops or stays level relative to the center of that plane. Even ignoring the increase in vertical thickness, the excess height of 0.006 limits tilt to **0.60310°**. The center can rise or fall at most 0.00332.

An oblique cut through the straight staff enlarges its footprint in one direction by the secant of the tilt. Even allowing that much error in either direction, the staff is too wide to turn ±0.11° in the slot. The two side walls and rounded ends limit displacement in the inclined plane to 0.000666 across and 0.025019 along the slot. These tighter bounds preclude a first exit through any of the initial limits.

- **Loaded lift.** Enclose the entire bar over the allowed slide. Expand this projection for transverse play, yaw, foreshortening and shear through the actual bar thickness. Even with a different pose at each sample, all **63 of 63** loaded positions in the displayed space miss by at least **0.01818 model mm**. One further space still excludes 21 samples across four starts. The distance test alone excludes none two spaces ahead. That choice forces all nine hands past a full turn.
- **Different timing.** Repeat the [crest test](evidence/pickup_crest.py) with the enlarged bar. Include the same 0.0006 proximity allowance. At the zero seat the transfer cannot be reached through 351°. Switching collar flats cannot take the finger back below 350° under forward staff motion. At half pitch there is no contact from 350° through 358.27690°. Even granting a 0.11° finger lead, the window before the hand passes zero is at most 1.83310°. Any common web clocking still misses at least one start by the coverage test. This assumes a continuously loaded train and a counter driven to its crest by the pickup.
- **Held reset.** A disk of radius 0.054995 remains inside the projected nose at a height within the transfer teeth. With the staff at −5° the transfer turns 239.79°. A corresponding outer vertex from each of 13 teeth crosses the fixed slot centerline. Even moving the disk center laterally as far as allowed, avoiding each vertex requires at least **0.01830 model mm of inward slide**. This establishes 13 clearance requirements. A single sustained withdrawal might satisfy all of them. The animation returns the pickup each time.

These bounds are conditional on the modeled bearings, rigid parts and installed supports. They do not cover a moving staff during reset, deformation or a different pickup profile.

```sh
python scripts/moonwatch/evidence/pickup_rock.py
```

## Can the transfer shift to meet the pickup?

[Search both clearances together](evidence/pickup_float.py). Keep the runner and minute counter axes fixed and the same initial gap in the fine teeth. Take up drive clearance through the coupling, web and staff. Hold each of the 63 indicated counter angles. Release the constraints on the transfer's location and clocking. Allow it to shift and lean in its two jewels and turn anywhere within one pitch centered on the displayed phase. Independently allow the pickup to yaw, slide, rise and rock on the staff. No particular coefficient or restoring force is assumed.

**All 63 positions are excluded.** No start can reproduce the seven prescribed beats by taking up these clearances. The closest centered miss is beat 359 at the second start. Bounding yaw and tilt separately leaves that case undecided. Checking the two flats over the collar thickness resolves it. Different timing still permits a [conditional drive](#one-sweep-of-the-hand). This test cannot supply the missing restraint, radial return or initial choice of tooth space.

### How the two bearings constrain a tooth

Use the [retention test](TRANSFER-FACE.md#can-the-transfer-staff-escape-if-it-tilts) to find two heights, 2.123 and 3.900, where the straight pivots always pass through the bores. Contract each oblique cut by the cosine of the tilt along the lean direction. The pivot becomes its original polygon. The contracted hole still fits in its original circumscribed disk. A supporting vertex in any direction projects at least the polygon's inradius _a_. Its distance to the axis is at least the minimum vertex radius _r_. For a bore of outer radius _R_, the contracted displacement therefore cannot exceed √(*a*² + *R*² − *r*²) − _a_. Restore the maximum possible secant factor. The bound _u_ at each cut is less than 0.01818 model mm.

At height _z_ between the cuts _l_ and _h_, the squared lateral offset plus (_z_ − _l_)(_h_ − _z_) tan²(tilt) is the linearly interpolated squared offset at the two cuts. It cannot exceed *u*². This prevents counting full lean a second time at maximum displacement. Use the collar center section at 2.36550, inside the common tooth band. At that height the transfer section stretches by at most the secant factor. At any other possible contact height, include axis drift and the actual height ranges of the bar and counter.

### How the two flats constrain the pickup

In the plane of each flat, take two cuts just inside the ends of the collar. The same straight staff crosses both. Across the slot, both cuts must accommodate the lateral shift plus or minus the cut height from the midplane times the transverse slope. A large tilt leaves less room to slide sideways. For each of 64 yaw intervals, bound the projections of staff vertices on each flat from below using their values at the endpoints. A positive projection is concave throughout each short interval. Include the oblique stretch of the shaft as an uncertainty. Apply the remaining clearance at the heights of the bar vertices. Enclose the resulting bar in a convex hull with an allowance for the yaw arc, projection and rounding.

### What counts as a possible drive

For normal pressure to turn the counter forward, its inward normal must exert positive torque. Orient every boundary with metal on the left. The signed moment per unit normal force has the sign of the dot product of radius and edge tangent. Keep the entire segment whenever either endpoint permits that sign, including shared corners. This leaves more options than the actual load can use.

Subdivide boxes in the two lateral offsets and transfer angle. Reject a box only if it leaves the bearing envelope, cannot approach the bar, cannot reach a forward counter edge, or must penetrate the counter. For the last test, find a common interior point at the central rotation and displacement. Draw an inscribed disk there in each section. If the maximum change in relative position is less than the sum of the radii, the disks overlap throughout that box. The tilted transfer section can only stretch its disk. Stop with an undecided result if all half-widths, expressed as lengths at the tooth extremity, fall below 0.00005 without a rejection.

The proximity criterion stays at 0.0006 on both contacts. The [centered counter-lift trial](#one-sweep-of-the-hand) at a staff angle of 352.260° survives as a positive control, checked independently on the triangles. The bound covers one displayed sequence with forward pressure on a working edge. A different capture phase, a moving runner or counter bearing, tooth friction, a compliant bar or a different timing law could change the result.

```sh
python scripts/moonwatch/evidence/pickup_float.py
```

### Can an impulse during entry switch the captured space?

[Repeat the third-beat start during an impulse](evidence/pickup_impulse.py). At a press time of 553.7647712 ms the fourth wheel reaches 3.375° at first tip-circle tangency, exactly halfway between two fine rim spaces. Test one microsecond on either side. Measure one full drive turn **from tangency**. Part of the fourth-wheel impulse has already passed by then.

| Start relative to tie | Displayed web lead after one turn | Seated sweep in the only remaining space | Seated sweep one space earlier |
| --------------------- | --------------------------------: | ---------------------------------------: | -----------------------------: |
| −1 µs                 |                         +1.12478° |                               358.66043° |                     356.41043° |
| +1 µs                 |                         −1.12478° |                               358.66086° |                     356.41086° |

The display chooses opposite spaces. In the same fixed-journal trial as above, an initially stationary web can reach only the **same** space for both starts. Hold it at zero until the coupling could touch it. The exported teeth stay at least 0.000706 model mm apart through the first 3.06 ms after tangency, including coupling play. The illustrated sweep has already moved over 0.58° by then. At the beginning and end of this interval, the brake and hammer clear the stationary web and heart by more than 0.16 and 0.91 model mm respectively.

That interval covers 7.196% of the carrier arc from tangency to full mesh. By its end the web lies between two obstructed halfway angles. Track both as the fourth wheel finishes its pulse and the carrier continues past 80% of its arc. At ±0.04° of coupling offset the driving tooth would overlap by at least 0.000132 model mm. Including that much play, the moving halfway angles still require at least 0.000270 model mm of interference. Each bound subtracts the maximum motion between samples, including an allowance for escapement recoil. The [original test](evidence/pickup_capture.py) covers all drive phases from 80% onward.

At the seated endpoints, both starts would pass the extended pickup's 358.44684° crest but miss the centered 359.29834° crest. The preceding space misses both. Excluding other spaces does not establish a jam-free path, an outward restraint or a source of motion before first tooth contact. A synchronized view of the fourth wheel, coupling, web port and sweep through engagement could distinguish early web motion from a delayed first step.

```sh
python scripts/moonwatch/evidence/pickup_impulse.py
```

### Is a gap always available from rest?

[Start at beat zero](evidence/pickup_pocket.py). Hold both axes fixed and use rigid, undeformed tooth profiles. Let the web rest until touched. As the carrier approaches, assume the coupling turns only when pushed by the fourth wheel. This is a quasi-static trial without inertia or a bias on either wheel.

In the export, a coupling corner can become trapped over the flat tip of one web tooth. Even allowing the coupling all its angular backlash after contact, **neither adjacent space is accessible** in this trial.

1. The fourth wheel stays still. At −6% of the carrier arc, start the coupling anywhere within its existing tooth space. At −0.04° and +0.035° relative to carrier roll a vertex would penetrate the fourth wheel. At +0.031° there is room throughout. As the rolling angle decreases, the driving flank overtakes even the far limit before tip-circle contact. A coupling turning only when pushed must therefore be between +0.031° and +0.035° by −1% of the arc.
2. Through 2.660% the stationary web still clears every coupling edge by at least 0.0000092 model mm. From there to 2.750%, allow the entire −0.04° to +0.035° range. If the web turns to either −0.40° or +0.22°, the same coupling vertex lies inside a web tooth. At those angles it lies at least 0.0000104 and 0.0000277 model mm behind the chord respectively.
3. At 2.750% that vertex lies at least 0.0000480 model mm behind the chord for **every** intervening angle. The web cannot continuously escape to either side. These bounds include the departure of the circular paths from linear interpolation. The script verifies that the affected region beneath the chord is solid.

The smallest margin is about nine nanometres in model units. The photographs cannot resolve the tooth-tip profile, initial registration, axis play or deformation at this scale. This result rules out a universal passive lookup on the rigid export. It does not predict a jam in a real watch.

```sh
python scripts/moonwatch/evidence/pickup_pocket.py
```

### Can a closing flank actually push the web?

[Sample a passive approach](evidence/pickup_flanks.py) with the coupling on its driven flank. Intersect the circles traced by the exported vertices with the opposing tooth edges. Invert the rotation to test vertices of the other member too. Let the web rest until pushed. Require opposing torque signs on the coupling from the two contacts. Allow the 2.41982° play before the web can push the staff.

| Press time           | Initial web | First sampled push after tangency | Web at closure | Staff at closure | Displayed staff |
| -------------------- | ----------: | --------------------------------: | -------------: | ---------------: | --------------: |
| 500 ms               |   −2.41982° |                             24 ms |      −0.54372° |               0° |              1° |
| 500 ms               |          0° |                             29 ms |      +1.70628° |               0° |              1° |
| Third-beat tie ±1 µs |   +2.41982° |                            7.5 ms |      +3.95628° |        +1.53646° |    About 0.625° |

Across these four sampled paths the moment arms exceed 2.01 model mm. Perturbing the first and final contacts by one microradian in either direction on the original 3-D meshes switches between clearance and interference. Repeat the input after three recorded turns and three idle turns. The drive and coupling phases repeat. The brake and hammer clear the web and staff heart at seven samples from 4 ms before tangency through 90 ms afterward in both fresh and resumed poses by at least 0.07018 and 0.84698 model mm respectively. These trials grant each initial offset. They do not establish what Stop would leave behind.

**Five starts defeat that simple construction.** At 500 ms the forward offset would require 0.122° of reverse motion in the chosen space. Both starts around the tie with a centered or trailing web expose a short change of torque direction. Sampling at 0.125 ms intervals misses it. The candidate web advance from 4.5 to 4.625 ms would require a 2 mm arm to move farther than the carrier translation and coupling rotation can supply. At 4.55 ms the coupling reaction from the web has a signed arm of −0.00287 model mm. Both contacts then push the coupling clockwise. They cannot balance it.

Allow the coupling to leave the fourth-wheel flank. At 4.55 ms on the earlier centered trial, moving 0.01013° into the available 0.06403° of play admits two simultaneous web contacts. Their moment arms of −0.00246 and +2.09095 model mm allow the forces to balance on the free coupling while both drive the web forward. At 4.58 ms that local solution and a separate driven-flank solution coexist. The intervening orientations include interference at the same web position. Selecting whichever solution advances the web least at each instant would skip the transition.

These results give sampled paths and a local force balance. They leave the transition, tooth compliance, carrier load and impact unresolved. No unique contact-driven phase table follows from the available evidence.

```sh
python scripts/moonwatch/evidence/pickup_flanks.py
```

## What happens to the radial position on the next turn?

A [sliding and reset trial](PICKUP-RETURN.md) gives conditional outward motion from a fully withdrawn collar under the existing fork. It also tests continuous flank contact, release, the loaded force limit and the risk of locking up on either reset approach. The free measurements needed to select a starting space, pressure and coefficients remain open.

## Can the fourth wheel keep driving the web after engagement?

[Bound both loaded meshes](evidence/pickup_rolling.py) with the carrier fully seated, fixed parallel journals, rigid teeth, no tooth friction and a resisting load. Grant a captured space and continuous forward drive. The driving wheel, coupling and web turn in the directions +, − and +. Relative to ideal rolling from the input to **each pair**, the loaded coupling lies between +0.020° and +0.050° and the loaded web between −0.028° and −0.007°. The second interval uses the actual coupling angle. A coupling shift of +0.035° contributes another −0.02625° to the web.

Reconstruct the outer contours from the vertical walls. Cover one 4.5° driving pitch in 900 intervals. A coupling pitch spans two fine web pitches. Compare all repeats, including a single fine pitch, and allow for their vertex errors. On the side nearer zero offset the teeth stay clear. At the other limit, a vertex of one wheel must be inside the other. After subtracting arc travel to the interval edges and repeat errors, both margins exceed 0.00022 model mm.

Inside each range consider a vertex of either wheel against an edge of the other. For that edge's normal to support contact, both segments leaving the vertex must lie on its outward side. At a corner include each candidate limiting normal. Bound the two moments about the wheel axes along the entire edge, including the change in normal and endpoint positions. Candidates with the wrong signs or either moment arm below 0.99 model mm fail the support test or stay over 0.00088 mm apart even after interval allowances.

Thus at first contact holding the output still and advancing the input closes the gap. Holding the input still and advancing the output opens it. These signs persist through changes of contact, giving a continuous forward branch for each pair. This applies after capture. The [pocket during entry](PICKUP-LAP.md#is-a-gap-always-available-from-rest), tooth compliance, bearing shifts, available torque, recoil and initial phase remain separate questions.

At the upper end of runner travel the web has risen 0.043 model mm. The teeth still overlap the coupling by at least 0.009 with parallel axes. Raise the extended pickup by 0.046 to close its own thrust path. Its top now passes the top of the transfer. Repeating the [loaded lap](PICKUP-LAP.md#one-sweep-of-the-hand) with the staff and collar on their forward flats gives the same first touch, counter lift and crest at **351.64782°, 351.86038° and 358.44684°** of sweep. This lets the counter follow tooth contact. It does not require the indicated position at every beat.

## Could the web stick to the heart before taking up its flats?

[Keep the indicated counter and fourth wheel](evidence/pickup_stick.py) through the seven loaded beats of each of nine starts. Seat the coupling, web and transfer as in the [63 misses](PICKUP-REVIEW.md#does-backlash-at-the-neighboring-gears-account-for-the-gap). Seat the staff 0.09516° ahead of the pickup. Now release the web's angular constraint against the staff. Call the angle of the web minus the staff its lead.

The export has a 0.003 mm gap between web and heart boss. Only after [closing the thrust path](RUNNER-THRUST.md) can this interface transmit torque. The planar overlap measures 0.10481 mm² at neutral and both angular limits. With one unit of compression and static coefficient μ, no pressure distribution there can transmit more than 0.36001 μ in model mm of torque per unit force. The missing preload and the inferred underside of the hub matter.

- **Centered pickup.** Solving for the incoming contact at a 0.0000001 mm gap gives leads from −1.34172° to +0.74817°, individually within the allowed ±2.41982°. Even allowing gaps up to 0.0006, at every start the lead must decrease at least 0.03676° from beat 354 to 359. Sticking cannot do this. During negative relative slip the boss friction would brake the staff. It cannot be the only source of positive torque throughout that change.
- **Extended pickup.** Leads from −0.88164° to +1.50894° are also individually within the play. From 353 to 359 the lead must increase by at least 0.37399° at each start. Slip has the sign needed for positive torque. The web still cannot remain stuck to the heart.
- **Variable slide.** Grant a different constant lead per start, equal to the displayed web offset before loading the drive. Those nine values span −1° to +1°. There is a geometric solution in **all 63 poses**. The staff trails the displayed hand by 0.04323–0.04450°. Slide varies from +0.01647–0.01656 mm at beat 353 to +0.00590–0.00593 at 359. This grants the nine starting offsets without explaining how they arise.

### What would the sliding solution cost?

At each pose take the incoming slope of the displayed counter law against forward drive rotation. Compute each mesh's angular velocity ratio by equating the two normal velocities at its loaded contact. At the nose this same equation yields the slide per radian of pickup advance. Its sign over the seven stations is +, −, +, −, −, −, − for every start. These are local slopes under continuous advance. There is no sliding during a stationary interval in this trial.

Use [uniform or graded fork pressure](PICKUP-RETURN.md#where-does-the-upper-jewel-carry-the-load), unit axial compression and fork friction 0.20. Oppose local slip on both staff flats and the co-rotating backing. Use the tilt balance for pressure on the backing and solve two in-plane forces and one moment for the two flat reactions and the nose load. Assume that only the boss drives the staff and allow the backing to carry its own shear separately. Divide the staff torque by the maximum boss radius to obtain a necessary friction coefficient. With zero slide velocity, no tooth load and no backing shear, the fork torque alone already requires a coefficient above 0.276 at these positions.

At flat friction 0.04, beat 354 demands the highest boss torque among stations with compressive reactions. Values below are across nine starts. Nose force is divided by axial compression.

| Fork gradient | Backing coefficient | Compressive poses | Nose force at 354 | Lower bound on boss coefficient at 354 |
| ------------: | ------------------: | ----------------: | ----------------: | -------------------------------------: |
|             0 |                   0 |           63 / 63 |       1.315–1.391 |                            7.365–7.772 |
|             0 |                0.02 |           63 / 63 |       1.552–1.628 |                            8.652–9.060 |
|             1 |                   0 |           63 / 63 |       1.027–1.112 |                            5.806–6.267 |
|             1 |                0.02 |           54 / 63 |       1.260–1.346 |                            7.072–7.533 |

Raising flat friction to 0.10 makes the required nose force tensile at beat 354 for all four trials. These local tests leave the complete equilibrium of the web and bearings open. They do not exhaust alternative registrations, pressure fields or timetables. A recording of the port, heart and pickup at the same time, and a measurement of the runner's holding torque under installed axial load, would test the assumed drive.

```sh
python scripts/moonwatch/evidence/pickup_rolling.py
python scripts/moonwatch/evidence/pickup_stick.py
```

### Can a yielding carrier escape the tooth tips?

[Follow the first beat with the carrier free to retreat](evidence/pickup_pause.py). Keep the web initially at zero and the coupling on the fourth's loaded flank. Use the recorded fourth rotation, including the small recoil during unlocking. By the pulse, the nominal carrier has passed 90% of the approach arc. Here its nominal path is only a limit on inward motion.

Stopping the carrier at first contact still gives interference. Instead, coupling corner 1364 can slide along the web tooth from 1507 toward 1508 if the carrier **retreats 0.001497 model mm**. At 0.64358° of fourth travel, web corner 1508 starts sliding along the coupling tooth toward 1365. It clears at 0.76724°. The predicted rebound on this second face is just 0.00000235 model mm, well below photographic resolution.

This escape requires more than clearance. Without friction the second face initially applies a −0.00324 mm moment arm to the coupling. Both contacts would turn it clockwise. In the samples, tangential traction above 0.00144 times normal force keeps the coupling loaded during forward slip. Above 0.03130 the web torque also stays forward during that slip. Unlocking briefly reverses the slip and the web torque. The coupling remains loaded in the recoil samples below 0.05305.

Try 0.032 as a conditional sliding coefficient, with an ideal fourth contact and carrier pivot. Divide web torque by the equivalent tangential force closing the carrier at its wheel center. Across the tips this ranges from −0.09972 to +0.11506 model mm. After escape, one available path uses half the remaining carrier travel by the end of the impulse, then finishes at fixed fourth angle. On the next driving flank the same ratio is +2.358 to +2.555 for either slip direction in nine samples. At constant carrier force a holding torque between the two ranges could keep the web still across the tips yet permit ordinary flank drive. Full mesh leaves the web at +0.95676°, still within the staff's play.

These are sampled rigid contacts and force thresholds. No web holding torque, friction coefficient, carrier spring force, pulse energy or speed of free entry has been established. The original pocket counterexample still applies to a prescribed closing trajectory. Distinguishing delayed entry requires tracking carrier and web against the fourth through the first impulse, plus measuring carrier force and the breakaway torque on the web while the brake is clear.

```sh
python scripts/moonwatch/evidence/pickup_pause.py
```

## Can the coupling spring provide that force?

[Inspect both fixings and unload a clamped blade](evidence/clutch_release.py). Playback rocks all of 025 about the screw to keep the rounded toe against the carrier heel with 0.007 mm drawing clearance. The center of the other eye moves **0.03588 mm**. The nearest fixing is still 0.016 mm away at either endpoint. The posts have room for that motion. Their clearances do not supply any spring torque.

Consider a fixed foot with the existing open profile loaded by a frictionless force through the toe. Take the two edges of the exported cap to the start of the flared end and pair their interpolated points approximately normal to the centerline. Assign an unknown load divided by modulus and gauge. At each section compute the bending moment from the arm to the toe, divide by the cube of the local width and integrate to undo the loaded curvature. Retain chord lengths and a rigid end. This constructs a family of free shapes with the same open position. Sample 201 loads to a trial edge strain of 2%, then minimize the remaining gap within the best neighboring sample interval.

The free toe still misses the closed heel. Across three starts for the flexible span and three discretizations the closest gaps are **0.07176–0.10283 mm** at the drawing clearance. Seating without the drawing gap gives 0.07383–0.10457 mm. The search uses an in-plane linear moment law and the current contact normal at the open stop. The free endpoint alone cannot exclude contact of a different loaded state or establish material limits. A free profile registered to both holes, the clamped position, and the toe path relative to the heel through a push would test which contact and bending mode are appropriate. The viewer retains its prescribed rotation.

```sh
python scripts/moonwatch/evidence/clutch_release.py
```

### Which space can the yielding carrier actually enter?

[Repeat the tooth-tip trial on nine starting beats](evidence/pickup_nine.py). Use the web at rest at either passive reset limit, at zero or at a common intermediate offset. Start the fourth at 0 through 8 degrees. The table reports a sampled route through the teeth in each case. Each number is the final space minus the displayed space in 2.25° pitches.

| Initial web lead |   0 |   1 |   2 |   3 |   4 |   5 |   6 |   7 |   8 | Loaded hand at one drive turn, relative to 360° |
| ---------------- | --: | --: | --: | --: | --: | --: | --: | --: | --: | ----------------------------------------------: |
| Trailing wall    |  −1 |  −1 |  −1 |  −1 |  −1 |  −1 |   0 |  −1 |   0 |                              −5.214° to −3.214° |
| Zero             |   0 |   0 |   0 |   0 |  +1 |   0 |  +1 |   0 |  +1 |                              −2.714° to −0.714° |
| Leading wall     |  +1 |  +1 |  +2 |  +1 |  +2 |  +1 |  +2 |  +1 |  +2 |                              −0.214° to +1.786° |
| Trial +1.45°     |  +1 |  +1 |  +1 |  +1 |  +1 |  +1 |  +1 |  +1 |  +1 |                              −1.214° to +0.787° |

The two passive reset directions produce different captures. On beat 4 at the trailing wall, the tip contact persists through **1.09484° of fourth travel**, into the second pulse. For the intermediate start on beat 8, two neighboring coupling tips bear simultaneously at the switch. Entering one further space on all nine starts is a possibility if that intermediate position can be established. The 1.45° offset was found by looking for a successful entry. Neither passive reset produces it.

Use a common trial friction coefficient of 0.10 on the coupling-to-web contact. On the crest, contact slides toward increasing edge coordinate. At a short unlock recoil, allow the fourth to separate temporarily from the coupling. The coupling can remain stationary if static friction brings the web reaction through its center. The test checks the required friction component and room to separate at each such reversal. With this assumption the delayed entries can continue forward on the same driven flank. On the ordinary driving flanks test both signs of sliding friction.

The torque comparison assumes an ideal fourth contact and pivot. Divide the web torque by the tangential closing force at the coupling center. Along a loaded fourth flank this uses the local change of coupling angle with carrier position at fixed input. At constant carrier force the largest absolute ratio at the tips is 0.31606 model mm. The smallest positive ratio on a driving flank is 1.99856. A resistance between those two levels could hold the web through the tip contacts yet permit a driving flank to turn it. The holding force, friction, timing of free entry and settling after impact remain unmeasured. The hand endpoints also grant a fully loaded shaft at the lap. These samples establish neither a unique path nor an automatic choice of initial web angle.

[Check the reset directions](evidence/pickup_nine.py) on the actual hammer stroke. Stop at 5 and 355 beats after six complete revolutions, lift the brake and sample 401 reset positions. The sweep moves monotonically toward zero by 5°. This exceeds the total play between the two exported web walls, 4.83965°. Keep the web still whenever the staff is clear and move it only when the staff pushes a wall. At each step the operation is monotone in the initial web position. Starting at both extreme positions thus brackets all starts. From −5° both finish at −2.41982° relative to the staff. From +5° both finish at +2.41983°. Pressure between web and staff or inertia could carry the web sooner or farther. This test uses the sweep angle as input and does not establish reset force.

```sh
python scripts/moonwatch/evidence/pickup_nine.py
```

### Can a contact at Stop determine the web angle after reset?

[Bound the clearance at every web angle](evidence/pickup_clear.py). Project each exported brake shoe triangle separately, preserving the concavity. For each point, half the derivative of squared distance from the runner center is the cross product of its rotating pivot arm with the brake pivot position. This is positive at every vertex at both ends of the 2.8° stroke. It is linear on each face and stays positive between those angles by sine interpolation.

At fixed axes even the closest point clears the complete swept rim by at least 0.001122 model mm at Stop. Rotating the shoe another 0.03° toward the rim intersects all three control poses. The small modeled gap cannot decide whether the physical brake holds during Stop. At full reset lift the gap is at least 0.22660. A common section of bore and shoulder bounds parallel brake translation by 0.02830, leaving over 0.19830. The withdrawn coupling clears the web by 0.10962 at any tooth phase. The hammer feet clear its highest detail axially by 0.03999. They can drive the staff through the heart.

Grant **any** web angle in the available play when the brake has fully lifted. Let the web rest until a moving staff flat meets it. The remaining return from ±60° and even ±5° exceeds the 4.83965° play. In the sampled monotone returns that leaves the web at +2.41983° after a positive starting angle, or −2.41982° after a negative one, independent of its earlier contact history. A ±1° return leaves a 3.83965° range in this trial.

This rules out a persistent direct brake, hammer or coupling contact on the rim in these reset poses. It does not identify the angle left after coasting, elastic release, journal motion or frictional drag. A synchronized view of the web port and heart from brake release through seating and the first subsequent tooth contact would distinguish those cases.

```sh
python scripts/moonwatch/evidence/pickup_clear.py
```
