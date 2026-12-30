# Seconds stop, sliding pinion and selector

## Re-seating the yoke on the round follower

The return stud and the spring tip have radii 0.148 and 0.120 model mm in the drawing. A regular 20-sided stud loses 0.001822 mm of support between vertices. This exceeds the entire 0.0001 mm numerical separation used to solve the linkage. Even a perfectly tangent circular solution then leaves a visible gap under magnification.

Limit the maximum radial loss per part to one quarter of the numerical separation. For a polygon with n sides and vertex radius R the loss is R times (1 − cos(π/n)). Round the side count up to complete quadrants and use the same stud polygon in the lever calculation. The [mesh test](evidence/keyless_contact.py) independently measures the smallest radial support from the actual hull planes. It finds losses of 0.00002476 and 0.00002453 mm at 172 and 156 sides. The original neutral shift window retains its conservative allowance for play.

| Quantity in model mm unless noted                    |  20 sides |   Refined |
| ---------------------------------------------------- | --------: | --------: |
| Largest spring tip to stud gap, 360 poses            |  0.003365 |  0.000146 |
| Largest driven lever to stud gap, 494 poses          |  0.000245 |  0.000115 |
| Sliding pinion X at full pull in playback            | −8.288190 | −8.285632 |
| X after seating the entire chain on the actual faces | −8.288811 | −8.286011 |
| Stop rotation in playback, radians                   |  0.190997 |  0.191980 |
| Bend radius with the fitted root held fixed          |  0.739567 |  0.735141 |
| Rigid seated stop to swept rim                       |  0.001346 |  0.000928 |

At the winding end the revised clearance from the nearest sharp corner is 1.01225042 mm. At midstroke the value is 0.51314825 on pull and 0.41266824 on insertion. Projecting the edge of the high flat after its 0.007 mm bevel gives 1.01458514, 0.51448471 and 0.41376648 mm respectively. The assembly test checks the independent mesh distances against these three projections at the previous tolerance.

The root, pin diameters, bore, groove and balance remain fixed. The revised bend follows from the same rim tangency construction as before. A fixed post still leaves clearance when the pulling faces actually seat. This is why the rendering, which places the tip within 0.0001061 mm of the held rim, does not demonstrate a braking force. Neither the drawing separation nor the inferred radius is a factory measurement.

### Does finer curvature change the seated hairpin?

The [wire trial](evidence/stop_hairpin.py) keeps the post and wall fixed. With 172 follower sides and 156 toe sides it finds three local pairs of active inner edges, numbered from the short leg. At each change of seat, solve for equal bend and test both sets of compressive reactions separately. Moving from (0, 3) to (3, 6) at 0.036733 rad changes the required wire position by 0.006833 mm. Moving from (3, 6) to (6, 10) at 0.078364 rad changes it by 0.002035 mm. These are alternate static placements. A physical transition would need a continuous path between them.

The zero-bend trial first touches at 0.008731 rad. All 129 sampled placements still pass the independent mesh contact checks. Only 111 balance a positive restoring moment under the four assumed normal reactions. In the other 18, edge 3 of the wire would have to pull on the post. Opening that contact by 0.000001 mm reduces the required bend while preserving the other three contacts. Both alternate pairs penetrate the post at those stations. At zero bend the unit moment is a probe, since a relaxed wire has zero load there.

The supporting normal changes from a follower face to a toe face at 0.018374 rad. The reaction becomes compressive, then crosses zero again on that same face at 0.021741 rad. The next facet takes over at 0.021806 rad and restores compression. The [circular control](evidence/stop_circle.py) substitutes the two nominal radii on those contacts only. It still finds mixed reaction signs at the first 17 stations and a change to compression at 0.018414 rad. The brief second loss disappears. At 0.021770 rad the reaction per unit restoring moment is −0.000052 with the mesh and +0.025477 with circles. The control has two changes of seat at 0.036908 and 0.076470 rad. Its full-pull bend is greater by 0.0000042 rad.

At full pull the wire shifts by (−0.007489, −0.006606) mm. The short leg rotates 0.007628 rad and the trial bend is 0.075420 rad. The signed yoke moment arm is −2.9778 mm, and each unit of applied follower pressure adds 0.38981 to the outward stem force needed for equilibrium.

The [free bend trial](evidence/stop_set.py) gives a limiting modulus ratio of 0.25031 at zero set, or a required free bend of at least 0.056542 rad for equal moduli. Below that bend, 77 initially compressive stations would reverse their reaction signs and 18 already require mixed signs. Only 34 of the 129 stations remain above threshold. The loaded branch would begin at 0.064506 rad on the yoke, between 77.0 and 77.1 percent of pull. On release, the threshold is crossed between 74.5 and 74.6 percent of that same outward stroke. These limits apply to a single deformation mode and the tested contacts. Free shape, friction, other supports and actual motion under load remain unresolved.

### How much return torque can the setting finger oppose?

[Repeat the compliance calculation](evidence/stop_bend.py) after seating the new follower. The measured gain in spring bend per yoke radian is 0.921725. A relaxed, single-mode hairpin now requires at least 5.944 × 10⁻⁸ mm³ of torque per unit modulus at full pull. The existing lip can oppose at most 1.488 × 10⁻⁸ in the same units under the trial conditions. At a lower return load, compute the maximum sustained stem push using both inscribed and circumscribed friction cones. At a follower load per modulus of 3 × 10⁻⁹ mm² the bracket is 1.00324–1.00481 per unit follower load. At the matched load per unit width of the wider historical neck it is 0.99836–0.99993. The change of contact normal matters even at this small displacement.

### Why do five journal directions fail to seat?

With the revised yoke at full pull, the [five-contact scan](evidence/stop_support.py) seats 67 of 72 directions of journal displacement. From −125° through −105° in 5° steps, the lower bearing prevents convergence. To isolate its contribution, [omit it from the fit](evidence/stop_azimuth.py). Fix the direction of displacement and the lean about X. Solve for radial shift, height, lean about Y and yaw using the upper bore, blind floor, winding shoulder and balance. Sweep the X lean from −0.016 to +0.016 rad every 0.002 rad and refine near the largest clearance. Reapply the resulting rigid pose and measure each of the four gaps on the original triangles. All fall within 10⁻¹⁰ model mm of the 0.0000002 mm target.

In all 196 sampled fits at these five directions, the journal intersects the lower wall. In angular order the smallest radial shifts of the journal alone that would clear the wall are 21.69, 147.30, 190.04, 166.02 and 69.54 nm. These shifts measure sensitivity along one direction. They do not measure penetration depth. At the neighboring −130° and −100° controls the lower gap reaches 28.48 and 89.62 nm. Both controls also pass the original five-contact solver. Other branches, different supports and the dimensions of the actual bearing remain open.

### Can the square support the new seat?

[Check the straight lands](evidence/stop_square.py) at both drive directions, 16 stem rolls and two return loads. With the original 0.002 mm end exclusions the full circular friction cones rule out one of the 64 trials. It is the positive direction at 24° with the extra unit of opposing torque. A separating twist gives at least +0.00004477 work on every permitted reaction and −0.00004477 on the required load. At 26° a finer set of inscribed force directions finds a valid balance.

Including the full straight portions permits all 64 trial reactions. The limiting case can use a 0.0017 mm inset, but fails at 0.0018 mm. Such sensitivity to the ends means that a measurement of the real corner bevels matters. No axial preload follows from the shape of the flats alone. At zero torque the earlier exclusion for straight lands still applies. The two trial return lips now leave 0.05341–0.05346 and 0.05414–0.05420 mm of rim clearance after backing off. The load paths and friction coefficients remain hypotheses.

```sh
python scripts/moonwatch/evidence/keyless_contact.py
python scripts/moonwatch/evidence/stop_support.py --scan
python scripts/moonwatch/evidence/stop_azimuth.py
python scripts/moonwatch/evidence/stop_hairpin.py
python scripts/moonwatch/evidence/stop_circle.py
python scripts/moonwatch/evidence/stop_set.py
python scripts/moonwatch/evidence/stop_square.py
python scripts/moonwatch/evidence/stop_detent.py
```

## Seconds stop after #458

The following measurements document the earlier 20-sided return contact through `81df943`. Use the revised results above for quantities that depend on the position of the follower.

### What drives the lever

On a pull, the stem slot takes up clearance at the lever stud. The flank then moves the yoke, its toe moves the sliding pinion, and the winding shoulder reaches the short horn. On insertion the surfaces exchange roles. Retain each loose coordinate at its previous value until a wall catches it. Each travel limit is monotone along a stroke, so saving the coordinates at direction changes preserves this play even when a frame spans most of the stroke.

- The 20-sided stud and toe use the support of their active vertex. The loaded follower tracks the tangent of the path used to cut the lever, assuming the visible yoke spring can return it. Extend that path two construction stations toward winding. Previously the polygonal stud could reach the short joining edge below the first tangent and interfere by about 0.0006 mm during a trial pull.
- At small angles the horn bears on a bevelled corner. As the flare rotates through its taper, the working point on the winding side migrates to the outer end of the flat land at radius 0.565 mm. The other shoulder catches the opposite corner on insertion. The existing folded stock, groove width, pin diameters, toe and post position are unchanged.
- Use a 0.0001 mm numerical separation at the driven faces and swept balance rim. This export allowance carries no implication about oil thickness. The lever tangent is a local approximation. The loaded gap to the actual faceted follower spans 0.000097–0.000245 mm, and the gap to the circular return end spans 0.000122–0.003365 mm. The latter still depends on tessellation.

### Why change the bend?

The former 0.670 bend radius assumed a centred horn. The marker on dtK 34 locates the fold root better than it locates the pressing surface. Keep the root at (7.07062436, −1.52870840) relative to the post, the blank normal at 0.534756205 radians and transverse shift 0.250. At full pull the loaded position gives a slider X of −8.288190 and an angle of 0.190997 radians. Project the vector from that rotated root to the balance staff onto the working normal. Subtract the balance radius, half the stock thickness and the numerical separation. The inferred bend radius becomes 0.739567 mm. The contact line is 0.17165 mm across the upright, within the unbevelled leading edge at 0.220.

| Full pull, first held phase · model mm                                       |     #458 |  Revised |
| ---------------------------------------------------------------------------- | -------: | -------: |
| Playback, winding shoulder to horn                                           | 0.010356 | 0.000101 |
| Playback, tip to faceted rim                                                 | 0.004744 | 0.000101 |
| Back off only the horn to its driving face                                   | 0.022570 | 0.000273 |
| Seat every pulling face against the exported meshes on a fixed vertical post | 0.072589 | 0.001346 |

The last row is a separate zero-clearance experiment. The numerical allowances and the follower approximation accumulate. A residual gap remains in this rigid, fixed-post case. The reconstructed kinematics demonstrate an available drive path under the stated assumptions. They do not establish force balance, dynamic braking torque, friction, preload or the watch's actual bend radius.

There is a photographic tradeoff. Using the same plate registration, the high-face error rises from 8.87 to 9.71 px in the 800 px print and the silhouette overlap falls from 0.446 to 0.425. Including the 0.003277 rad insertion angle in the revised model gives 10.29 px and 0.399. The upper edge in the loose dtK 35 transfer moves 4.63 px downward before that rotation. Resolving foreshortening at this height needs a calibrated side view under load. The preserved bend root is a fit input.

### Arrest and release

A full stem stroke can arrest the train only with the stud, lever, toe and horn on the pulling path and the rim projection inside the actual width of the upright. The old radius fails this check. With no established preload, reversal releases the applied thrust immediately. The horn can remain near the rim while the opposite shoulder takes up play. A brief push and re-pull while it is parked cannot reapply the hold until the stem reaches contact again. This is a unilateral contact model. The decay of the actual normal load is unknown.

The 2.5 ms replay puts first lever, pinion and horn motion at 30, 45 and 57.5 ms on the initial pull, then 30, 47.5 and 60 ms on insertion. At midstroke the sharp section gives gaps of 0.51554 and 0.414995 mm to the swept rim. At the flat beyond the 0.007 bevel the gaps are 0.516893 and 0.416111 mm. The two 33-position tooth sweeps retain neutral samples 10–23 and 9–22 from winding. The 812-state replay includes four intermediate reversals and a 280-state setting turn. The earlier 2,128 angular stock probes still run on the centred fixture. An independent projection over all 812 poses found a maximum difference between swept and faceted rim gaps of 0.00005015 mm, down from 0.00379701.

Run `python scripts/moonwatch/evidence/keyless_contact.py` and `python scripts/moonwatch/evidence/assembly.py` against the regenerated asset. The latter also accepts `--centred-458 PATH` to reproduce the original bands with the uncompressed #458 GLB. In `selector_reversals.mjs`, `--centred` is reserved for nominal stock and historical comparisons. The normal replay includes play.

In 446 frames with the horn moving and 280 setting frames, take unit reactions from the actual closest points on each pair of meshes. The lever stud and yoke toe moments change sign on reversal. The yoke follower and visible return spring act in opposition throughout. The axial normals at the toe and horn oppose one another and the horn drives the correct sense of rotation in both directions. Minimum moment arms in model mm are 2.016 at the stem stud, 3.377 at the follower about the yoke, 0.864 at the same interface about the lever, 2.941 from the return spring, 6.138 at the toe and 2.574 at the horn. These are local directions of force transmission under the assumed contacts. Simultaneous force magnitudes remain undetermined.

### How wide is the lower post?

[Measure two services independently](evidence/stop_diameter.py). On [the loose DTK 35 lever](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/99/69/j/o1080060715760513827.jpg), take the same 32 cuts through the bright top face. If circular, its projected major axis is perpendicular to the projected post. A round cylinder keeps its width in that direction under scaled orthography, regardless of post length and tilt. Take the dark pixel centers on opposite sides of the rounded projection, in windows X 618–628, Y 221–226 and X 656–666, Y 207–213. The extreme span along this axis is 40.49–45.54 px across cutoffs 115–190. The post-to-bend scale of 66.58 px per model mm gives 0.608–0.684. A diameter of 0.422 spans 28.10 px. Continuing the existing 0.680 boss to the foot gives 45.27 px. The top diameter, veiling glare, uncertain boundary and identity of the rounded projection limit that inference.

[At 02:52 in the second service](https://www.bilibili.com/video/BV1dUZ4B2EYr/?t=172) the lever is out. On the 891 × 501 audit frame the inner dark spot near (485.4, 430.8) has a major diameter of 28.46–30.73 px across grey cuts 60–170, estimated as four principal standard deviations of the filled region. Transfer six channel marks to DTK 34 by similarity, affine and projective fits, then back to the thirteen frozen plate controls by similarity and affine fits. Repeat omitting each channel mark. The least expansion at this spot is 0.02428–0.02686 model mm per pixel. Using that scale for the major diameter gives 0.691–0.825, median 0.739. A 0.696 seat falls at the low end. The darker opening could be a recess above a narrower bearing. This frame does not resolve a running fit or seat depth. The trials reuse two images and give sensitivity ranges.

```sh
pdfimages -j "$AUDIT" /tmp/ref
python scripts/moonwatch/evidence/stop_diameter.py /tmp
```

### Does the post stay in the plate?

[Matched sections and photographs](evidence/3861-review/stop-bearing.png) show the alternative used here. Extend the existing 0.680 boss through a 0.696 seat to the next intact plate layer at Z −1.864. Keep 0.007 at the end and 0.008 nominal radial clearance. This lengthens the post from 0.480 to 1.244 and increases installed engagement from 0.093 to 0.857. The choice of the plate deck is an **inference**. It avoids adding a cap or keeper. The post centre stays at the registered location. A counterbore above a narrower journal remains possible.

On #458 a lift of 0.100 cleared the seat at five crown positions. Now a vertical lift of 0.366 meets the underside of the fixed centre bridge at Z 2.066 with 0.491 of engagement left. The [continuous bound](evidence/stop_bearing.py) subtracts the maximum sweep between angular samples over −0.03 to +0.24 rad. Minimum horizontal cover is 0.576. Allowing up to 0.011 of post displacement and 2.1° of lean in any direction still leaves 0.460. Interception occurs by 0.655 of lift and leaves at least 0.163 of straight journal at the section through Z −1.030. These bounds cover the observed tilted solutions. They do not exclude every possible escape path, determine endshake or depend on a rotating wheel acting as a retainer.

### Can a seated lever brake in either direction?

[Seat the five contacts](evidence/stop_support.py) independently of playback. Start at the slider X of −8.288811 obtained from the exported pulling faces. Allow the upper and lower bore, floor, horn and rim to support the lever. Solve for the post translation, lean and yaw. Each of 16 pinion rolls and five directions of journal displacement (−50° through −30°) reaches those surfaces within 0.0000002 model mm. Horizontal travel is 0.007788–0.007795, downward travel 0.005656–0.005668 and lean 0.232–0.234°. The yaw correction is −0.1713° to −0.1330°. The other shoulder catches after 0.01891–0.01906 of withdrawal at fixed roll. These are possible poses, independent of the nominal vertical post used for drawing.

Test force and moment equilibrium with unilateral reactions. A separating virtual motion rules out equilibrium when all friction coefficients are at most 0.25. With the pinion at rest and a coefficient of 0.50, explicit forces inside the friction cones support both signs of rim torque. The negative extrema are −0.424 to −0.391 and the positive extrema +0.788 to +0.847 in model mm per unit total normal load. These are feasibility witnesses. No load, drag or braking time has been measured.

A turning pinion gives the horn a **specific** slip direction. With that restriction neither sign can hold at coefficients up to 0.30. For this seating with the post on the floor, negative X rotation still fails at 0.50. Positive X rotation has a feasible example at −40° in all 16 rolls with horn drag 0.40 and the other coefficients 0.50. Scanning the first roll every 5° seats 66 of 72 directions. All 66 give the same exclusions. Six from −125° through −100° fail to converge or change contact faces. Treat those six as unknown. A real mechanism may redistribute pressure, change contact set or flex. A loaded side view in **both** setting directions, a section of the journal and measurements of friction or preload are needed to choose between them. Arrest of the balance remains a simulation rule after the load path closes.

### What if the post rises off the floor?

The exclusion for negative X rotation depends on where the stop bears. [Test a second seating](evidence/stop_lifted.py) with the same stem, lever, yoke, pinion and balance positions. Let the journal touch **opposite** walls at the upper and lower bore and the underside of the folded arm rest on the plate at Z −1.000. Choose one trial direction of journal shift, −30.964° from +X. Solve its magnitude, lift, lean and yaw against those three contacts, the horn and the rim. This direction comes from a search on the exported surfaces. The photographs do not measure it.

Across the 16 rolls the post rises 0.045096–0.045190, leaving 0.045746–0.045839 to the floor. Lean is 1.1271–1.1273° and the yaw correction is −0.2056° to −0.2050°. The closest other group in the assembled replay is the bridge at 0.13978. The shoulder normal alone gives a positive moment about the lean axis through each of the two journal contacts and the bend. The opposite shoulder reverses all three signs after 0.017694–0.017719 of withdrawal at fixed roll. These moments describe one force at a time. They cannot predict whether the lever lifts during a pull.

At each roll let horn friction follow the tangential velocity of the turning pinion. Give drag a negative sign for rotation about −X. Normalize the sum of the normal forces to one. For each sign of rim torque maximize the least of the five normal loads and the signed torque divided by the contact radius. This tests whether all five contacts can carry compression together. Check the resulting force and moment sums and all circular friction cones.

| Signed horn drag | Friction cap elsewhere | Result at all 16 rolls                                                                |
| ---------------: | ---------------------: | ------------------------------------------------------------------------------------- |
|            −0.40 |                   0.45 | Both torque signs, reaching −0.01958 and +0.00727 model mm per unit total normal load |
|            +0.35 |                   0.45 | Both torque signs, reaching −0.22616 and +0.24713                                     |
|            −0.30 |                   0.40 | No equilibrium. Minimum separating margin 0.00765                                     |
|            +0.40 |                   0.50 | No equilibrium. Minimum separating margin 0.00622                                     |
|   Shoulder clear |                   0.50 | No self-support. Minimum separating margin 0.10093                                    |

Scale each positive-load solution to unit horn load before interpolating. Convexity of the remaining cones gives solutions for every signed drag between −0.40 and +0.35 at cap 0.45. Each exclusion uses strictly positive virtual work over the allowed reactions. The two tests with fixed sliding drag constrain the full direction of the horn force. These are sensitivity tests with separate force distributions, one held balance phase and no applied preload. A loaded side view resolving the gap beneath the post and the bend during a pull and both directions of setting would test the inferred seating. Friction, compliance, available torque and release timing remain unmeasured.

### What would keep the pinion pressing on the horn?

Use the [same 16 lifted poses](evidence/stop_feed.py) and normalize to unit horn normal force. Assume ideal rocker bearings, an axially free pinion driven in rotation and no axial reaction from the gearing. On the pulling faces the yoke toe pushes the setting shoulder and the winding shoulder pushes the horn. For signed horn drag between −0.40 and +0.35, taking only normal reactions upstream requires 0.99882–1.00017 at the toe, 1.80777–1.81021 at the follower and **0.77534–0.77639 of outward stem tension**. These ratios follow from axial force balance on the pinion and moment balance about the yoke and lever pivots. Even allowing either sign of in-plane tangential reaction up to half the normal force at the same stud and toe contacts, the required stem tension remains positive at 0.64539–0.94053 per unit horn load.

The deformed yoke return clears its follower by 0.00325. The upper setting stud clears the jumper by 0.00875. Both carry zero pressure in this rigid seating. If the return spring pressed on the follower along the nearest normal, each unit of spring force would increase the required stem tension by about 0.376.

Friction at the lever flank could resist backdrive. For a unit normal force the moment arm is 0.86447, with 3.15486 in the opposing tangential direction. At a tangential force ratio of 0.27401 the reaction passes through the lever pivot in plan and the yoke still has 3.59921 of effective arm. A static coefficient at least this large could sustain an existing load with no axial stem tension under these assumptions. During a pull the relative motion gives friction the opposite sign. The test cannot establish preload, actual friction, bearing capacity or the timing of release.

### Could the upper setting pocket take over when the crown is released?

[Replay the upper stud against the exported finger](evidence/stop_detent.py) from the loaded pull. The prescribed finger bends away, retaining 0.00794–0.00929 of clearance in 257 samples through 0.04 rad of lever return. Test two fixed alternatives, the exported unbent profile and the shape at full pull. Bound the intervening arc of the stud to exclude an earlier contact to 0.000001 rad.

In an isolated test of the unbent profile, the bank 0.00779 rad farther out gives a moment in the wrong direction. The return lip can oppose backdrive, with a moment arm of −0.47535, but first reaches the stud after **0.02922 rad**. Re-establishing the thrust faces at the stem, follower and toe by then requires 0.05909 of inward stem travel and 0.04793 of pinion retreat. The opposite horn face already reaches the seated stop after 0.01084–0.01086 rad of lever return. Following that face on the same supports leaves 0.05376–0.05380 to the rim when the stud meets the lip. Holding the finger in its initially bent shape delays first contact to 0.02947 rad and leaves 0.05450–0.05454.

Could the stop shift to keep both contacts? At 0.047 of pinion retreat, bound the journal axis at Z −1.015 and −1.600 by the bore radius minus the inscribed post radius. Each offset is below 0.0084. Combine the winding shoulder and rim separation bounds using both offsets for the same rigid motion. Allow all roll phases, yaw from −0.03 to +0.24 rad and up to 2.1° of lean, with the fold supported on the Z −1.000 deck. The minimum positive weighted separation is 0.00230. This excludes a clamp from those two detent profiles on that seating. Residual strain in the finger, bearing friction or a different unloaded profile could change the result. A side view of the pocket as crown tension is released would test the inferred release.

If the follower sticks, the detent need never engage. The two constraints on normal and tangential velocity have a determinant of magnitude 11.3550 mm² in the two rocker rates. With fixed pivots both rates must vanish. At a static coefficient of at least 0.27401, friction can sustain the existing load in this configuration. The opposite wall of the stem groove reaches the lower stud after 0.01600 of insertion.

Keep a unit normal load on the horn, the signed horn drag trials above, and normal forces at the toe and lower stud. Balance both rocker moments with the follower at its static friction limit. At a trial coefficient of 0.30 the largest inward stem force before slip is 0.06893–0.06903 per unit horn normal. At 0.45 it is 0.45257–0.45318. These limits depend on the horn already being loaded. The initial pressure and actual delay remain unknown.

An assembled replay screens 892 mounted-part pairs involving the selector at each station. Across all 16 pinion rolls it found no additional interference at 17 lever positions for each finger shape or nine stem positions for the sticking trial. The 613,696 pair checks are discrete. The continuous separation bound addresses only the shoulder and rim.

[Screen the assembled mechanism](evidence/detent_assembly.py) for additional interference. For each of 16 pinion rolls, check 17 positions to each return lip and nine during insertion with the follower stuck. Recompute the yoke spring and check all 892 mounted pairs involving the stop, pinion, yoke, yoke spring, lever, stem or crown at each position. All 613,696 sampled pairs clear. The fixed and moving portions of individual groups are separate in this count. This checks geometric compatibility. Sliding force, friction and a source of sustained pressure still need measurement.

### Can the stop reach the lifted seat through a reversal?

[Replay the exported meshes](evidence/stop_path.py) at two starting phases, zero and 145 seconds. For each phase solve the stem, lever, follower and yoke toe first. Use the resulting slider position, actual pinion roll and live balance angle in all 812 samples. The original upright solution and its clearance checks still run.

At the first full pull, solve five contacts as above. Off the rim only four contacts remain during driven motion. For a trial path keep the azimuths of the bearing displacement and lean from the first full pull. Solve the magnitude of each, height and stop angle from the two bore walls, deck and active shoulder. On reversal retain the last position until a shoulder or moving rim pushes it. Repeat the five-contact solve while the slider is fully out. A gap of 0.0000002 at a seated pair is numerical clearance for its normal. Holding the two directions fixed away from full pull is a choice of trial path. It is not a new attachment, a measured constraint or the motion used for playback.

Each replay includes four partial reversals and 280 hand-setting samples. After the initial bank, 224 samples move with the winding shoulder and 222 with the setting shoulder. Check at every driven increment that the moment of the actual shoulder normal agrees with the change in yaw. The complete stop clears the groove floor by at least 0.0473 and the bridge by at least 0.1397. The first full pull reaches the rim. On the return stroke the pinion first moves back at 47.5 ms. Holding the lever motionless in the widening gap would intersect the faceted rim. Its normal can push the tip clear at 50 and 57.5 ms. At 60 ms the setting shoulder takes over. The two brief rim pushes are specific to the mesh, live balance phase and assumed continuation. They do not establish two impacts in a real watch.

**Could it pause anywhere along this path under sustained pressure?** For each of the 446 shoulder-driven samples per phase, before rim contact, give all four contacts independent circular friction cones with coefficient up to 0.50. Search for a virtual translation and rotation whose work on each cone is strictly positive. Verify analytically on the full cones. This excludes a nonzero static force balance on just those four faces in every tested sample. It does not exclude acceleration. Even a valid held configuration does not explain its selection during motion. The real watch could redistribute pressure, change contacts, use other supports or flex. No tilt is prescribed in the viewer.

### Reproduction against #458

Use the raw export for the contact checks. Run the photo measurement above against the audit extracts. Keep the original centred stock comparisons separate from the working mechanism.

```sh
git show 4256c0c:public/assets/moonwatch/movement.glb > /tmp/458.glb
e=scripts/moonwatch/evidence
python "$e/stop_bearing.py" /tmp/458.glb  # expected to fail retention
python "$e/stop_bearing.py"
python "$e/stop_drive.py" --reference-458 /tmp/458.glb --offset --tilt
python "$e/stop_drive.py" --offset --tilt
python "$e/stop_support.py" --reference-458 /tmp/458.glb
python "$e/stop_support.py"
python "$e/stop_support.py" --scan
python "$e/stop_lifted.py"
python "$e/stop_feed.py"
python "$e/stop_detent.py"
python "$e/detent_assembly.py"
python "$e/stop_path.py" --offset --csv /tmp/stop-path.csv
```

## Earlier measurements through #458

The sections below record the original investigations. The new post, working stroke, bend and rim take precedence over earlier dimensions and contact results. Use the older revision for tests of the short journal.

## What moved and what constrained it

All lengths below are model mm. The baseline is `74bd398`. The observations come from [dtK’s 3861 service](https://ameblo.jp/t-watch-blog/entry-12959707282.html) and [BV1dUZ4B2EYr](https://www.bilibili.com/video/BV1dUZ4B2EYr/), via the images embedded on pages 3–6 of the audit, and the [earlier registration data](KEYLESS-AUDIT.md). The frame measurements below use the 891 × 501 player images. They do not establish filming angles, load or order of contact.

- **073 and 081.** The groove centre stays at X −9.547 in winding and −9.007 when setting. The two thrust planes are 0.364 apart. The 0.348 yoke toe has 0.048 axial purchase and 0.183 edge margin under the blade. The 0.666 stem stroke acts in the opposite direction to the 0.540 pinion stroke.
- **083 post and horn.** Divide each measured post-to-neck distance by the local scale between the 078 bearing and the 072 tooth band. The two axial offsets are 0.029 and 0.079. Adding their mean to groove X and rounding to hundredths gives −9.49. The vertical coordinate depends on the horn. A winding horn centre at Y 0.520 brings it to 0.564 at full pull, just inside the 0.565 end of the straight thrust land before the chamfer. The audit trial at 0.535 ends at about 0.579. These are centre positions. The swept flare and bevel determine the actual closest approach.
- **Rim and lever.** With the face tangent at full pull and gap 0.002, solve for post Y and face angle by preserving the former winding and halfway clearances to the nominal 5.56 circle. In the frame of the face, project the balance centre onto its normal and tangent. Subtract the half thickness 0.055 from the normal distance and subtract the leading edge distance 0.227 from the positive tangential offset, clipping at zero. The balance stays on this side of the working line for the entire prescribed stroke. The norm of the two remainders minus 5.56 must be 1.09932 and 0.50358. This gives Y 3.157116 and face cosine 0.738119. The digits preserve calculated motion. The photos cannot locate a post to this precision.
- **Fold.** The visible edge in DTK 34 runs near (625,388) to (643,396) on the 1080 px image. Registering its middle near (635,391) against the current plate places it about 0.67 behind the solved upright along its normal and 0.25 across the strip. The generator forms a quarter bend of constant gauge, with the lateral shift of the leading edge distributed along the arc. These are inferred dimensions. A different fold radius, angle or perspective could explain the observed edge. The return meets the blank on a common section, rises to Z 1.700 and flares from 0.454 at the root to 0.600 at the top. The plate and bridge cuts already follow the moving tip. The seat follows the pivot.
- **082 and 080.** The return follower and yoke arc are unchanged. The short leg stays against the plate wall with a 0.00966 gap. The return wire clears the post by 0.00973–0.00976. The setting lever and return toe approach the follower to 0.00536–0.00782 and 0.00901–0.01228 respectively. Flexure and preload remain inferred.

### How much does the yoke spring stretch?

DTK 42–43 show the hairpin, short leg and long follower arm. At the same toe angle, retaining the short bank, post radius and circular loop imposes an incremental length of approximately 0.331 times the angle. In [#454](https://github.com/aclyx/alexleung.ca/pull/454) the legs were rigid. Only material in the loop supplied that length. The closer approximation shares the extension between the first stationary bend, the loop and the long leg up to the toe. Projected leg lengths give the first-order strain, with slip around the loop tapering to zero at both lands.

The [contact check](evidence/keyless_contact.py) tracks paired edges at 42 material stations on the exported strip. At full pull the total centreline extension changes little, from 0.02878 to 0.02862 mm. Peak segment extension drops from 2.769% to 0.555%. For a constant section the sum of squared strains weighted by rest length is proportional to axial energy. Its ratio to the uniform-strain minimum drops from 5.161 to 1.00084. The same test rejects the former loop-only flexure. All 33 angles retain the post and wall gaps above and 0.28655 mm of toe travel.

These are strains relative to the exported strip. Its unloaded profile, preload, bending stiffness and sliding friction against the post are unknown. In particular, the retained positive stud gap leaves the return force and reversal timing unproved.

### Where does the straight neck meet the setting cover?

[Measure the installed finger](evidence/stop_neck_photo.py) on the [dtK service view](https://ameblo.jp/t-watch-blog/entry-12959707282.html) and [the service video at 08:09](https://www.bilibili.com/video/BV1dUZ4B2EYr/?t=489). Fit a local affine camera to both setting bridge screws and the yoke post. Withhold the lever pivot and the flexible strip. Along the exposed middle of each neck take both threshold crossings of the bright surface and fit the line through their midpoints. Test three thresholds. Project the triangles into the same columns.

| View and columns | Observed direction | Earlier GLB | Revised GLB | Bright width  | Earlier → revised projection |
| ---------------- | ------------------ | ----------- | ----------- | ------------- | ---------------------------- |
| dtK, 837–858     | +5.29 to +5.71°    | +12.46°     | +5.10°      | 8.17–10.25 px | 13.76 → 9.95 px              |
| 08:09, 660–672   | −26.11 to −25.83°  | −17.84°     | −25.36°     | 2.20–3.39 px  | 7.99 → 5.84 px               |

Both views constrain the fit. On undoing each camera their exposed centreline segments favour a turn of roughly −7° and −8° respectively. Choose −7.5° relative to the old neck. Across the revised normal the two lines pass roughly 0.33 and 0.40 mm from the old origin. Use 0.366 as a common estimate. Infer a representative width of 0.313 mm within the dtK range. Only a thin highlight is visible in the video and its width remains overestimated. A taper is possible. The affine registrations interpolate the three controls exactly and miss the held-out lever pivot by 7.55 and 1.83 px. These fits cannot resolve thickness, spring set or clearance behind the dial.

Trace both root corners and both transitions into the lip. The mean absolute distances from the four sets of dtK contour picks to the corresponding projected section fall from 16.71, 2.11, 4.25 and 3.75 px to 1.66, 1.50, 1.76 and 1.88 px. These are checks against the design image. They provide no independent evidence for the hidden notches.

Keep the two stud endpoints and prescribed angular stroke. A direct shift of the effective origin across the neck changed the motion normal to the return lip. In that trial the frozen-finger opening grew to 0.05506 mm. Instead shift along the old return normal (−0.26532, −0.96416) at first contact. This preserves the normal component of a small rotation at that contact. Set the shift from the centreline at half stroke. For a unit rotation the pin's longitudinal displacement is its signed offset from the effective origin with opposite sign. A bending strip predicts the same quantity from its offset to the neutral line multiplied by the cantilever slope per unit rotation. Equating the two determines a shift of 0.3350 mm along the measured normal and places the effective origin at (−7.50889, 2.39299). The mesh heel stays clamped. In the revised sweep the frozen-finger opening lies between 0.054497 and 0.054539 mm.

```sh
python scripts/moonwatch/evidence/stop_neck_photo.py
# To remeasure the JPEGs, extract the audit with pdfimages -all and prefix ref.
python scripts/moonwatch/evidence/stop_neck_photo.py --frames /path/to/extracted/images
# Negative control with the earlier GLB
git show e0f381c:public/assets/moonwatch/movement.glb > /tmp/broad-finger.glb
python scripts/moonwatch/evidence/stop_neck_photo.py --model /tmp/broad-finger.glb
```

### Can the setting finger bend with its heel attached?

The [installed and loose bridge observations](REVISION-23.md) place the two notches on the finger of 069 and the stud on 080. They do not establish a force curve. The 069 setting finger now shares 0.17184 mm² of its heel section with the fixed cover at Z −3.14. Rotating the whole finger rigidly moved material through the clamped end. The fixed blank reaches station 0.25750 along the lower edge from the nominal pivot. Hold through 0.2885 and bend the straight span up to the start of the formed lip at 3.2485.

For the slope estimate, treat the neck as a uniform cantilever with a rigid overhang. Measure distance from the clamp to the projected stud along the beam. Integrating the remaining lever arm over the free span gives slope per unit transverse load, up to a common stiffness factor. Integrating its square gives transverse travel at the stud with the same factor. Their ratio converts the existing pocket travel into an estimated lip slope. A cubic joining the two end positions and tangents preserves the clamped heel and the stud position in the rigid lip. This remains a prescribed stroke. Oblique force, preload and a deformed photograph would be needed to validate the slope.

![Before and after at the same spring stations on the setting bridge and yoke](evidence/3861-review/keyless-flex.png)

The [finger check](evidence/setting_finger.py) covers 892 poses including four intermediate reversals. The rigid-motion replay with `--rigid` still moves the clamp. The revised clamp stays within 0.000001 mm and no face inverts. Peak centreline strain increases from 0.0255% to 0.0491%, below the unchanged 0.1% limit. The pin gap ranges from 0.00789 to 0.01024 mm. A completely stationary finger would intersect the pin at pull samples 7 through 26 of 32.

At the winding and setting endpoints, rock 080 outward until the first collision with each separate restraint. Its upper pin meets the pocket at 0.007458 and 0.007742 rad respectively in the mounted playback. The lower stud meets the stem shoulders at 0.007501 and 0.007904 rad. These margins are tiny and depend on the model facets. On reversal the stem shoulder banks first, with 0.00803 and 0.00864 mm still open at the upper pin. The pockets can limit overtravel. The clearances alone cannot establish that the finger pulls the lever through the reversal.

### Does the compressed finger shade correctly under load?

The stationary cover and moving finger share group 069. On the packed model the original surface normals matched the reference at rest, but Three.js also used the normalized 16-bit buffer to sum new face normals after bending. Some sums reversed direction. Across eight positions during a pull and return, 1,684 of 9,440 vertex comparisons differed from the uncompressed calculation by more than 1°. The worst error was 180°.

Keep the moving finger's normal buffer at full precision and leave the cover compressed. This costs 1,148 bytes for the same geometry. All deformed positions and normals now match exactly on the four flexing meshes in [the viewer comparison](verify-viewer.mjs). The 0.002° limit on static normals remains in place. The change affects shading alone.

![Detent shading halfway through crown travel](evidence/3861-review/setting-normals.png)

## Continuity of the bent blade

The loose DTK 35 part appears to be one strip. In the export through #454 the 0.110 blank ran from Z −0.920 to −0.810, but the return began at −0.908 and −0.798. The [centre section through the fold](evidence/3861-review/stop-fold.png) shows the 0.012 step and 0.033 overlap along the bend normal. Both disappear when the two extrusions share one bevelled section. The horn and upright retain their working positions. Neither photo resolves the thickness or proves the radius.

The [contact check](evidence/keyless_contact.py) now requires eight shared corners and a 0.049842 mm² joint after the four bevels. Removing both internal end caps must leave one closed, consistently wound skin. The old export fails with zero shared corners. Taking up the driving shoulder still leaves a 0.02257 rim gap at full pull.

## Width of the brake tongue

The [two projections](evidence/3861-review/stop-tongue.png) isolate the width change after joining the fold. Use the post and bend transfer below on DTK 35. The loose part is dark against white. Measure the span from the first to the last pixel below each cutoff in columns 230–319 on rows 500–537, above the rounded end. The [blade check](evidence/stop_blade.py) reproduces the following medians from the 1080 px JPEG.

| Grey cutoff | 100 | 120 | 135 | 150 | 165 | 180 |
| ----------- | --: | --: | --: | --: | --: | --: |
| Width in px |  38 |  39 |  40 |  40 |  41 |  42 |

At 66.6 px per model mm, 40 px suggests 0.60. The former straight 0.454 tongue projected to 30.49 px across its top. The revised edge spans 40.20 px. Use the installed photo as a separate check. In DTK 34 the bright edge slopes about 24° from horizontal. From (634,391), step 8–19 px along its downward normal. On each of these twelve parallel sections, find the two dark minima within 14 px left and 12 px right of the centre. The median spacing is 16 px, varying from 16 to 17 over ±3°. The revised outer width projects to 18.85 px along that line. The old width was only about 14.3 px. Shadows and glare can displace the minima, so this supports widening but cannot measure the exact outer width.

The trailing edge accounts for the larger miss in both views. Leave the leading edge in place and taper the other edge through the bend. The high face now extends 0.373 behind and 0.227 ahead of the working line. The [mesh check](evidence/keyless_contact.py) follows the 0.110 gauge and the widening strip through 23 intermediate sections. The minimum fold-to-plate gap is 0.080 in the 360-pose sweep. The bend shape, taper and working line are inferred. The photos do not justify changing the height or adding pressure against the rim.

The high edge still centres about 11.5 px right of the loose silhouette, down from 16.4. In the installed view the current similarity overlap rises from 0.378 to 0.446 and the high-face error drops from 10.40 to 8.87 px on the 800 px print. The low bend band used by the existing registration shifts slightly, increasing its error from 1.08 to 1.12 px. Neither fit compensates for depth or solves the apparent rounding of the loose tip.

## Two registrations of the same installed lever

The stem scale uses the winding tooth band outside radius 1 and the inferred setting bearing. For the plate fit, exclude the post, pinion and entire lever. Use seven staff axes and six fixing centres, first at the frozen plate positions and then with the current exported train and three bridge fixings. DTK 31 inherits fixed marks from 46. The two photographs show the same watch. The plate landmarks provide an independent camera fit.

| Error in 800 px print, unless stated                 |     Baseline |     Revised |
| ---------------------------------------------------- | -----------: | ----------: |
| DTK 31 axial spacing, target 0.637                   |        8.596 |       0.596 |
| DTK 34 axial spacing, target 1.721                   |        7.591 |       0.478 |
| 31 / 34 post, frozen similarity                      | 10.88 / 9.90 | 2.50 / 1.72 |
| 31 / 34 post, current similarity                     |  8.92 / 7.97 | 1.87 / 2.18 |
| 31 / 34 post, current affine                         |  7.57 / 8.71 | 3.96 / 3.15 |
| 34 terminal bounds centre, frozen similarity         |         8.60 |        5.75 |
| 34 terminal bounds centre, current similarity        |         8.79 |        6.67 |
| 34 terminal bounds centre, current affine            |        11.07 |        7.87 |
| 34 terminal hull overlap / union, current similarity |        0.013 |       0.446 |

The old bounds centre represented a vertical wall. It now lies between the root and the wall. The same projected test improves, and the visible bend is about 1.1 pixels from its mark, but the **high working face alone** moves farther from the same imprecise mark (about 8.9 px against 8.8 on the current similarity). A camera fitted to the plate cannot tell which height the mark represents. The six-vertex silhouette includes the shadow and is a coarse comparison. The bend informed the fit, so neither its residual nor the higher overlap independently validates its depth.

[The regression](evidence/stop_joint.py) screens both stem spacings to 1 px. In both similarities it also checks the post within 3 px, the bounds centre within 8 px, the bend within 2 px and overlap above 0.30. Those are regression bands on these same picks. Reprojection of the unmodified asset fails both spacings, both post fits, the terminal checks and the transferred neck checks.

### Sensitivity to plate controls

Repeating the page 25 counterexample with **only seven bearing axes** gives similarity post errors of 5.90 and 6.37 px in 31 and 34, down from 13.10 and 13.48. Allowing shear reverses the preference. The seven-axis affine errors rise from 5.13 and 4.69 to 8.42 and 6.90. But the same affine camera misses the nearby inner train-bridge fixing by 10.04 and 10.12 px. A similarity using the remaining twelve controls predicts that fixing within 4.06 and 7.51. Omitting each control in turn gives similarity errors at the post of 0.98–3.12 and 0.88–4.54 for the revision, against 7.78–10.17 and 7.43–8.81 before. The more flexible affine camera in 31 can give up to 9.46 px even after the change. The case for moving the post rests on the local stem distances and the more distributed camera controls. There is no unique three-dimensional solution.

## The long arm and side tab

The first post and fold fit still left the tab too close to the post. The [blade check](evidence/stop_blade.py) compares both edges on the loose part with the earlier upper-edge measurement on the installed part. Register the current plate as above, then map the post and bend from (837, 295) and (635, 391) in DTK 34 to (625, 170) and (280, 500) in DTK 35. Only the two endpoints determine this second similarity. These are estimates from the audit JPEGs. The post pick is within two pixels of the earlier mark at this resolution.

In DTK 35, trace the top and bottom of the blade below row 185 at gray cutoff 155. Sections every 20 px from column 320 through 560 locate the change of slope. Invert the mapping at the tab to locate its two rounded corners. The model retains the previous stock thickness, horn, pivot, root of the fold and high face. The extra ten-pixel sections test interpolation on the same image. They share compression, glare and camera errors with the fitted columns.

The loose fit puts the upper edge near local (2.77, −0.77) and (4.18, −1.24). At DTK 34 columns 750 and 710 the first 150-gray crossings instead map to (2.78, −1.03) and (4.09, −1.44). The plate lip makes the installed edge less reliable. Give the installed estimates about one eighth of the weight, retaining the loose stations and rounding Y to −0.80 and −1.26. The weighting is inferred. The loose-only trial gave smaller DTK 35 upper-edge errors (1.57 and 1.58 px), but the frozen DTK 34 mean reached 6.08 px at cutoff 170.

| Mean absolute edge error in px                |      Baseline | Post and fold only |     Revised |
| --------------------------------------------- | ------------: | -----------------: | ----------: |
| DTK 34 frozen camera, cutoff 150              |          6.42 |              11.52 |        5.20 |
| DTK 34 current camera, cutoff 150             |          6.08 |               9.95 |        4.26 |
| DTK 35 upper / lower, 13 sections             | 12.16 / 12.04 |        6.24 / 6.68 | 2.99 / 2.24 |
| DTK 35 upper / lower, 14 interleaved sections | 12.86 / 11.71 |        6.09 / 9.31 | 2.94 / 2.34 |

For DTK 34 use the four archived columns and the original connected-section rule on an 800 × 640 bicubic copy of the embedded photograph. At column 530 the first revised tab contributed a detached sliver to the projected section. That exaggerated the change in the mean. The adjacent plate lip can also supply the first dark edge. The regression tests three gray cutoffs and retains the loose-view tab in the measured outline. The comparison does not separate tilt from lens distortion or establish what the tab touches.

## Cross-check on the other service

The frame picks are independent of the audit's player measurements. Register the bearing and openings around the stem channel onto DTK 34, withholding both ends of each measured distance. Use six features for 02:26 and 02:52, nine for 05:32. The first two measurements are projections along the stem. The third is a length from the free post to the visible end of the short horn.

| Frame                       | Similarity | Affine | Projective | Full omission range |
| --------------------------- | ---------: | -----: | ---------: | ------------------: |
| 02:26 installed spacing     |       1.87 |   1.56 |       1.45 |           0.80–2.77 |
| 02:52 possible bore to neck |       2.28 |   1.52 |       1.45 |          −0.26–3.33 |
| 05:32 free horn reach       |      49.84 |  49.58 |      49.57 |         48.60–50.35 |

Values are in DTK 34 print pixels. Dropping one control at a time exposes the instability of the small projective fits. The revised local prediction of 1.24 falls within 1.5 px of all six complete spacing transfers. The raw frame comparison disagrees. A line through the bearing and distant stem gives 5.78 and 13.07 player pixels. In particular, the second is closer to the old prediction of 16.76 than the new 2.24. The exposed bore and high neck lie at different depths. A planar transfer cannot undo parallax or establish the bore identity. The available local features do not separate lens distortion from camera pose.

At 05:32 the observed reach remains shorter than the approximately 61 px projection. The revised horn radius is 2.638. Moving a fixed point by 0.540 at 11.789° requires at least 2.629. Shortening to the video reach would lose the present stroke. The loose horn-to-bend ratio is about 0.38 at 03:22 and 0.239 in DTK 35, against 0.365 here. Different tilt and occlusion, the picked working corner and a sliding contact point remain plausible explanations.

A second unresolved discrepancy concerns the whole pinion stack. The model's groove fraction from the setting bearing to the winding teeth remains 0.617 versus about 0.69 in 02:26, 0.66 in 02:52 and 0.68 at the yoke crossing in 08:04. Moving only the groove 0.318 toward the crown would take it to 30.1% of the loose body. Keeping its present 44.4% would instead require extending the dog end about 0.572. The available space between the winding collar and the tooth band is only about 0.305. That change would also move the post away from the plate fit and force a different toe attachment. The [pinion profile](PINION-STACK.md), seam, gear phases, square and yoke mounting therefore stay in place.

## Contact versus motion

The [contact check](evidence/keyless_contact.py) covers the original 360 poses and 532 samples at 2.5 ms spacing with four partial-stroke reversals around a hand-setting operation. At each additional sample the toe and horn rotate on their respective posts in both directions through chords of 0.012 and 0.020. All 2,128 probes reach the intended shoulder while clearing the floor and opposite shoulder. The toe gaps span 0.00800–0.00867, the horn gaps 0.00724–0.01064. The original two 33-position sweeps retain neutral samples 9–22. The blind-seat floor clears the journal by 0.007.

The [continuous sweep](evidence/groove_sweep.py) bounds the intervals between poses. For each rider the advance along the groove equals the X displacement of a specified point on its circular path. Both arcs are monotone, so the same intervals cover travel in either direction and any partial reversal. The check reads both pivots and verifies the two formulae against the viewer. Relative axial displacement is bounded using the radius about the rider’s centring point. Transverse displacement uses the radius about its pivot.

For each angle interval, enclose the exported pinion triangles by their axial faces, maximum radii and supporting cones through the chamfers. These bounds allow any pinion rotation. Split the interval until every rider triangle clears the floor and opposite rim by over 0.005 throughout the free-play probe. Test reach separately. A vertex must travel from in front of the flat to behind it while remaining inside its inscribed annulus. This ensures a crossing somewhere on the arc even if another point contacts the shoulder earlier.

| Rider      | Intervals | Floor lower bound | Winding side lower bound | Setting side lower bound | Test chord |
| ---------- | --------: | ----------------: | -----------------------: | -----------------------: | ---------: |
| Yoke toe   |       256 |           0.00699 |                  0.00796 |                  0.00796 |      0.012 |
| Stop blank |        72 |           0.04800 |                  0.00669 |                  0.00695 |      0.020 |

The side bounds cover the prescribed arc and the extra probe **away** from that side. Each probe **toward** a side reaches it. The bounds cover the two riders and three groove solids. Plate, spring, teeth and balance remain separate sampled checks.

A kinematically centred horn need not follow the active shoulder under load. Seat the horn against the winding-side shoulder by rotating it backwards from the prescribed full-pull orientation to first contact. The stop lags by 0.228° and its upper face misses the faceted balance by 0.02257 in that phase. Even the nominal centred state retains a small drawing clearance. The simulation still halts and releases the train according to the crown stroke. No hidden preload has been added.

### Can the pulling shoulder actually hold the stop against the balance?

The [drive check](evidence/stop_drive.py) separates three geometries in the same fully pulled frame. Distances use the complete exported fold and balance. For a conservative lower bound, project the fold to its convex hull and enclose all balance vertices by a cylinder about the live staff axis. The cylinder allows the most favourable possible rim phase, including the bevels and screws.

| Full pull                                   | Slider X relative to playback | Gap to enclosing cylinder | Gap to held mesh |
| ------------------------------------------- | ----------------------------: | ------------------------: | ---------------: |
| Centred playback                            |                             0 |                   0.00200 |          0.00474 |
| Seat the horn alone                         |                             0 |                   0.02048 |          0.02257 |
| Take up play from the stem through the horn |                      −0.02881 |                   0.07091 |          0.07259 |

**Reach is possible within the groove. Sustained thrust is missing.** Relative to the centred stop angle, the pulling shoulder limits the horn at −0.22788°, cylinder tangency occurs at +0.02453°, the actual rim at +0.06044° and the return shoulder at +0.21401°. Holding the stop at the actual rim and advancing just the slider would require another 0.01312 to take up the gap to its driving shoulder. At that particular setting phase the slider would intersect both the yoke toe and the setting gear. Even at the earlier cylinder tangency, the supporting planes of the shoulder and bevel leave at least 0.01140 of axial separation for any pinion roll with the post centred.

Holding the same rim phase, sample the sliding pinion every 1/360 of one dog pitch. Roll the setting wheel with it at −12/14 of its rotation. The extra travel needed for first shoulder contact ranges from 0.013119 to 0.013165. The toe interferes at **360 of 360** samples. The setting gear interferes at **264 of 360**. Its largest remaining gap is 0.006416. Using the setting gear alone to rule out overtravel would overstate the evidence.

The journal can also float. At Z −1.03, a disk of radius 0.20840 fits inside the journal and a disk of radius 0.218995 contains the bore. Allowing for section rounding gives a conservative upper bound of 0.0105931 on translation with the journal parallel to Z. Moving the post to favour one contact can cost reach at the other.

The check divides the rotation from 0.03 rad before winding to 0.03 rad beyond setting into 1,500 intervals. It bounds vertex motion by arc length on each side of the midpoint. For simultaneous contact, the signed shoulder separation of some blade triangle and the tip separation along the face normal must both be nonpositive. Write these lower bounds as `f + u·d` and `g − n·d` for a common post shift `d`. For any nonnegative weight `w`, contact therefore requires `f + w g ≤ |u − w n| |d|`. Either the rim alone excludes an interval or, for every candidate triangle, at least one supporting plane violates this inequality with `w` equal to 0 or 0.55. The second weight approximates the ratio of contact speeds. The smallest violation over the remaining intervals is 0.00253. This excludes simultaneous drive and rim contact throughout that arc with the slider at or behind its nominal setting position and on its assigned axis, for any pinion roll or balance phase. That result assumes a vertical post. The following check tests tilt. Radial motion of the pinion and elastic deformation remain untested.

### Could the post lean far enough?

Keep the centre of the journal section at its original height Z −1.030 and allow it to shift sideways in the bore. An oblique section of the straight journal only expands along the direction of tilt. Both bevels stay outside that cut. A horizontal slice of the exported plate at Z −1.00001 contains the whole annulus under the boss from radius 0.26 to 0.39. Since the bottom face of the boss is at −0.993, its low side must meet this support by **1.22741°** of tilt, whatever the direction.

The `--tilt` check uses the slider reached by the complete linkage on the first full pull, X −8.288811. Divide the same yaw range into 4,000 intervals. For a vertex with horizontal offset `r` and height `h` from the journal centre, leaning through angle `a` towards unit vector `e` adds the horizontal displacement `h sin(a) e − (1 − cos(a)) (r·e) e`. Bound the first term for the same tilt at both contacts. For the second, the extrema of `(r·e)(u·e)` along a separating direction `u` are `(r·u ± |r||u|)/2`. Apply the yaw bounds to both terms. For each candidate triangle at least one weighted separation exceeds zero, with the smallest margin 0.000286. This excludes simultaneous shoulder and rim contact over those angles at that slider X or farther back, for any roll and rim phase. The margin is a bound on a combination of gaps.

Changing either the slider travel or the post height gives a different result. These two **geometric examples** use the actual pulled balance phase. Turn the stop until the horn seats against the pulling shoulder, then vary tilt and reseat the horn until the exported rim and tip touch within 0.0000002. Azimuth is measured from +Y towards +X. Both examples clear the opposite shoulder, groove floor, plate and bridge.

| Slider           |  Lift | Azimuth | Tilt to rim | Nearest plate gap |
| ---------------- | ----: | ------: | ----------: | ----------------: |
| Centred playback |     0 |     40° |    0.51337° |           0.00407 |
| Coupled linkage  | 0.006 |     20° |    1.82775° |           0.00247 |

Neither example seats the bearing. Even granting a single arbitrary support force anywhere on the post or its boss, the two measured contact normals cannot balance in these poses. Normalize the sum of the horn and rim force magnitudes to one. The resultant force then has magnitude at most one. Minimize the norm of the corresponding weighted sum of their moments about the journal centre. The required arms are at least 0.8628 and 0.8082 respectively. The farthest point on the whole post and boss lies only 0.464 away.

This last calculation tests two pairs of nearest-point normals under static, frictionless contact. Distributed reactions, other active faces, a measured axial constraint or bending of the blade could change it. A loaded side view resolving the post shoulders, plate and upright during a full pull and reversal would distinguish these alternatives. The axial lift and tilt in the examples are experimental inputs only.

### Can the stop hold when the post actually seats?

The two tilted examples above leave the post unsupported. The [seated stop check](evidence/stop_support.py) brings five pairs of surfaces together at the first full pull. Recompute the slider from the active stem stud, lever flank and yoke toe. At X −8.288811, fix the direction of journal shift at −40°, −35°, −30°, −25° or −20° from +X. Solve for its magnitude, lift, two lean angles and yaw. The bore wall, boss seat, underside of the bend against the plate, pulling shoulder and balance rim each retain a numerical gap of 0.0000002 model mm to estimate the contact normals from the free side. The [roll replay](evidence/selector_reversals.mjs) advances the hands five minutes at full pull and then reverses to the original reading. This gives one 30° pitch of the sliding pinion and 25.714° of opposite rotation at the setting wheel. The same 16 roll positions recur in reverse order. At every 2° interval, solve the five shifted journal positions again with the held balance and the new gear angles. All 80 configurations require 0.00706–0.00763 lateral shift, 0.00482–0.00494 lift and 2.050–2.069° lean. The assembled stop clears the plate, bridge, pinion and balance. These are local geometric solutions. A path into them under load has yet to be demonstrated.

Test the reactions on the rigid stop alone. For each contact use the nearest point and unit normal into the stop. Permit compression and Coulomb friction, with no gravity, inertia, joint torque, preload or external restraint. For a virtual rigid velocity `u = v + ω × r` the minimum power per unit normal force is `u·n − μ |u × n|`. A strictly positive value at every contact rules out equilibrium under any nonzero combination of these reactions. The script gives explicit velocities so this exclusion does not depend on an optimizer failing.

- **At rest** the five normals exclude a static hold for any coefficients up to 0.334. At 0.34 a linear program using 64 directions inside each friction cone finds balanced loads resisting either sign of balance torque. It checks both resultant force and moment and tests the returned forces against the circular cones. These examples normalize total normal force to one. The available force in the watch is unknown.
- **With distributed reactions** allow any number of forces within 0.05 of each trial point with its normal unchanged. The possible loss per unit normal force is at most `0.05 |ω| sqrt(1 + μ²)`. Even with that allowance the exclusion holds through 0.29.
- **When turning the pinion about −X** hold the stop still and project the shoulder velocity into the contact tangent plane. Its unit direction has Z below −0.99. Friction on the horn must follow this slip, so it cannot provide an arbitrary tangential reaction. At that instant the five contacts exclude a static hold even with a coefficient cap of 0.90. The same separating velocity gives strictly positive virtual power at every sampled position.
- **When turning the pinion about +X** reverse the horn friction direction. Use a sliding coefficient of 0.35 at the horn and allow up to 0.40 at the four other contacts. In all 80 trials the resulting forces can balance the stop against either sign of rim torque. With summed normal load normalized to one, the most negative torques found range from −0.09883 to −0.09226 and the most positive from 0.36947 to 0.39271, in model mm after dividing torque by the sum of the normal loads. These are examples with separate load distributions for each sign. They cannot establish a braking capacity without a measured load.
- **On insertion** freeze the seated stop and withdraw the pinion without rolling it. The opposing shoulder reaches the horn after 0.01832–0.01839 model mm of travel. The trial seats the yoke toe on its return flank at 16 stations and checks the slider against the stop, setting wheel and winding pinion. While both shoulders are clear, the same virtual velocity excludes support from the four remaining contacts through 0.90. This local trial does not time the upstream linkage or the actual release.

These bounds apply only at the sampled rolls, journal shifts and contact normals. The sign test imposes the local slip velocity at a stationary stop. It does not integrate the motion from one pose to another or through a reversal. No coefficient was measured. The rigid contact result is sensitive to facet edges, elasticity and additional supports. A loaded view resolving the bend against the plate and the journal as the crown turns both ways could test this alternative. Hacking remains prescribed.

### What keeps the stop post in its bore?

At the prescribed poses the model allows the post to leave the bore. The [axial check](evidence/stop_retention.py) reads the bore lip at Z −1.000 and the low end of the post at −1.093. Freeze all 101 other installed groups at each of five states. Lift the complete stop 0.100 towards the caseback, with no rotation or sideways shift. The bottom of the post clears the lip by 0.007. As a control, moving 0.008 in the opposite direction causes a plate collision.

For each opposing mesh, the clearance at the midpoint of an axial interval can decrease by at most half the interval width. Subdivide until that lower bound reaches 0.0005 or a collision or unresolved interval is reported. The resulting bounds cover the full lift at each selected pose. They say nothing about which forces would lift the blade or about withdrawal while the crown is moving.

| Crown state                           | Lower bound on clearance | Limiting bound |
| ------------------------------------- | -----------------------: | -------------- |
| Before pull and after insertion       |                 0.001141 | Sliding pinion |
| Half pull                             |                 0.001305 | Sliding pinion |
| Full pull and after 15 min of setting |                 0.000516 | Bridge         |

The [loose blade check](evidence/stop_blade.py) offers a clue. In DTK 35 the dark rounded projection below the far edge of the strip ends at row 230–232 over columns 623–659 and grey cutoffs 100–185. That is at least 60 px below the existing post landmark (625,170). If the projection belongs to the post and the landmark marks its top centre, compare with the maximum 3-D distance from the model top centre to any vertex of the post or its boss. At 0.52116 this can project at most 34.70 px under scaled orthography at the fitted 66.58 px per model mm, even allowing arbitrary tilt. Granting a further five pixels of centre error still requires at least 105.53 px per model mm to explain the full drop.

[A second scale check](evidence/3861-review/stop-retention.png) uses only the bright top face, independent of the blade transfer. Take all 32 grey cuts that isolate the connected patch around (621,164) from the boundary of the 65 × 50 px window. The projected major diameter of a circular face is unchanged by tilt under scaled orthography. Estimate it as four times the largest principal standard deviation of the filled patch. It ranges from 29.12 to 39.11 px. Using the exported 0.406 flat diameter, even the largest of these scales puts the post and boss within **50.21 px** of the centre. The lower edge lies at least **66.31 px** below the newly measured centre. This is a test of the modeled proportions. Glare, foreshortening under perspective, a different top diameter or a separate object behind the blade could change the result.

The post may be longer or stepped. Occlusion hides the junction and the transfer uses a projected blade length, so the local scale and the identity of the dark edge remain uncertain. DTK 34 shows the blade with the upper works removed. A calibrated side view of the loose part, the depth of the bore and the underside of the installed assembly over the pivot would test the length and the axial restraint. The model retains its inferred seat. No spring or cover has been added.

### What would the return stroke do?

The second experiment replays 812 samples at 2.5 ms spacing, including four partial reversals and 700 ms for a 15-minute hand adjustment. Keep the live stem travel, pinion roll and train phases. On the nominal axes, bracket both sides of the stem groove against the setting stud. Seat the yoke follower against the lever flank, assuming the existing spring can maintain that contact. Find the slider limits against the toe and the stop limits against the two shoulders. In each free interval retain the preceding coordinate until a wall reaches it. Start seated from the preceding insertion. This is a rigid lost-motion experiment. The spring force, jumper snap, inertia, friction and available torque are unknown.

| Stroke from rest  | First lever motion | First pinion slide | First stop motion |
| ----------------- | -----------------: | -----------------: | ----------------: |
| Pull from winding |              30 ms |            47.5 ms |           57.5 ms |
| Push from setting |              30 ms |            47.5 ms |             60 ms |

The threshold for reporting motion is 0.00001 rad or model mm. After the four intermediate reversals, stop motion resumes after 27.5, 25, 22.5 and 22.5 ms respectively. The tip stays at least 0.07091 from the moving balance in the sampled trace. Both pinion pairs remain clear, and a forced 6% pitch turn each way still catches the setting teeth in all 280 dwell samples. The viewer stops after the full 320 ms of net pull and advances on the first 2.5 ms of insertion. The script compares its train timing with one large step per stroke. **The measured delay describes this hypothetical linkage only.** It cannot supply the missing stop contact or establish when the real watch releases.

### When can the stem change phase?

In [#453](https://github.com/aclyx/alexleung.ca/pull/453), phase started changing at 21% of the commanded slide. Both sets of winding dogs project 0.047 into the joint. Their axial projections can overlap until the slider travels 0.094. The setting wheel can meet the approaching leaves from 0.262506 onward, measured on the exported teeth. Travel lost between the stem and the slider matters at both ends.

Refer the stem stud clearance to the slide using the stroke ratio, the lever flank clearance using the yoke lever arms, and the toe clearance directly. For each faceted pin use the inscribed radius. Add the sum to the winding limit and subtract it from the setting limit. This estimates a free interval. Check it independently by seating the exported faces through the two 812-sample replays, starting at 0 and 145 s. For both commanded and seated travel, every sample out of register with both pairs has at least 0.01360 of winding clearance and 0.04097 of setting clearance. The simulation still prescribes axial travel and the motion through that free interval.

[Compare full strokes](evidence/3861-review/17-selector.png) starting at 145 s every 1 ms. At 1× the first phase change moves from 95 ms to 103 ms. The old motion changed phase during four samples with up to 0.00791 of axial overlap. The dogs were still tangentially clear. The first change now has 0.00921 of axial clearance. On this finer grid the minimum margin at the setting end rises from 0.01816 to 0.03595. The shorter transition raises the peak 1 ms angular step at 1× from 0.00705 to 0.00980 rad.

At 900× the moving train can pass a half pitch before departure. Choose the nearest mating gap when the outgoing pair clears, splitting a long frame at the same point. The first version retained that gap even through repeated reversals inside the free interval. In the same example the final pull angle relative to the winding pinion drops from 43.30° to 13.30°. Peak 1 ms steps on pull and insertion drop from 0.01347 and 0.01429 to 0.00256 and 0.00180 rad. A test compares each stroke with a single 320 ms step. These are kinematic choices. The film does not measure the actual tooth selection.

### What happens if the crown reverses between meshes?

A reversal can occur while both pairs are clear. The setting wheel continues to turn, so retaining the original gap indefinitely can send the square through several unnecessary pitches. At an exact departure boundary, the accumulated stroke can also round to either side of that boundary. In [#457](https://github.com/aclyx/alexleung.ca/pull/457), pull fully at 900×, begin insertion at 320 ms and reverse on reaching the winding-side limit of the free interval. On reaching the other limit the stem angle could be 21.85° in a long frame and 51.85° with 1 ms steps. A tooth clearance check misses that difference because 30° is one full pitch.

When reversing in the free interval, preserve the current unwrapped stem angle and interpolate from there to the nearest incoming gap. Keep that choice until the next reversal or engagement. Test departure in stroke coordinates because the eased weight can round to one slightly before the setting limit. The complete pull and insertion still use the original departure rule. This is a kinematic choice. It supplies no physical restraint or preload for the stop.

The [replay](evidence/selector_phase.mjs) includes both directions, both limits and seven distances inside them, at all five speeds. Across 6,760 partial strokes the largest angular discrepancy between a long frame and 1 ms steps falls from 60° to below 0.000000001°. Reversing the command introduces no jump. In a stress case at 900×, oscillate between 106 and 131 ms of travel for 20 cycles. Peak stem excursion falls from 76.92° to 12.86°. The largest 1 ms step falls from 3.78° to 0.66°. In the [1,000 mesh samples](evidence/selector_phase.py) the minimum gaps to the winding pinion and setting gear are 0.04498 and 0.07923 model mm. The yoke toe and stop horn clear both shoulders and the groove floor by at least 0.0070 throughout those samples.

To resolve the remaining drive question, record a continuous pull, dwell and return with both shoulders, pivot, balance and spring visible. A second oblique view of the same poses and a calibrated loose side view of the pinion and folded strip would distinguish the active corner, lift, lost motion and physical clearance.

From the repository root, with the [assembly dependencies](evidence/assembly.py), Shapely, SciPy and Pillow installed, run the following checks.

```sh
python scripts/moonwatch/evidence/stop_joint.py
python scripts/moonwatch/evidence/stop_blade.py
python scripts/moonwatch/evidence/keyless_contact.py
python scripts/moonwatch/evidence/setting_finger.py
python scripts/moonwatch/evidence/groove_sweep.py
python scripts/moonwatch/evidence/stop_drive.py --offset --tilt
python scripts/moonwatch/evidence/stop_support.py
python scripts/moonwatch/evidence/stop_horn.py
python scripts/moonwatch/evidence/selector.py
node scripts/moonwatch/evidence/selector_phase.mjs
python scripts/moonwatch/evidence/selector_phase.py
python scripts/moonwatch/evidence/assembly.py
python scripts/moonwatch/evidence/all_pairs.py --stop-retention
```

To remeasure the two JPEGs, set `AUDIT` to the path of the 26-page audit and run the following commands. Both `stop_joint.py` and `stop_blade.py` also accept the baseline GLB as a positional argument.

```sh
work=$(mktemp -d)
pdfimages -f 3 -l 5 -j "$AUDIT" "$work/stop"
python scripts/moonwatch/evidence/stop_blade.py --dtk34 "$work/stop-004.jpg" --dtk35 "$work/stop-007.jpg"
```

### Can foreshortening explain the two horn lengths?

Compare the two horns of the [loose stop in DTK 35](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/99/69/j/o1080060715760513827.jpg) directly. This avoids transferring a scale from the distant bend. The maximum distances from the post axis in the exported blank are 2.65458 mm at the narrow flare and 1.90788 at the broad horn. Their ratio is **1.39138**.

![Cap ellipse and held-out horn regions in DTK 35, with both upper bounds below the modeled reach ratio.](evidence/3861-review/stop-pair.png)

[Fit the cap alone](evidence/stop_pair.py). In scaled orthography, a circular cap perpendicular to the post gives a tilt cosine of 0.6144–0.7838 across the 32 gray cutoffs. The projecting foot fixes which way is down. Assume both horns come from a flat blank normal to the post. Enclose all pixels below gray 215 around the narrow flare (X 490–564, Y 85–171) and add four pixels on every side. For the broad horn, use only one point near the tip at (701,81) with ±2 px uncertainty. Assume the whole flare tip is visible and the broad marker lies on the metal.

Use the cap center as origin. Compress the major coordinate by the tilt cosine and leave the minor coordinate unchanged. This restores both directions to the same scale. For any projected drop _s_ ≥ 0 along the post, bound the squared ratio by `(x² + (s + y)²) / (u² + (s + v)²)`. Here _x_ and _y_ are distances across and up at each flare hull vertex. Take the smallest possible _u_ and _v_ from the broad marker independently. Test each candidate limit by minimizing the resulting quadratic over all _s_. No post height is fitted.

The ratio is at most **1.21956** for points at equal height. Even granting another 11 px of projected drop at the flare, it is at most **1.33189**. That allowance covers the full 0.110 mm blank at 100 px/mm before any reduction for tilt. Keeping the broad horn fixed then permits at most **2.54108 mm** at the flare. The straight pulling land ends at radius 0.565, requiring at least **2.59212 mm** at the centered post. Shortening the narrow horn alone would lose that contact. The tapered shoulder and a different pivot, pinion or broad horn remain possible.

**Perspective sensitivity.** A further 4.47% increase in the larger bound would span the discrepancy. Test a centered pinhole camera, square pixels and zero distortion. For each trial focal length, intersect the rays through the fitted ellipse with a plane giving a circular section. Choose the post direction that projects downward and verify by reprojecting the circle. Transfer both held-out regions to parallel planes at every nonnegative drop behind the cap. Again bound the squared ratio with a quadratic, using `t = h / (1 + h)` where _h_ is the axial drop in units of the perpendicular distance to the cap plane. The second column of bounds allows the whole stock thickness at a cap diameter of 0.406 mm. Both dimensions come from the model.

| Focal length on 1080 px image | Same height | Up to 0.110 mm apart |
| ----------------------------: | ----------: | -------------------: |
|                        450 px |     1.42251 |              1.55881 |
|                        720 px |     1.32055 |              1.43755 |
|                       1080 px |     1.27727 |              1.38007 |
|                       1620 px |     1.25398 |              1.34917 |
|                       2160 px |     1.24390 |              1.33588 |

At 720 px the more permissive bound no longer excludes the exported ratio. At 450 px neither bound excludes it. This does not demonstrate a fit. The trials reuse one photograph with unknown focal length, cropping, lens distortion and glare. A face-on view of both horns with a scale and an edge view at both detents would test the outline and the active thrust face together.

```sh
pdfimages -j "$AUDIT" /tmp/ref
python scripts/moonwatch/evidence/stop_pair.py /tmp/ref-009.jpg
```

### Can the hairpin supply pressure after the crown is unloaded?

[Seat the wire](evidence/stop_hairpin.py) in its existing flexure mode, taking its exported outline as a possible unloaded profile. Keep both rocker axes fixed. Allow the spring to move in the dial plane until its short leg bears on the wall, the long end meets the yoke stud and two inner edges meet the post. The straight lands overlap at Z −2.7580 to −2.7526. For each trial, feed the relative bend to `flexSelectorSpring`, rotate about +Z at (−8.32, 5.91) by the sum of the short-leg angle and bend, then translate the strip in XY. The post stays fixed.

At full pull the slide is (−0.007499, −0.006598), the short-leg angle +0.007633 rad and the bend +0.073998 rad. The four contact gradients balance a unit restoring moment with strictly positive reactions. The test checks the exported, flexed wire at 129 stations below 0.00000024 clearance to the wall, post and stud. The signed moment arm on the yoke stays negative, −3.428 to −2.944. At full pull every unit of pressure on the return stud **adds** 0.37737 to the required outward stem force in the frictionless lever model. A seated passive return can urge release, but cannot maintain this clamp.

The same unbent strip can clear the stud for 16 earlier stations up to the contact onset near +0.009205 rad of yoke travel. Two local seats at +0.056343 rad require equal bend yet differ in position by 0.008759. Choosing the smaller bend across these branches gives a jump. This is a set of static trials. Predicting the moving wire requires its unmounted form, retention at the post, sliding friction and a recording through the change of contact.

### What locates the setting lever and the return post?

[Check the exported supports](evidence/selector_bearings.py) across the 235 distinct lever angles including four partial reversals. The open fork clears the dial-side pin of 080 by 0.04365–0.04566. On the other side the rectangular plate relief left the full 0.173-radius journal in air, at least 0.13947 from the dial plate and 0.16950 from the mainplate. The nearest plate face under the shoulder was 0.566 away.

Use the existing 0.435 shoulder radius for a bearing land on the dial plate, with the same nominal 0.015 radial allowance as the neighbouring yoke post. At Z −2.085, −2.080 and −2.075 the annulus shares 0.04932, 0.05113 and 0.04782 mm² of section with the connected dial-plate skin. The straight bearing overlaps the shaft by 0.616. Its clearance is 0.014821–0.014827, the shoulder clearance is 0.008 and a 0.012 axial probe now reaches the land. Bounding the two polygonal profiles by circles gives at most 0.01714 of translation with the axis parallel to Z at any rotation.

The fixed post of 082 originally ended 0.004 short of the dial plate. A trial pilot in just the 0.038 skin gave 0.018 of straight engagement. Continue the same shaft through that skin and into the first steel deck, ending 0.004 before the next deck. Leave the existing offset drilling alone. About 75% of the nominal post footprint projects onto material at Z −1.850. The two working spans are 0.022 and 0.164, each with 0.003861 radial clearance. The same circle bound limits lateral float to 0.00572.

Displace the lever journal by 0.019 and the return post by 0.007 in 72 directions each. All three bores intercept every probe. With the previous export, none does. The test isolates the seats and keeps the original pivot locations. The hidden lands, pilot depth and fits are reconstructions. The pilot supplies a lateral bearing. The model still assumes the post fixed, and neither fixing method nor preload is known. The offset rear release insert stays separate. The rigid force studies continue to assume fixed axes even though the bores permit some lateral play and tilt.

[Hold the lever out of the plate registration](evidence/selector_registration.py) in the audit copy of DTK 34. The centre of the circular face just outside the stem channel stays within X 879.3–880.0 and Y 220.7–220.9 across six intensity thresholds. The existing lever axis projects to (888.0, 212.6), missing the mean by 11.72 px. Omitting one plate landmark at a time gives 10.81–13.65 px against 7.28 px RMS on the full fit. This face cannot establish the precise pivot location or a through connection to the release. The setting-side references locate the spindle more directly.

```sh
pdfimages -j "$AUDIT" /tmp/ref
python scripts/moonwatch/evidence/selector_registration.py /tmp/ref-006.jpg
```

### When can the upper finger assist the pull?

[Keep the heel clamped](evidence/stop_finger_force.py) and use the exported lip as a candidate relaxed profile. Retain the cantilever slope rule and reduce its imposed transverse travel until the raised stud reaches the lip. In 129 trials the rigid-lip calculation reproduces the full prescribed finger gap within 0.00000016. Under the relaxed-profile assumption only 103 stations need the finger to bend, peaking at 0.01753 rad of effective pocket travel compared with 0.01950 prescribed. The first contact is near −0.03206 rad. The moment on the lever changes from opposing to assisting pull between −0.14793 and −0.15040 rad. The lip then loses contact near −0.28637, leaving **0.02922 rad** before the loaded pull. Thus the finger could help the lever across the ridge. A sustained load at full pull would require other conditions, such as a different free shape, residual stress or pivot displacement. No force scale follows from this test.

Use the assembly environment from the repository root.

```sh
git show 570a002:public/assets/moonwatch/movement.glb >/tmp/before-seats.glb
python scripts/moonwatch/evidence/selector_bearings.py --prior /tmp/before-seats.glb
python scripts/moonwatch/evidence/selector_bearings.py
python scripts/moonwatch/evidence/stop_hairpin.py
python scripts/moonwatch/evidence/stop_finger_force.py
```

### Does bearing play change whether the upper lip can reach its stud?

[Allow the setting lever to move inside the new bearing](evidence/stop_float.py). Keep the stem, yoke and loaded stop in place and use the unbent upper finger. Starting with the full 0.00864 gap, reduce the clearance in 16 steps while retaining the stem and follower contacts. Continue to the bore wall in eight more steps. Across 16 pinion rolls all 46,000 mounted-pair checks involving the tilted lever clear. The sample positions are a geometric trial. The prescribed lean and axial displacement are independent of playback.

At the last position the contact on the upper lip has a moment arm of −0.26499 to −0.26496 about the tilted lever axis. The lever has moved about −0.00030 in X, −0.00837 in Y and −0.004 in Z at the reference point (−12.43, 2.12, −2.45). Its yaw changes by +0.00740 rad and its lean is about 1.33°. These small displacements let the lip reach the stud while the other contacts remain seated. The exclusion based on 0.04793 of pinion retreat assumes a fixed pivot.

With the stem unloaded, take moments about the upper contact in the direction (−0.31, 0.14, −0.18). The finger contribution vanishes. Even the worst opposing tangential forces in circular cones at the follower and bearing leave a strictly positive moment at friction coefficients up to 0.439. At a trial 0.45 those three points admit a static solution **if** the finger can press on the stud. One solution requires 4.266 units of normal force on the upper stud and 4.079 on the bearing per unit of follower normal. The test balances the lever only. A free profile just touching the stud has no known source of that pressure. The coefficients, motion through the clearance and actual deflection under load remain unmeasured.

```sh
python scripts/moonwatch/evidence/stop_float.py
```

### Can a thrust reaction hold 080 after the stem unloads?

In a different, tilted seat, the existing shoulder can reach the annular bearing face while the shaft bears on its bore and both stem flanks are clear. Hold a +0.008975 rad yaw correction and −0.020 rad Y lean. Solve translation and X lean against the actual follower, unbent lip, shaft and shoulder. The latter is a −Z thrust. Across 16 rolls the stem clearances are at least 0.00448 and 0.00901 mm. This is a candidate static endpoint with no known selection path.

A unit normal on the follower can balance at a common friction limit of 0.40 with 1.183 units of pressure on the lip, 1.837 on the bore and 0.0689 on the shoulder. A separating twist excludes all circular cones at 0.39 for these four contact sites. Removing the finger also excludes 0.40. Even relaxing the friction cones to circumscribed 32-sided polygons, the required axial reaction at the lip is at least 0.4397 per unit follower load. An in-plane finger deflection alone does not establish that axial capacity. The trial lip starts unbent and unpreloaded. A passive rigid shoulder cannot store release energy. Neither the pressure source, the path into that seat nor an automatic return follows from this result.

The [four-contact test](evidence/stop_thrust.py) also checks the 1,824 neighboring pairs and the lever against each of the 16 stop positions. The friction exclusions describe only the measured set of contacts for that seat. A different lean, pressure distribution or deflected finger could change the result.

```sh
python scripts/moonwatch/evidence/stop_thrust.py
```

## Can a bent upper finger hold as the pull falls to zero?

[Seat the lever, stem and bent lip together](evidence/stop_bend.py). Keep the Y lean at −0.020 rad. Solve the remaining five coordinates against the follower, upper lip, bore, shoulder and pulling wall at full stem travel. Use the exported finger as the stress-free shape. Its neck is 0.31300 wide and 0.05100 thick. Integrate small-strain cantilever bending in both planes, strip extension and approximate rectangular torsion between the existing clamp and rigid lip. In-plane bending under a transverse load reproduces the viewer at 98% pull within 0.00000086 mm per vertex. The axial bending and torsion are additional hypotheses. Playback keeps Z fixed.

**Static unloading is possible with a sufficiently small opposing torque.** Take a common friction coefficient of 0.45. Express the follower normal after unloading as a force divided by the finger's Young's modulus E. At 3 × 10⁻⁹ mm² the solution moves the lip 0.000926 across the neck and 0.01476 in −Z. It stores bending energy without assumed preload. At the most restrictive sampled roll, reduce the stem normal from 0.10 of that follower load to zero. Both endpoints balance all six lever force and moment components with the same finger force and yoke torque. Convex interpolation retains both at every intermediate pull. This is a change of reactions at rest. The bent mesh and lever clear 3,649 mounted pairs across 16 rolls. Reversing the stem 0.01353 mm reaches the other wall. With the same opposing torque and finger force, inscribed and circumscribed friction cones bracket the maximum sustained inward push at 0.9932–0.9948 per unit follower load.

The old 0.43189–0.43356 mm wide neck gave 0.01069 mm axial travel and an insertion bracket of 0.9767–0.9783. The narrower strip has less axial bending stiffness at the same thickness. At equal absolute load its calculated insertion limit exceeds the old geometry's 0.99 regression bound. Retain that check for the earlier geometry. Repeat it on the revised strip at equal follower load per unit mean width, since weak-axis bending stiffness scales with width. This gives 0.01071 mm of axial travel and a bracket of 0.98835–0.98991, within the same limits. The equal absolute load case has its own 0.993–0.995 regression interval.

Two checks limit this interpretation.

- **Arrival.** Starting relaxed and growing these same forces would give positive relative work at the follower or the lip for every lever velocity with nonnegative pull and yoke rates. At the loaded endpoint the follower shear ratio is 0.165, so it must stick under the trial friction law. The follower and two bearing contacts then impose seven independent velocity conditions on the six lever rates and yoke rate. Even a previously bent lip cannot move the lever into this seat while those limiting reactions persist. A change of contacts or reaction directions remains possible.
- **Return load.** At the tested contact sites, axial compliance limits the torque before the stud runs off the lip. Relax all four friction cones to circumscribed polygons and minimize axial travel for unit yoke torque. The first-order torque/E ceiling falls from below 2.07 × 10⁻⁸ to below 1.49 × 10⁻⁸ mm³ at all three trial seats and Poisson ratios 0, 0.30 and 0.49. For 082 assume a linear in-plane bending mode with the exported shape initially relaxed. A 0.120 × 0.038 section fits along the 6.3925 mm strip path. Integrating squared curvature at fixed relative end rotation gives a stiffness/E floor of Iₘᵢₙ/6.4. The seated bend of 0.0740 rad and bend change of 0.9191 per yoke radian require at least 5.81 × 10⁻⁸ mm³ of return torque/E. With equal moduli this already exceeds the finger's local capacity before loading the stop.

These bounds apply to the stated beam modes and contact sites. The yoke uses an ideal pivot. The check does not measure actual spring set, stiffness, friction, support from the dial or other undeformed parts, or the entry and release path. A side view through full pull and reversal, both relaxed profiles, and relative spring force measurements would distinguish these cases.

```sh
python scripts/moonwatch/evidence/stop_bend.py
```

### Can the upper finger bear against a neighbouring part?

[Check the mounted clearances](evidence/stop_backing.py) before using the dial as an axial support. At each of the three seats in the bending study, release the stem and keep the follower, lip, shaft and hub contact points and normals fixed. Use the same 0.45 friction ceiling, relaxed to circumscribed 64-sided polygons. Impose force and moment balance. Permit any yoke torque.

Under the same first-order compliance assumption, limit the lip's downward motion at the stud to the 0.01683–0.01863 mm available before losing overlap. Bound each component of the finger force from both sides by linear programming. Check the dual inequalities. For each of the 13 material stations, bound the movement under the resulting box of forces, including a second-order remainder for rotating each rigid section. The maximum movement at the vertices bounds every interpolated triangle point.

Across the nine seat and Poisson ratio combinations, the first span beyond the integral heel moves at most 0.000121 mm. Everything farther out moves at most 0.02730 mm. Testing both regions against the assembled model in 16 pinion rolls gives 3,678 gap checks. The closest fixed face to the first span is the cover at 0.03100 mm. Beyond that first span the yoke is closest at 0.08466 mm. The white register plate clears by 0.09500 mm and the dial by 0.16000 mm. Even allowing the full 0.051 mm thickness of axial motion at each frozen contact leaves both regions clear by at least 0.00960 mm.

The model supplies no additional backing on this branch. The already active stud is excluded. The argument cannot exclude a different contact on that stud, changing pivot seats, stored stress during arrival or a different spring section. The two service views expose the spring with the dial removed and cannot measure the actual rear clearance. A side view of the assembled dial and lever at release would test whether the watch provides support absent here.

```sh
python scripts/moonwatch/evidence/stop_backing.py
```

### Would a different free bend of the return spring suffice?

[Change only the free bend of 082](evidence/stop_set.py) while retaining the four contacts of the seated hairpin and the linear bending law. Take the largest upper limit across the nine tested loading and Poisson ratio combinations for 069. Even that limit is only 25.49% of the lower estimate for the 082 return torque at equal moduli and zero set. With the existing free angle the modulus of 082 would have to be at most 0.255 times the modulus of the detent in this trial. No evidence establishes that ratio.

With equal moduli, sliding the spring's stress-free angle toward full pull lowers the return torque. The necessary shift is at least 0.05513 rad, leaving at most 0.01887 rad of loaded bend. Check all 129 previously seated positions. The first 93 would then require reactions of the wrong sign. Their contact Jacobians are nonsingular, so reversing the spring moment reverses all four normal reactions. The same wall, stud and post cannot keep the hairpin seated under tension.

Solve the change of sign directly on the final pair of post facets. The yoke angle at zero return force is 0.063555 rad. Compare to 1,001 stem positions each way, retaining the previous lever, pinion and stop coordinates through reversals. The prescribed pull crosses that angle at 76.5–76.6% outward stem travel and insertion crosses it at 73.9–74.0%. This much set would sacrifice the assumed positive return over most of the stroke. These percentages refer to stem displacement, not elapsed time. The player imposes the follower position even when the trial force would no longer maintain it.

This exclusion applies to one linear mode and the tested contacts. Different reaction sites, another bending mode, out-of-plane restraint, friction or a measured change of spring set and stiffness together could change it. Measure the free angle of the removed return wire, its load against the yoke through both strokes and the active support under the setting cover.

```sh
python scripts/moonwatch/evidence/stop_set.py
```

### Could torque on the square help retain the stop?

[Seat the stem inside the pinion](evidence/stop_square.py) while keeping the original 16 pinion rolls. The straight portions of the exported flats have half-widths of 0.219 and 0.225 mm outside the bevels. The first corner contacts a flat at 1.59207° of relative turn in either direction. Playback assigns the same angle to both parts and leaves 0.006 mm open.

**Under drive, the square can carry an existing axial load.** A sticking corner can push the pinion in +X while pulling the stem in −X. Take unit horn normal, a sliding friction coefficient of 0.35 at the horn, toe and lower stud, and a static ceiling of 0.45. Use ideal rocker pivots and ideal radial stem support. Omit hand-setting gear loads. Balance the two rocker moments and the axial forces on the stem with no outward pull. At two sites on each of the four contact lines, solve for compression and friction that balance all six components of the pinion load. Check both signs of rim torque on the lifted stop.

All 16 rolls admit these reactions for both drive directions. With zero added return torque the stud pressure is 0.46874–0.46959 for −X and 0.40544–0.40613 for +X. The required crown torque per unit horn force is 0.42679–0.45494 and 0.43741–0.46229 mm respectively. A separate sensitivity check adds an opposing yoke torque of 1 mm per unit horn force. It also admits a solution, with as little as 0.000619 of compression at one site.

**The same mechanism cannot sustain the load at zero torque on these supports.** At each corner the normal has torque arm _a_ = 0.21283 mm. Circumferential friction has arm _b_ = 0.225 mm. For axial force _P_ the circular friction cone requires torque in the drive direction of at least `|P|√((a/μ)² − b²)` by Cauchy–Schwarz. All corners act in the same sense, giving at least 0.41600 mm per unit net axial force at μ = 0.45. Static friction on the stud can counter at most 0.45 × 0.618 = 0.27810 mm. Crossing to the opposite bank also opens the square through 3.18414° of relative turn.

This is a conditional balance of forces. Straight flats alone supply no axial preload. The calculation cannot show how the initial pull establishes pressure or how the stop stays loaded through a pause or reversal. A measured crown torque, actual radial bearing and seal reactions, and simultaneous stem and slider angles through reversal would test these assumptions.

```sh
python scripts/moonwatch/evidence/stop_square.py
```

### Can the case support the pulled stem with the square free?

[Check the stem and guide](evidence/stop_case.py) at the 16 loaded poses. Keep the two pinion axes fixed, as in the square trial. The exported crown and stem move together. Their socket surfaces are 0.00763 mm apart, so the mesh supplies no joint reaction there. Even granting their prescribed rigid motion, the housing cannot sustain the active stud load by itself under the following conditions.

Allow ±0.020 mm axial travel from full pull, any free roll and initially up to 0.035 rad tilt. The tube in the case and the square in the sleeve restrict lateral displacement to 0.06372 and 0.00849 mm at sections 10.93 mm apart. This bounds tilt to 0.00661 rad. Sweep conservative shaft envelopes between and beyond those sections. At least 0.00947 mm remains at the winding journal and 0.00221 mm at the case outside the possible tube contact band. The stud spans at most 0.39520 mm between flats 0.40000 mm apart, excluding a pinch.

Every possible guide reaction opposes the same lateral displacement with a normal within 39.48°. At a static friction cap of 0.45, transverse force balance leaves at least 0.5679 axial force unbalanced per unit stud normal on the pulling flat. Even a single arbitrarily directed edge force at the stud leaves a moment of at least 1.8837 mm per unit guide normal about that contact.

This excludes one passive load path during free reversal. It does not cover loaded square edges, displaced pinion axes, independent motion inside the crown socket, gravity, a hand on the crown or unknown joint preload. A measured crown breakaway force during reversal, compared with the uncased movement, and sections showing the shaft supports under load would test these alternatives.

```sh
python scripts/moonwatch/evidence/stop_case.py
```

### Does the stem come back to the same tooth?

With the train paused, pull at 0 ms, request +15 minutes at 320 ms and start inserting at 632.5 ms. The hands have moved 7.5 minutes and the stem has rotated 45°. The two closest winding seats are 30° and 60°. Rounding ties toward the positive direction on both strokes gave 60°, then 75° on the next pull. Repeating the operation could walk the square forward by an entire tooth per cycle without any further setting, winding or train motion.

At equal distances choose the candidate nearer the last seat on the incoming wheel. This convention makes a stationary round trip reversible. It makes no prediction of how friction breaks an exact tie in the watch. Bound the tie by the resolution of a timestamp over a full power reserve converted to tooth pitches. Carry the rounding remainder during hand setting. Discard it at a command that interrupts the turn. Use the exact detent when accumulated frame error leaves less than 10⁻¹² of a completed stroke.

[Interrupt the running clock](evidence/stem_seats.mjs) at 2.5, 7.5 and 12.5 minutes in both senses. Include perturbations of ±10⁻⁸ tooth pitch, two time origins, eight frame schedules and six successive strokes. Before this change 227 of the 1,728 endpoints disagreed with that rule and 490 samples failed to retrace the stem angle. Both counts are now zero. A separate 36-stroke check previously reported nine unfinished strokes at exactly 320 ms. All now report the commanded detent and remain in transit one nanosecond before it.

[Replay the actual meshes](evidence/selector_phase.py) every millisecond in both directions for the six halfway cases. The short reversals retain their clearance tests. The full strokes must reach the swept rim allowance in setting and open the gap on insertion. Both riders must exchange shoulders without being pinched. These checks establish a feasible angular path under the assumed selection rule. They cannot determine what supplies a sustained axial pull after the crown is released.

```sh
node scripts/moonwatch/evidence/stem_seats.mjs
python scripts/moonwatch/evidence/selector_phase.py
```
