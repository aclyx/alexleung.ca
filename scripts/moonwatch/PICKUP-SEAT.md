# Runner, staff and minute pickup

The [loaded pickup review](PICKUP-REVIEW.md) tests slide travel, rephasing and the remaining gap with both flats seated.

## What the teardown resolves

[DTK 18](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/36/bd/j/o1080086415760513397.jpg) shows the installed runner and transfer. The outer wall of the large opening turns inward near its far end. Register the 800 px print at the staff (408,272) and round port (440,245). The gold edge turns in by about 7.4–7.8 px near 172° clockwise from the port. This compares the local minimum radius with the shoulders at 148–158° and 183–186° using three red-minus-blue thresholds. The inside strip turns gold again near 193–196°. Glare and small changes in the center shift these estimates. The model gives the tongue 0.325 of inward reach and continues the opening to 194.5°. Cutting this profile through the full web is an inference. The dark area could include a shallow recess or shadow.

[DTK 19](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/76/02/j/o1080060715760513400.jpg) shows the thin rim, stepped center and long shaft obliquely. Orient the long shaft horizontally to the right. With the port, near wall and rib provisionally identified, the simulated pickup projects above the shaft while the extra gray shoulder projects below it. The [forked friction spring](REVISION-39.md) points toward this axis in another service. Its loaded position here is inferred. Neither view resolves the pickup's shape, fastening, preload or release on reset. Both views come from one service.

## Clock the port from the rim

[Measure the same service frame as the port test](evidence/runner_clock.py). At [07:01](https://www.bilibili.com/video/BV1dUZ4B2EYr/?t=421) fit the exposed hammer edge opposite the seconds heart. Vary the red cutoff from 145 to 160 and trim the ends of rows 166–189. After the rim ellipse correction the normal runs 148.52–149.21° clockwise from image right. Subtract the separately fitted port bearing of 30.87–31.64°. **If the hammer is seated**, the port leads the heart tip by 116.88–118.34°.

Leave the staff ends out of the fit. Taking their centers as (284,184) and (539,222), with both at equal height and the heart at the model reset angle, gives 116.44–117.22°. Allowing one pixel either way on each coordinate gives 115.88–117.79°. These checks share a single rectified frame. The tilt correction assumes scaled orthography. Neither bevel highlights, depth differences nor optical distortion are calibrated. A whole web thickness of depth difference between the rim and port picks could shift the bearing another 1.82°.

The original DTK 18 estimate was 111–112°. [The cam fit](evidence/cam_registration.py) uses (551,361) and (595,331) at native scale. The 800 px print picks above give an origin about 6 px lower at native scale, consistent with the web lying below the raised staff. Using both print picks in place of the native pair gives 116.87–117.87° before allowing for tilt. This is a sensitivity check on existing picks.

Use 117° at nominal reset. Maximum discrepancy against the hammer fit falls from 6.84° to 1.34° and against the unperturbed staff baseline from 5.72° to 0.56°. Rotate the port, crescent, rib, backing and pads together. Keep the tooth phase and bore orientation. A photograph at one stop cannot distinguish the installed angle from take-up under load. The 2.42° web play follows from the bore chosen to clear the displayed tooth correction. Neither that play nor the shape of the hidden seat is established by the images.

The pad nearest the axis now projects close to the bar centerline at rest, 0.00103 model mm away instead of 0.14428. This does not supply a drive. The pad sits 0.069 above the bar, the backing 0.049 above the bar and 0.003 above the collar. The pad stays over 0.459 radially clear of the collar throughout the slide. With both flats taken up in either direction the pad center projects 0.06455 or 0.06662 across a bar of half-width 0.055. Even allowing 0.000625 lateral motion, a point on the pad axis would miss the bar by at least 0.00892 at both limits. Radial travel along the slot cannot close a transverse gap. The 63 loaded misses remain.

```sh
pdfimages -j "$AUDIT" /tmp/ref
python scripts/moonwatch/evidence/runner_clock.py /tmp/ref-040.jpg
python scripts/moonwatch/evidence/pickup_shoulder.py /tmp/ref-042.jpg
```

## Two bright edges below the heart

In the [upright caseback](https://github.com/nmkr321/watchwireco/blob/af83392462460f79659637b1e5cdc50e8784a26b/watch-wire-engine/library/img/speedmaster-310/06.png), look through the large opening on either side of the heart tip. Two short, bright edges line up parallel to the two modeled posts in that opening. They also appear [at 07:01 in the second service](https://www.bilibili.com/video/BV1dUZ4B2EYr/?t=421), with the upper bridge off.

![The former circular outline crosses each streak at an angle. A flat edge on the revised runner follows the measured points in both views.](evidence/pickup-facets.png)

[Register the two images](evidence/pickup_facets.py) on the toothed rim and round port alone. The runner changes orientation by 48.3–49.2° between image frames. The estimated camera rotation using the fixed runner and transfer axes is −168°. The highlights follow the runner. With the same nominal registration, both outer sample points project at least 0.11 model mm outside the heart, 0.29 outside the brass web and 1.28 outside the modeled pickup. The heart and pickup checks allow ±2.5° in 0.1° steps with the pickup centered.

Use pixel centers and count from (0, 0) at upper left. In the native 1600 × 2000 image, take X 772–779 at Y 1021 and X 827–833 at Y 1019. Each pixel is the local red maximum within two rows. Fit a line parallel to the post centers and a circle centered on the runner. Each gets one fitted distance. Hold both fixed in the 891 × 501 service frame. At each of the 15 projected positions, find peak red across ±4 upright pixels, wide enough to include both predictions. Vary the port thresholds and the upright tilt correction. Across 24 registrations the line gives **0.011–0.027 mm RMS** error against **0.046–0.052 mm** for the circle. The upright fit places the line 0.494–0.505 mm beyond the post centers, with a median of 0.500.

Use a 0.500 mm offset for the steel rim. Carry the same flat into the silver backing, keeping its outer edge 0.004 mm inside the rim. The straight span of 2.80 mm, tangent returns to the retained arcs and continuity behind the heart are inferred. The two highlights could mark bevels or different surfaces. The photos do not establish depth, flexure or attachment to the pickup.

### Check against the exported surfaces

Project the actual triangles and measure the shortest distance from each sampled point to the outer boundary. The combined outline includes both parts, the three pads and caps, and the rib. The nominal comparison uses port thresholds 35 and 120, a face-on upright view, a rectified service frame and scale from the port center distance.

| RMS distance in model mm | Upright before | Upright after | Service before | Service after |
| ------------------------ | -------------: | ------------: | -------------: | ------------: |
| Silver backing           |         0.0714 |        0.0062 |         0.0751 |        0.0144 |
| Steel rim                |         0.0699 |        0.0074 |         0.0734 |        0.0134 |
| Combined outline         |         0.0646 |        0.0074 |         0.0682 |        0.0134 |

Repeat with a second scale from the fine-tooth contrast radius. All three outlines improve in both images across the 48 combinations. The highest combined error drops from 0.1095 to 0.0452 mm upright and from 0.1100 to 0.0540 mm in the service frame. These are sensitivity checks on two images. The samples and registrations are correlated. Reflections, compression, parallax below the web and possible retouching of the caseback limit the interpretation. The projection assumes a common plane.

The [script](evidence/pickup_facets.py) verifies the two image hashes. With the previous GLB as the positional model argument it fails the centered-ring regression. With that file supplied via `--before` it checks both exports at identical registrations.

```sh
pdfimages -j "$AUDIT" /tmp/ref
git show 337942d:public/assets/moonwatch/movement.glb > /tmp/runner-before.glb
python scripts/moonwatch/evidence/pickup_facets.py /path/to/06.png /tmp/ref-040.jpg --before /tmp/runner-before.glb
```

### Could this edge move with the pickup?

[Test the revised backing](evidence/pickup_backing.py) against the exported staff, finger and transfer. The straight edge sits 13.51° from the slide direction. A full reset withdrawal of 0.018987 model mm would move that line by only 0.00443 mm in its normal direction, about 0.12 upright pixel. Static alignment cannot determine whether the edge follows the finger.

The circular bore allows the modeled backing to shift at most 0.001501 mm either way from concentric along the slot. This bound allows arbitrary backing rotation, lateral offset and ±0.1° of collar play. Translating the backing by the reset withdrawal or the 0.024986 mm outward limit intersects the staff. Even granting the entire slide, the backing, rim, pads and caps fall at least 0.19165 mm short of the transfer at every angle.

Compare those same parts with the loose runner in DTK 19 using the [independent rim fit](evidence/pickup_profile.py). Allow any rotation around the staff, even a different angle at each end of the gray shoulder. Across 32 fits, the maximum projected reach falls 5.03–6.12 px short at Y = 20 and 4.10–5.46 px short at Y = 48 on the 800 × 450 scale. Give the lower point 3 px toward the model on **both** axes, the outermost radius at the lowest height and the whole slide allowance. It would still require material at least 0.0799 model mm below the modeled underside. This rules out the whole assembly translating with the pickup or explaining the shoulder at its modeled seat. A loose part could sit at a different height. The images leave flexure, separate layers and any load path unresolved.

```sh
python scripts/moonwatch/evidence/pickup_backing.py /tmp/ref-042.jpg
```

## One possible drive interface

The previous web and backing were solid through the staff. They intersected it even when the display applied a different angle to the fine teeth. Below them, the pickup could rotate freely around a circular staff through a complete turn. The new model cuts two flats into the existing staff. They run parallel to the pickup bar. The web fits over the staff with enough angular room for the model's tooth alignment correction. The pierced backing now has a raised center seated against the web. The pickup collar fits the same flats more closely, with room to slide radially along them. These are inferred surfaces in existing solids. There is no new pin, key or separate clutch.

| Interface                            | Modeled fit in mm                                                |
| ------------------------------------ | ---------------------------------------------------------------- |
| Staff                                | Radius 0.320, 0.528 across opposing flats                        |
| Web                                  | Radius 0.3215, 0.5428 across flats, Z 2.678–2.780                |
| Backing                              | Circular bore radius 0.3215, Z 2.474–2.525, hub reaches 2.678    |
| Collar                               | Rounded ends at radius 0.345, 0.5286 across flats, Z 2.260–2.471 |
| Fork to collar and collar to backing | 0.003 each                                                       |

Relative rotation now has geometric stops in both directions. Motion is still prescribed. The simulation does not calculate friction, backlash under load, elastic return or contact force. A running gap does not prove torque transmission. Part 035 remains a functional approximation pending a clear view of the concealed face.

The [nominal nose dimensions](PICKUP-REVIEW.md#contact-at-the-rounded-nose), pivots, minute ratios, timing and hand positions are unchanged. During forward recoil the nose backs off the tooth while the counter holds. During reset the entire pickup can move inward by up to 0.019 as the two hearts return independently.

### Does a photograph distinguish different staff fits?

[Change only the hidden hole at neutral registration](evidence/runner_bore.py). A copy of the fitted heart seat admits no play. A 0.001 radian turn already puts a corner outside it. A copy of the backing bore allows a full revolution with at least 0.001252 model mm of radial clearance. The present web clears by 0.001342 at neutral and stops on the flats at +2.41983° and −2.41982°.

None of those changes is directly visible from the three fitted directions, assuming the surrounding geometry in the export. All three cuts lie inside a radius of 0.321501. The staff and boss fill a disk of radius 0.35922 at Z 2.784, hiding the cut from rear views within 83.94° of the axis. Under scaled orthography the fitted rim ellipses give 9.53° upright and 29.02° at 07:01. From below, a ray through the backing would have to cross 0.204 in height while staying inside the bore and outside the 0.264 staff radius across the flats. The longest projected chord grazes that inner disk. This blocks views above 60.93° from the underside axis. The 32 DTK 19 fits give 75.56–78.58°.

A registered port can show relative rotation across two exposures. One exposure cannot determine the free angle. At a rectified port radius of 69.4 pixels, moving between the present stops would displace its center by about 5.86 pixels. Track port and heart together from the same camera after both reset directions and through initial tooth contact. A section of the unloaded parts and a torque measurement under axial load would distinguish clearance, elastic interference and clamping.

### Can radial friction drive the staff before the flats engage?

Keep the web at the loaded mesh position and let the straight staff shift laterally inside the bore. Assume frictionless tooth pressure and only the radial bearing reactions on the web. Allow any distribution of those reactions. Even a static coefficient of 0.94 is insufficient throughout ±1.5° of relative rotation in the 63 loaded poses.

- In any shift direction the supporting staff corner projects at least 0.26399 model mm and lies at radius 0.320. Keeping it in the backing limits center shift to 0.001817. The flat gap remains above 0.00094, leaving only the round walls.
- The unshifted radial gap is at least 0.001252. Reaching a wall requires a projection of the shift at least that large. Each reaction normal therefore lies within 46.42° of the shift. Its moment arm is at most 0.01263, from the largest bore radius and shortest wall distance.
- The smallest positive tooth moment per unit force is 2.78356. Call it _m_. For any unit direction _e_, equilibrium requires the sum of _M_ + _m_ (_e_ · _F_) over bearing forces _F_ and their moments _M_ to be nonpositive. The tooth must cancel the resultant force and applies at least _m_ times its magnitude in positive torque. Choose _e_ to equalize the two worst bounds at opposite limits of friction. At 0.94 the sum is positive by at least 0.01078 per unit normal load. Testing the two limits covers intermediate tangential forces by linearity. At 1.00 the bound is inconclusive.

This is a necessary condition for one rigid load path. No coefficient is measured. Axial pressure, staff lean, interference fits, loaded flats, impact and other supports need separate tests.

```sh
python scripts/moonwatch/evidence/runner_bore.py /path/to/06.png /tmp/ref-040.jpg /tmp/ref-042.jpg
```

## Does the modeled drive work without prescribed motion?

The flats can carry torque once seated. The illustrated angles leave them unloaded. [The drive test](evidence/pickup_drive.py) separates three questions using the exported surfaces. Each trial assumes rigid parts without friction or preload.

1. **Can the wheel drive the finger at the displayed phase?** For every staff vertex and bore plane, solve for the first angle that closes the gap. Opposing flats stop rotation in both directions with moment arms greater than 0.16 model mm. Forward drive takes up 2.420° between web and staff, then 0.095° between staff and collar. Hold the web and transfer at their displayed angles and seat both driving flanks. Across seven loaded beats at each of nine whole-beat start phases, the finger would lag by 1.515–3.515°. Its gap to the tooth would grow from under 0.0006 to 0.0384–0.1220 mm. The passive joint alone cannot reproduce those 63 poses.
2. **Would the tip push the right way?** Hold only the transfer. Advance the finger by 0.010–0.023° from the displayed pose to within 0.0000001 mm of contact. Over the seven beats the normal gives the required negative transfer torque, with a signed moment arm of −1.260 to −0.788 mm. But 65–95% of that unit normal points inward along the finger's free slide.
3. **Could the finger slip past the tooth?** The largest modeled withdrawal in five resets is 0.01899 mm. At that displacement the circles enclosing the tip and the transfer are separated by at least 0.00028 mm for every pair of rotations. The collar still fits its flats. An outward restraint is needed to maintain drive against the inward reaction. The silver fork limits axial travel in the model. Its shape alone cannot establish a radial return force.

This rules out the free, rigid interpretation at the displayed phases. Different indexing, friction or elastic loading could change the result. Neither a return mechanism nor an extra physical spring can be identified from these views. The display continues to prescribe angle and slide.

## What is the gray edge in DTK 19?

[The photo test](evidence/pickup_shoulder.py) uses the 800 × 450 print JPEG with the shaft pointing right. It fits the rim at 76–115 px above and below (378,134) and uses the port, wall and rib to set rotation. Varying roll, two grayscale cutoffs and the rim thickness constraint gives 96 registrations. The 90th percentile rim residual ranges from 0.32 to 1.23 px. Before the port correction, allowing ±2.42° of web play placed the tip 56–66 px above the reference. With the revised registration and the audit’s ref-042.jpg resized to 800 × 450, the same test places it 63–72 px above. The gray edge lies 20–48 px below.

Two trial arcs explain that edge equally well. Each uses a radius read from the model and one fitted depth on the near side. Fit on 14 odd rows and check 15 even rows. Z assumes the modeled web underside as a datum. The rows and registrations are correlated. These are sensitivity checks on one oblique view.

| Trial radius in model mm       | Fitted Z    | Median held-out error | Consequence if rigidly attached to the web                 |
| ------------------------------ | ----------- | --------------------- | ---------------------------------------------------------- |
| 2.075, extent of a dark pad    | 2.272–2.298 | 0.228 px              | At least 0.217 mm short of the transfer at every phase     |
| 2.311, reach of the pickup tip | 2.336–2.361 | 0.229 px              | Interference while the transfer should still be stationary |

The longer arc enters the exported tooth outline at 23.5–27.7 s in the earlier registration, 22.5–26.8 s in the revised trial, well before pickup near 59 s. Each of its 29 points intrudes on at least two sampled beats in every registration at all nine start phases. A far-side fit would pass below the wheel. This excludes a fixed, full-reach pickup at that edge and height in this model. The edge could belong to another surface. A view of the hidden face registered to the port and heart, ideally during drive and reset, would help identify it.

## Offline checks

Run from the repository root in the assembly evidence environment.

```sh
python scripts/moonwatch/evidence/pickup_seat.py
python scripts/moonwatch/evidence/pickup_drive.py
# Directory containing img-035.jpg from pdfimages -j on the supplied DTK print
python scripts/moonwatch/evidence/pickup_shoulder.py /path/to/extracted-images
python scripts/moonwatch/evidence/pickup.py > /tmp/pickup.csv
```

- [The seat check](evidence/pickup_seat.py) resolves the staff by its motion tag. It checks the web and backing at the relative phases from operating, control and clutch poses, including partial reset. A separate ±2.25° sweep allows for arc sag between samples. The minimum web margin is 0.00050 and the backing margin is 0.00125. Forcing 2.5° of relative rotation hits the web in either direction.
- At 181 orientations and full withdrawal the collar retains both axial gaps and about 0.00030 at the drive flats. A 0.15° turn in either direction hits a flat with the pickup extended or withdrawn. Moving the collar axially by 0.004 hits a face. A 0.030 translation along the slot hits the staff. Passing the previous GLB as an argument fails the pierced-solid check.
- On seven loaded beats the nose backs away, the transfer, counter and jumper hold, and the counter resumes advancing. Adding 0.002 radians of forward travel against each held tooth causes interference. Five resets span both sides of the minute return boundary. All 1,005 poses clear. Suppressing radial retreat at the 31 poses exceeding 0.018 causes interference in every case.
- [The longer stroke sweep](evidence/pickup.py) checks 330 resets plus a natural crossing. The 1,772 loaded samples give 0.000300–0.000321 tip clearance. At the 1,729 samples where the counter is still advancing, the gap is 0.00029959–0.00030196. Recoil lets the nose move away with the counter held. These distances describe the meshes only.
