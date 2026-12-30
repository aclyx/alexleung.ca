# Can the fork load the seconds runner?

[Measure the contact order](evidence/runner_thrust.py) in the exported watch. Assume fixed bearing axes, parallel motion along Z and positive thrust toward the caseback. Approach the metal on the triangles, check the supporting parts separately and continue 0.00001 mm beyond each trial contact to require a collision. These are displacement tests. The animation does not lift the assembled parts to these limits.

| Vertical motion in model mm                              |   Before |  Revised |
| -------------------------------------------------------- | -------: | -------: |
| Runner shoulder to upper jewel                           | 0.082129 | 0.040000 |
| Staff travel the other way to the centre wheel           | 0.040836 | 0.040836 |
| Sweep to minute, first contact at the export orientation | 0.034000 | 0.112000 |
| Sweep to minute, conservative all-angle allowance        | 0.034000 | 0.086007 |
| Web to seconds heart                                     | 0.100000 | 0.003000 |
| Raised rim to seconds hammer foot with hammer withdrawn  | 0.040000 | 0.060000 |
| Coupling to lower carrier                                | 0.079000 | 0.040000 |
| Coupling to upper carrier                                | 0.140000 | 0.040000 |

## The order matters

On the previous runner the upper shoulder could enter the flared jewel. A straight lift took the sweep socket into the minute cap first. The measured 0.0406 nearest diagonal gap to the old jewel understated the allowed vertical travel. Independently, lift the web under the stationary heart. Its raised rim could scrape the withdrawn reset foot long before the web could load the staff.

Give the upper runner jewel the same lower opening as its oil sink, as on the [transfer](TRANSFER-FACE.md). Lower the shoulder by 0.110 and extend the existing narrow journal to it. Keep the pivot tip, outer stone and 0.187 bearing length. Allow the 0.160 radius sweep socket to enter the minute cap with the same nominal 0.030 radial allowance as the bare staff previously had. The socket still fits the staff. The cannon receiver and its 0.007 roof allowance remain unchanged. Enclose each triangle on the two hands by its full radial and height intervals. Even after lifting the sweep by 0.040, at least 0.046 remains along Z between triangles that can cross at any rotation.

The neighboring minute heart seats on a raised annulus. Continue the existing seconds heart hub down the same staff flats to within 0.003 of the web, matching the two running gaps below. Trim only the 0.020 of the seconds foot that projected below the working cam. The rim can rise 0.043 with at least 0.017 remaining to the hammer. The sum of three closing gaps and the staff lift requires 0.049 of fork rise. Keep the spring eye fixed, change the amplitude of the existing bend and check 17 heights at 12 rotations. All 204 trials reach the collar with at least 0.01999 to the staff, backing, pickup bar, centre wheel and centre bridge. At the other end of travel continuing to seat those same faces requires downward spring motion.

These dimensions are inferences. The spring's relaxed height, elasticity and installed pressure are unknown. These trials show where an axial load could go. They do not supply the [outward force](PICKUP-REVIEW.md#can-the-tooth-or-fork-return-the-finger) needed for the sliding pickup to recover. The assembled section would also need to show whether the three clearances close in service.

## Can the coupling slip past either wheel?

The previous coupling could rise farther in the carrier than the 0.096 overlap with the drive gear. Moving only the coupling up by 0.100 clears that row of teeth. The opposite limit of 0.079 refers just to the carrier. The centre bridge lies 0.075 below the lower pin. Independent extreme positions in this test need not all be reachable together.

Turn a lower shoulder under the wheel and extend the upper land of the same axle through the open throat of the cock to the ruby. Match the wheel bore to the existing 20-sided axle at radius 0.208. The prior radius of 0.204 intersected it. Compare the entire bore boundary on three cuts. The original 0.102 lower and 0.163 upper bearing overlaps at rest remain unchanged. Both stops now permit 0.040 of travel following the same endshake assumption as the runner. The lower shoulder sits within the footprint of the bushing. The contact radii and the hidden shaft steps need a loose axial view of 023 and 024.

The drive and coupling retain a worst-case axial overlap of 0.056. With the coupling at its lower stop and the runner and web at their upper stops the remaining overlap is only **0.009**. The calculation keeps the drive and both bearing axes fixed and the web against the heart. Tilt, runout or bearing displacement could consume that small margin. The test cannot establish a safe load or [which tooth enters](PICKUP-LAP.md).

### Could the services reveal the underside of the seconds heart?

[Trace rays from the lower hub](evidence/heart_visibility.py) toward the camera to a section through the heart at Z 2.88001. The actual staff fills the only opening to within 0.0000005 mm of its outline. At [07:01](https://www.bilibili.com/video/BV1dUZ4B2EYr/?t=421) the fitted runner ellipse gives a tilt cosine of 0.87442. In scaled orthography the center of the projected hub shifts at most 0.05383 mm at this section. Even at the narrowest part of the heart, its 0.520 mm radius covers the 0.360 mm hub with 0.10617 mm to spare. The separate 0.110 mm change at the upper staff shoulder projects to 2.08 px using the port scale. Reflections overlap the shoulder and collar.

[DTK 19](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/76/02/j/o1080060715760513400.jpg) looks almost edge-on. Repeat the rim, port, wall and rib registration for four rolls, four gray cuts, three port cutoffs and three rim thickness choices (free, 0.102 mm web, 0.220 mm including the rib). Allow ±2.42° of relative rotation. Across 144 fits the direction toward the camera is 13.15–22.49° in the heart frame. The shift is at most 0.48009 mm, placing the projected center in the square from 0 to 0.5 mm on both axes. Every point in that square sits at least 0.520 mm inside the outer contour, leaving 0.160 mm of coverage.

Neither view can distinguish the modeled boss from an empty gap under these registrations. The loose trial assumes the same seating as in the assembly. The inferred boss and running clearance need a section or a close view from the opposite face with the wheel removed.

```sh
pdfimages -j "$AUDIT" /tmp/ref
python scripts/moonwatch/evidence/heart_visibility.py /tmp
```

## Reproduce the contact test

Use the assembly environment with Shapely 2.1 from the repository root. The negative control requires the earlier faults.

```sh
git show 570a002:public/assets/moonwatch/movement.glb >/tmp/earlier.glb
python scripts/moonwatch/evidence/runner_thrust.py --prior /tmp/earlier.glb
python scripts/moonwatch/evidence/runner_thrust.py
```
