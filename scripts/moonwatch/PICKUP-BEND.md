# Runner spring bearing and minute pickup

## What changed in the export

The fork outline, screw, rise, stock thickness, bore and 0.003 mm running gap are unchanged. The extrusion previously joined points on the heel to distant points on the nominally flat U. Applying the cubic displacement at those vertices left a diagonal trough across its bearing. Sectioning the triangles before bending the neck restores the specified profile. For a 0.060 mm smoothstep rise the second derivative with respect to normalized length is bounded by 0.36. Linear interpolation on 16 equal intervals therefore errs by at most 0.36 / (8 × 16²) mm.

Sample the solid on the spring axis and 0.10 mm to either side, at 129 neck and 65 bearing stations per line. The heights below refer to the model curve. They do not measure the real spring.

| Export measurement                          | Previous GLB at 944a77c | Sectioned neck |
| ------------------------------------------- | ----------------------: | -------------: |
| Largest neck height error                   |               15.722 µm |       0.165 µm |
| Largest flat bearing height error           |               13.644 µm |     <0.0001 µm |
| Connected flat faces on the fork            |                       2 |              1 |
| Centered collar overlap at closed clearance |            0.351955 mm² |   0.382759 mm² |
| Transverse offset of overlap centroid       |               10.967 µm |       0.014 µm |

Only the **projected overlap** increased. The assembled export still leaves a gap. The calculations below assume axial compression and are sensitive to its distribution. They establish neither the load nor a way of generating it. The shape near the inside of the fork remains inferred.

### What the service photograph can distinguish

In the 06:18 frame of the service video the runner has been removed. A warm arc and adjacent light strip on the far side of the bearing lie between dark areas of the fork. Register the adjacent wheel ellipses and the exposed arc on the opposite side. Fit rotation either from the drive or from the fork screw. Across 144 such placements the complete meshes both obscure all 74 warm pixels and 70–72 of 72 light pixels. The appearance of the upper faces changes without resolving that silhouette discrepancy. The light strip is outside the projected envelope of a 0.635 mm collar, including its possible travel. Reflections, depth, the unloaded shape and the inside edge of the U remain ambiguous. A frontal and a low oblique view of the same fork with and without the runner would help separate them.

## Sensitivity to the bearing

Repeat the [return trials](PICKUP-RETURN.md) and [cycle trials](PICKUP-CYCLE.md) with the same faces, normalized compression, friction laws and initial conditions. The earlier numerical tables describe the split bearing. Use the figures here for the continuous U. All lengths below are model mm. The fork friction coefficient is 0.20. For trials with prescribed pressure, gradient 0 is uniform and gradient 1 falls linearly toward the heel.

| Conditional trial                                                                           |       Previous bearing |           Continuous U |
| ------------------------------------------------------------------------------------------- | ---------------------: | ---------------------: |
| Uniform pressure, flats 0.10, no backing shear, from full withdrawal at 310°                | Outer stop at 325.392° |               323.062° |
| Same, backing coefficient 0.02                                                              |               333.543° |               328.144° |
| Same, backing coefficient 0.06                                                              |        Stays withdrawn |      −0.014194 at 350° |
| Uniform pressure, flats 0.15, no backing shear                                              |      +0.023544 at 350° | Outer stop at 334.834° |
| Uniform pressure, flats 0.15, backing coefficient 0.02                                      |      −0.015005 at 350° |      +0.004370 at 350° |
| Uniform pressure, nose force capacity at flats 0.04, no backing shear, per unit compression |                  0.346 |                  0.376 |
| Same at flats 0.05                                                                          |                  0.541 |                  0.586 |
| Uniform pressure, least excess outside shoulder at any reaction height                      |                0.00229 |                0.01975 |
| Gradient 0.75, worst jewel-height support                                                   |         0.01304 inside |        0.00108 outside |
| Gradient 1, smallest margin at either height                                                |                0.04840 |                0.04040 |
| Gradient 1, flats 0.10, no backing shear, from full withdrawal at 310°                      |       +0.00317 at 350° |      +0.010575 at 350° |
| Gradient 1, flats 0.04, no backing shear, same initial condition                            | Outer stop at 330.257° |               328.193° |
| Same, backing coefficient 0.02                                                              |               344.694° |               339.542° |
| Gradient 1, flats 0.04, no backing shear, full turn                                         | Outer stop at 289.238° |               280.717° |
| Same, backing coefficient 0.02                                                              |               323.716° |               311.180° |

The pressure center shifts toward the heel. Greater outward drag helps some sliding trials but increases the tipping demand on the upper bearing. For the 201 unloaded poses with uniform pressure the backing radius reaches 0.296822 mm. Two opposed, uniformly loaded quadrants of the 0.33–0.35 mm web band can reach at least 0.297104 mm. The upper shoulder still needs an extra tipping couple in every uniform-pressure sample.

At gradient 1 and flat friction 0.04, all four starting slides reach the outer stop at the same angle for each of the first two backing conditions. The largest change on refining the full-turn integration is 0.000022° and less than 0.000000015 mm. At backing coefficient 0.06 all four remain at their starting slides. Across 8,662 evaluations the minimum driving flat normal is 0.23482 per unit axial load, and the largest backing offset is 0.18852 mm.

## Drive and reset remain conditional

[Seating the train backward](evidence/pickup_upstream.py) and solving forward again reproduces 63 target angles to 5.62 × 10⁻¹⁰ rad. The required input leads remain 0.909885°–3.302802°. Holding the prescribed input cannot reproduce all seven beats at any of the nine starts with a single phase adjustment. The changed pressure does not close those gaps.

Under unit-gradient pressure, zero backing shear, flat friction 0.04 and ideal axes, the minimum collar normal at equal leaf and axial forces is 0.07289 per unit axial force. The minimum shoulder margin decreases from 0.06579 to 0.04823 mm. The first limiting leaf-to-axial ratio drops from 1.36379 to 1.32102. At ratio three, the same 27 of 63 upper-journal-only configurations fail. The other 36 admit compression through the entire tested height range.

At minute 16, uniform pressure loses the last supporting corner by 1.885° of clockwise transfer travel. The released branch approaches tangency near 2.003°. In the separate graded trial the staff takes up the first corner at 0.18492° and both at 0.18769°. Requiring only the upper jewel to react the hammer side load still misses the shoulder by at least 0.07559 mm at first contact. With an ideal alternative reaction the slide at zero becomes −0.005435 mm. At minute 6, free motion would intrude by 0.003155 or 0.000297 mm at backing coefficients 0 and 0.02. Following the actual moving limit and releasing at the change of force sign yields slides of −0.007939 and −0.011734 mm at zero.

To determine whether the fork can really restrain and return the pickup, measure its unloaded and assembled rise, the underside of the collar, and the two shaft bearing displacements. Record their motion through winding down, rollover and both reset directions along with the web angle and axial load. A continuously pressurized collar remains a trial assumption.

Under the [constant web-lead assumption](evidence/pickup_stick.py) all 63 poses allow a slide that closes the nose contact. Each start has its own prescribed lead. The following local force balances also assume axial compression and drive through the heart boss alone. The last column is a necessary static friction coefficient if the pressure acts at the largest possible radius. All nine starts require a tensile nose reaction at beat 354 when flat friction rises to 0.10.

| Gradient | Backing coefficient | Compressive poses at flat friction 0.04 | Nose force at beat 354 | Minimum boss coefficient at beat 354 |
| -------: | ------------------: | --------------------------------------: | ---------------------: | -----------------------------------: |
|        0 |                   0 |                                 63 / 63 |            1.405–1.476 |                          7.850–8.229 |
|        0 |                0.02 |                                 63 / 63 |            1.643–1.714 |                          9.145–9.524 |
|        1 |                   0 |                                 63 / 63 |            1.035–1.120 |                          5.849–6.305 |
|        1 |                0.02 |                                 54 / 63 |            1.268–1.353 |                          7.116–7.572 |

The [counter lift](evidence/counter_load.py) uses different initial conditions. Let the teeth determine the counter angle, with the pickup already extended. Under the same pressure gradient the most restrictive sampled leaf-to-axial force ratio is 11.305 over the common drive-height range and 9.935 at the web midplane. The nose still needs up to 0.10980 units of force per unit of leaf load. The jumper still resists until 0.503599 pitch, requiring 358.49947° of sweep. The straight blade in its displayed neutral position still needs about 0.006782 mm of extra reach for full contact at the valley.

In the [stationary reset](evidence/pickup_escape.py) at minute 16 the two corners release when the crest stands 0.006703 and 0.003837 mm above the nose centerline under uniform pressure. Both changes occur one facet earlier than on the split bearing. On the newly active facet the slide reaches −20.400 or −19.647 mm per radian of yaw with backing coefficients 0 or 0.02. The change of support makes the ratio large. The final radial withdrawal remains under 0.019 mm. Independent area and contour integration of fork shear agree to within 10⁻⁹ per unit axial load at the higher slip rates. With graded pressure the release heights remain 0.003837 and 0.002879 mm. Both forward staff corners stay loaded at minute 6.

| Minute | Gradient | Backing coefficient | First tangent after entry | Final slide (mm) | Largest tooth force per axial load | Staff turn to next contact |
| -----: | -------: | ------------------: | ------------------------: | ---------------: | ---------------------------------: | -------------------------: |
|     16 |        0 |                   0 |                  2.00280° |      −0.01869852 |                            1.29793 |                  0.165883° |
|     16 |        0 |                0.02 |                  2.00221° |      −0.01869849 |                            1.42772 |                  0.164748° |
|     16 |        1 |                   0 |                  2.01559° |      −0.01869915 |                            1.32472 |                  0.184922° |
|     16 |        1 |                0.02 |                  2.01543° |      −0.01869914 |                            1.45719 |                  0.184643° |
|      6 |        0 |           0 or 0.02 |                  1.98988° |      −0.01865900 |                 1.56870 or 1.72557 |                         0° |
|      6 |        1 |           0 or 0.02 |                  1.98988° |      −0.01865900 |                 1.53948 or 1.69343 |                         0° |

[Carrying the actual reset slides into the next turn](evidence/pickup_cycle.py) recovers full extension before the next lift in all three tested cases. The limiting factor remains the captured web tooth. Retaining it gives insufficient sweep at eight of nine starts. At the last resisting station the one positive sweep margin is 0.03746°. The other eight fall short by 0.21315° to 1.96379°. Starting one pitch ahead would leave a minimum of 0.28621°. This trial supplies no mechanism for choosing that tooth.
