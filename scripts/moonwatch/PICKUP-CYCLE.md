# Will the pickup recover before the next minute?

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
