# Will the pickup recover before the next minute?

[The current runner spring](PICKUP-BEND.md) has a single flat U under the collar. Use the new measurements for calculations involving the pressure distribution. The earlier two-patch results below provide the comparison.

[The phase and reset comparison](PICKUP-CLOCK.md) tests these crest positions against the service views and four initial positions of the runner web.

**On the measured model a forward turn can restore extension under a trial pressure law.** A stationary reset can leave the collar almost fully withdrawn. The calculations below follow it from there, including the moment it changes from one driving corner to two. The same loading assumptions can carry a small positive force through the next counter lift. The concealed source of that pressure, the counter's starting angle and the entering tooth are still unresolved.

The [displayed contact test](PICKUP-REVIEW.md) holds both hands at the animated positions. The [sliding solution](PICKUP-LAP.md#could-the-web-stick-to-the-heart-before-taking-up-its-flats) allows an individual phase offset per start and demands large hub friction. Here let the teeth determine the counter angle instead. Distances are in model mm. Sweep angle means staff rotation. Pickup angle lags the staff by 0.09516° when fully seated on the advancing flats.

## Last reset contacts

Start from the [stationary withdrawal trial](PICKUP-RETURN.md). At the indicated counter positions the extended pickup already interferes by at least 0.00327 at −5° of sweep. This calculation grants a different initial counter angle. One reset needs a shift of about 0.201° even to begin. The two choices at minute 6 and minute 16 send the counter in opposite directions.

### Does the reset tip actually pass?

[Continue the stationary reset on the exported facets](evidence/pickup_escape.py). Keep the sweep at −5°, the backing stationary and the alternate initial counter position of the withdrawal trial. Use flat friction 0.04, fork friction 0.20 and backing friction 0 or 0.02, with uniform pressure or the fixed gradient of strength 1 in [the runner load trial](evidence/runner_load.py). These are conditional force balances with unit axial compression and a frictionless nose.

The leading flank first pushes a nose vertex. The crest then traverses the nose facets. Integrate yaw and side slip using the crest's transverse position relative to the bar, ending each integration exactly at the next vertex. Test the sign of the transfer torque on both adjacent faces. At release the radial direction lies between their normals. A plane through the vertex then separates the entire nose from that crest's swept disk. Independent section tests with the slide perturbed by ±10⁻⁷ and ±10⁻¹¹ model mm give separation on the inward side and overlap on the outward side. Those are numerical probes on the mesh.

At minute 16 the first staff reaction would turn negative at transverse nose height 0.005749 model mm with uniform pressure or 0.003837 with the gradient. The remaining corner releases at 0.002879 in both cases. At minute 6 the forward staff flats stay loaded. The incoming branch reaches tangency in all eight trials.

| Minute | Gradient | Backing friction | First tangent after entry | Last tangent after entry | Final slide (model mm) | Largest sampled tooth force per unit axial load |
| ------ | -------- | ---------------- | ------------------------- | ------------------------ | ---------------------- | ----------------------------------------------- |
| 16     | 0        | 0                | 2.00724°                  | 38.00723°                | −0.01869875            | 1.30458                                         |
| 16     | 0        | 0.02             | 2.00679°                  | 38.00678°                | −0.01869873            | 1.43503                                         |
| 16     | 1        | 0                | 2.01572°                  | 38.01571°                | −0.01869916            | 1.32501                                         |
| 16     | 1        | 0.02             | 2.01555°                  | 38.01555°                | −0.01869915            | 1.45751                                         |
| 6      | 0        | 0 or 0.02        | 1.98988°                  | 41.12835°                | −0.01865900            | 1.56147 or 1.71762                              |
| 6      | 1        | 0 or 0.02        | 1.98988°                  | 41.12835°                | −0.01865900            | 1.53915 or 1.69306                              |

At the first tangent the largest exported crest still reaches another 8.10 × 10⁻⁸ model mm at minute 16 or 5.10 × 10⁻⁸ at minute 6. Assume the pickup can rest without shear between hits. Three further larger corners at minute 16 and one at minute 6 reach the full swept radius before reset progress 0.55. This is grazing passage with zero margin. The small crest differences are consistent with export precision. No test here demonstrates a positive running clearance, determines the actual pressure, supplies the hammer load or selects the alternate entry.

### Does the returning staff meet another crest?

[Follow the prescribed heart paths from reset progress 0.55 to 0.61](evidence/pickup_depart.py). At minute 16 the withdrawn pickup has play on both sides. With the collar held fixed, a positive staff rotation of 0.171°–0.186° would reach only the negative transverse flat first. The smallest sampled clearance to the transfer over the entire radial interval is 0.1147 model mm before angular and side play. The next trial tests the actual forces on this first bank.

At minute 6 both forward banks are seated. The stationary result, −0.01865900 model mm, could remain clear throughout the sampled tail. Under graded pressure it would start sliding outward. The next crest permits only −0.015642 model mm around progress 0.565. With backing friction 0 or 0.02, unobstructed recovery would exceed that moving limit by up to 0.003012 or 0.000189 model mm.

Solve the two flat loads and the tooth load from the speed required at contact. Compression is possible from about 0.56360 or 0.56468. By 0.56510 the tooth would have to pull. Interpolating the departure gives progress 0.565086 and slide −0.01562946 model mm. Integrating freely from there avoids any further sampled contact and gives −0.00804952 or −0.01180657 model mm at zero. Halving the progress step from 0.00005 to 0.000025 changes the final slide by less than 10⁻⁹ model mm. This trial assumes the backing turns with the staff and the transfer follows the displayed counter ratio. It does not establish the loaded phase of that mesh or a source of compression.

```sh
python scripts/moonwatch/evidence/pickup_escape.py
python scripts/moonwatch/evidence/pickup_depart.py
```

### Can a single corner recover the forward seats?

[Continue from the minute 16 stationary reset](evidence/pickup_takeup.py) with pressure gradient 1, shear-free backing, fork friction 0.20 and flat friction 0.04. A collar at rest can wait without shear while the staff turns 0.185345°. The negative transverse flat touches first. Follow the relative angle from there to the opposite flat. At each step solve force and torque balance under the distributed fork load and check the direction of slip and dissipation. Independent area and boundary integrals agree within 10⁻⁷ per unit axial load.

The first normal is 0.15801 per unit axial load. The staff turns 4.435 times as fast as the collar. Reversing friction gives slip in the wrong direction, while the zero-slip trial requires a coefficient of 1.31. At 0.187706° staff travel both flats meet and the slide is −0.01869849 model mm. The lower friction reverses and the two compressive reactions become 0.25950 and 0.27071. Following the staff to zero gives −0.00567069 model mm. The pickup still lags the staff by 0.095160°. This is a quasistatic branch through two changes of velocity. Rebound and selection of that branch remain open.

The hammer and bearing loads matter. Include the lateral force as well as the torque at the first hammer contact, where the exported lever arm is 0.51110 model mm. If the upper jewel alone takes the opposing lateral load, the required center of axial pressure falls at least 0.07829 model mm outside the shoulder across the full hammer height. For a force centered through the heart thickness, a single effective height for the lateral reaction would have to be at most 0.30047 model mm above the fork at first contact and at least 0.29799 just after seating. These bounds cover two states. They do not establish how the journals share load or rule out a separate tipping couple. The actual loaded pressure field, hammer contact height, journal clearances and running deflections would distinguish these possibilities.

```sh
python scripts/moonwatch/evidence/pickup_takeup.py
```

### Integration data at progress 0.55

The last stationary tangent precedes this sample. For pickup angle a = heart + α in radians, world displacement is turn(a) @ m.frame @ [s,h]. Positive x follows extension and positive y is 90° counterclockwise from it. These values unreflect the clockwise trial. Keep a fixed pickup pose as a geometric control while the staff turns positive. At minute 16 the −y flat touches alone after the takeup angle below. At minute 6 both forward flats are already seated. Drag on a moving backing may change the actual takeup.

| Minute | Gradient | Back   | s                     | h                        | α (rad)                | World x              | World y               | Takeup (deg)  |
| ------ | -------- | ------ | --------------------- | ------------------------ | ---------------------- | -------------------- | --------------------- | ------------- |
| 16     | 0        | 0      | −0.018698754884170388 | 0.000025949674164961403  | 0.0014903321374644702  | 0.01641562601359799  | −0.008953844436082206 | 0.17230886744 |
| 16     | 0        | 0.02   | −0.01869873161240765  | 0.00002750037464676029   | 0.0014839128545615324  | 0.016414807423900644 | −0.008955301079233197 | 0.17144867793 |
| 16     | 1        | 0      | −0.018699155002448453 | 0.0000057582763027059175 | 0.0016059401321084658  | 0.016426654513807374 | −0.00893439715075118  | 0.18534462896 |
| 16     | 1        | 0.02   | −0.018699147697669893 | 0.000006201419267916327  | 0.0016036361678503001  | 0.016426415897827663 | −0.008934820861576851 | 0.18507188729 |
| 6      | either   | either | −0.01865900078369842  | 0                        | −0.0016608519728945614 | 0.016364928966780264 | −0.008963671689564193 | 0             |

## Return over a full revolution

[Solve slide or sticking in both directions](evidence/pickup_orbit.py). Use the pressure gradient 1, a fixed fork with friction 0.20, staff flat friction 0.04 and a backing moving with the shaft. The shaft always advances. At each station solve both components of force and the in-plane moment. During sliding, shear on the flats and backing opposes their relative motion. During sticking use a common fraction of the limiting shear as one possible solution. The end wall can only push. Follow it until the wall unloads and static shear alone cannot sustain rest.

Compare four initial slides at pickup angle zero, both end positions, center and −0.018699. The table gives the path from the outer end. Angles are degrees of pickup rotation.

| Backing friction | Leave outer wall | At inner wall | Leave inner wall | Back at outer wall |
| ---------------- | ---------------: | ------------: | ---------------: | -----------------: |
| 0                |         76.56045 |     109.23775 |        256.56045 |          289.23775 |
| 0.02             |         96.44421 |     143.71599 |        276.44421 |          323.71603 |
| 0.06             |        Stays put |             — |                — |                  — |

The first two choices bring all four trials to the inner stop by 200° and the outer stop before 324°. At 0.06 each collar can stay at its starting slide. The two forward driving corners stay in compression in 8,863 evaluations. The minimum normal force is 0.2376 per unit axial force. The calculated backing pressure center stays within 0.17766 of the axis. Increasing quadrature order from six to ten and reducing the angular step limit from 0.04 to 0.015 radians shifts a wall event by at most 0.000034° and the sampled slides by under 0.000000016.

[Continue from reset without replacing the collar](evidence/pickup_cycle.py). At staff zero the pickup angle is −0.09516°. Starting there with the computed slides gives the same final extension angles. Return is possible after either reset at zero backing shear and the minute 6 reset with friction 0.02. Use zero backing shear in the subsequent load and thrust test. This grants forward rotation following the reset. It does not supply the reset hammer force, the restart impulse, the reverse movement between beats or the pressure under the fork.

## When can the jumper finish the step?

[Seat the jumper directly on the teeth](evidence/counter_load.py). Use a 0.000000095 measurement gap at the shoe. Solve its angle at 257 positions over a full pitch. Use the nearest surface normal to calculate the signed moment at the counter. The flanks switch at −0.000412 pitch in the valley and **0.503599 pitch at the crest**. The shoe still resists at the displayed halfway point. This is a result for the exported facets, sensitive to the form of the tips.

Seat the straight leaf at its initial playback angle. In that frame solve the required height and slope of its loaded surface against the heel. Use small cantilever bending to the loading station, a tangent continuation beyond it, and the 32 free intervals of the mesh. The surface residual at the heel stays below 0.000000011. A straight stress-free blade presses against the heel only between **0.19628 and 0.80601 pitch**. Maintaining contact all the way to the valley needs approximately **0.006782** additional reach. A stress-free blade just reaching that point still has zero force there.

As a scale estimate grant this free offset across the small variation of loaded span, 5.119–5.139. With cantilever stiffness divided by Young's modulus equal to 3I/L³, the peak force divided by modulus would be about 4.52 × 10⁻¹⁰ mm². This does not determine a preload, a torque ratio relative to the fork, or the time to settle.

### Can that load reach the nose?

At the measured valley the transfer has **0.31469°** of play. Enclose the pickup at every intermediate slide by the convex hull of its two extremes. At the middle transfer angle subtract the maximum displacement over half the backlash and a 0.0006 allowance. An interval bound then leaves at least 0.00256 through 350° of pickup rotation. Sample the nose taking up the free play in 32 intervals. At full extension the sweep makes first contact at 351.6428° and begins to lift the counter at 351.8554°.

Assume fixed axes and frictionless teeth. At each incoming counter position take the actual moment arms at the heel, the shoe, both sides of the gear mesh and the nose. Seat the finger at incoming contact and balance the torques. The maximum nose force per unit leaf force is 0.1098. Independently bound what the flat contacts and the upper jewel can support given unit fork pressure. Use the [trial external resultant](PICKUP-RETURN.md#where-does-the-upper-jewel-carry-the-load) anywhere within the 0.009 common vertical overlap of the coupling and raised web. The bearing pressure center is affine in the height so both ends bound the interval. With the nose acting at collar mid-height the most restrictive sampled station admits a leaf force up to 11.31 times the axial fork force. At the web midplane, which requires raising the coupling, the corresponding limit is 9.95. These are quasistatic feasibility limits. No measurement establishes either spring force or the drive torque available.

The last resisting sample is one millionth of a pitch before the crest. It requires **358.49947°** of sweep, up 0.05263° from [half pitch](PICKUP-LAP.md). Hold the finger and start just beyond the crest. At six sampled positions the counter first traverses backlash. The gear reaction then changes sign. A positive leaf force would drive the transfer clockwise, and the nose remains clear through the sampled descent. The smallest clearance is the numerical probe gap while taking up play. This test does not model a snap, impact or bounce.

### Does the drive get there?

With the web thrust faces seated and the [displayed tooth choice](PICKUP-LAP.md#one-turn-of-the-fourth-wheel), **only beat 1 of nine** reaches the last resisting position by a complete input revolution. Its margin is 0.03747°. The other eight are 0.21314°–1.96378° short. One space farther ahead gives all nine a margin of at least 0.28621°. The [entry counterexample](PICKUP-LAP.md#can-the-entering-teeth-select-the-next-space) still applies. The same shift also creates 20 clashes in 63 trials with the displayed counter law. Applying an unconditional tooth shift in playback would bypass entry and would spoil other engagements.

```sh
python scripts/moonwatch/evidence/pickup_orbit.py
python scripts/moonwatch/evidence/counter_load.py
python scripts/moonwatch/evidence/pickup_cycle.py
```

### Is the straight leaf angle fixed by the seat?

[Inspect the jaw clearances and seat the rocker journal](evidence/counter_journal.py). The straight strip in the viewer follows the heel with a deliberate drawing clearance. The brass post starts 0.066 model mm above the strip and the bed starts 0.006 above it. With a fixed rocker axis, a 0.001121 rad turn about the spring root would close the seated heel gap. Both jaw gaps would remain open at 0.01008 and 0.00620. A transverse shift of 0.006782 would also close it. In the registered DTK 17 frame the turn moves the tip by 0.292 px and changes the mean error at five marks from 0.95 to 1.01 px. These changes are too small to establish the free shape.

Clearance alone cannot produce a restoring moment. Try seating the straight strip between the lips, keeping its longitudinal position. To carry a heel load beyond the clamp the upward reaction must be nearer the heel. The corresponding diagonal puts the contacts at stations 0.940 and −0.179, but opens the heel gap to 0.14218 model mm.

The pivot also matters. Let the rocker shift until the actual post supports two faces of its 16-sided bore. Solve for both contacts, the shoe and the bent heel at 69 stations. Both journal reactions and the tooth force are compressive per unit hypothetical spring force. The straight playback strip would miss the heel by 0.01412–0.02457 model mm throughout these samples. An inferred 0.004058 rad turn just reaches this valley. In this trial the valley and crest are at 0.023254 and 0.522482 pitch. The gold bushing remains clear by at least 0.00036 model mm.

These are local alternative fits. The final trial grants a fixed spring root, and a free shape just reaching the valley has zero force there. It does not establish how the strip is held, select a loaded tooth phase or predict preload. To distinguish the trials, measure the rocker center against the post while indexing and the strip at both the jaws and heel before and after unloading.

```sh
python scripts/moonwatch/evidence/counter_journal.py
```

### Can the next tooth hit a stopped pickup?

[Repeat the release test over all 60 tooth pairings](evidence/counter_runout.py). Use the extended collar, fixed axes and the jumper's measured reversal on each of the 30 counter teeth. The same pair returns after two turns of the counter and three of the transfer. Grant a single rising stroke, hold the sweep at its last resisting position and let the jumper drive the transfer on the opposite flank. This is a test of the outgoing path. The counter has to reach the crest first.

The incoming tooth touches at about 351.643° of the hand. The counter starts moving at 351.855° and the last resisting position is near 358.499°. The test checks for the opposing reaction on the nose and a driving reaction on the transfer at all three stations. At the next valley the transfer has advanced one 18° pitch. Grant arrest there. The finger then has more than 0.05 model mm clearance to the end of the turn and can reach the next incoming contact without any intermediate collision. The outgoing checks bisect each angular interval until the midpoint gap exceeds the furthest possible vertex travel. They also check that the ending contact and the next starting contact agree, including the wrap at minute 60.

Now allow the transfer to coast farther, keeping the pickup still. **A further 2.619° of transfer rotation brings the following tooth into the pickup.** Both torque and radial reaction matter. This encounter would turn the pickup forward while pushing it inward. With the transfer held at the new obstruction, seat the 30-tooth counter on both limits of the backlash. Its overshoot is about 1.542–1.752° beyond the previous valley. Both limits are already on a resisting flank.

For an energy scale, rotate the straight leaf at the root just far enough to reach the most distant valley. This requires 0.001121 rad on the fixed pivot. At each station use the deflection _d_ and span _L_ at the heel. The energy stored by a point-loaded cantilever is `3 E I d² / (2 L³)`. Subtract the energy at the valley and divide by the energy released from the preceding crest. At the two limiting contacts, the leaf has regained about **22.7% and 27.8%** of that release. These are elastic costs under the chosen free shape. Actual loss at the gear reversal, friction, external work, residual motion of the sweep, damping and preload are unknown.

This distinguishes a clear single-step path from an automatic stop. The second hit is a possible obstruction before the next crest. It does not establish a double count. Measure the counter's peak angle past the resting mark and the simultaneous pickup angle after stopping at the crest. A counter that reverses before the computed interval would avoid this hit under the tested conditions.

```sh
python scripts/moonwatch/evidence/counter_runout.py
```

## What drive angle would carry the displayed counter through all 63 readings?

[Work backward from the counter](evidence/pickup_upstream.py). Keep the tooth space selected at engagement. At each of nine starts and beats 353–359 seat the transfer against the counter, extend the collar to its outward stop and solve for first nose contact. Apply the 0.09516° collar and 2.41983° web take-up. Move the upstream gears at their nominal ratios to identify the corresponding space, then solve for both loaded flanks. Check the result in the other direction. Start from the solved fourth wheel angle alone and seat the coupling and web again. This also checks the raised finger and web against nominal tooth heights. The worst difference in pickup angle is below 0.00000000057 rad.

**The required fourth wheel lead is 0.909885°–3.302802° relative to playback.** Within each start it falls monotonically by 0.39178°–0.39292°. Even a different constant input correction for every start cannot align all seven samples. The [fixed input trial](evidence/pickup_chain.py) measures 63 misses at neutral extension. Here the counter reading is fixed but the input and extension are different. These are inverse solutions for the resisting part of the stroke. They do not show which space was entered, how the finger reaches its outward stop or how many minutes advance during one sweep revolution.

### Which reactions would support those contacts?

Take the instantaneous ratio of counter leaf force to axial fork force as a trial input. Grant ideal axes and frictionless tooth flanks. Use the [linear fork pressure field](evidence/runner_load.py) at strength 1, fork friction 0.20, static friction of up to 0.04 at the collar flats, and zero backing shear. No force or coefficient here was measured on a watch.

Trace the shoe and gear moments to the nose. Solve the collar forces on both flats and the end stop. Take the actual coupling tooth normal needed to oppose the nose and fork torque. Balance it across the loaded web flats with equal shear in the same spatial direction. The required static coefficient for this construction is 0.00195–0.00886. [Radial support with open flats](PICKUP-SEAT.md#can-radial-friction-drive-the-staff-before-the-flats-engage) has a different set of reactions.

Use the [raised stack](evidence/runner_thrust.py). Place the nose load at collar mid-height. Allow the gear reaction at any height shared by the lifted web and all parallel coupling positions, 0.415–0.424 mm above the fork face. Apply the upper radial reaction anywhere along the jewel land, 1.500–1.687 mm above that face. Balance both tipping moments and check the required thrust center against every shoulder edge. It depends linearly on both heights at fixed force, so the four corners bound each edge. The [earlier estimate](#can-that-load-reach-the-nose) granted a driving couple and an independent resultant near the gear.

- At equal leaf and axial forces all 63 solutions have compressive collar reactions. The drive torque per unit axial force ranges from 0.09989 to 0.26429 model mm. The thrust center stays at least 0.06579 mm inside the shoulder.
- The first limiting force ratio over all tested positions and heights is 1.36379. At a ratio of three, 36 samples still work at every tested height. At each of the other 27, one shoulder edge excludes the entire height range. The largest such minimum violation is 0.21914 mm.
- With an additional ideal radial support at Z 1.000 mm the moment equations admit a centered thrust at both ratios. The centered model has radial clearance at both journals. It does not deliver these ideal reactions without displacement or another support. Shaft tilt and the associated changes in gear and flat contact remain unresolved.

Measure the leaf load, fork compression, fourth wheel phase and both staff displacements simultaneously through rollover. Include runs interrupted before and after the jumper crest and both reset directions. Neither an instantaneous balance nor a free angle inferred from one still determines the return.

```sh
python scripts/moonwatch/evidence/pickup_upstream.py
```
