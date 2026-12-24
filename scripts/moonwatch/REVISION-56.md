# Revision 56 · Both faces of the 3861 train bridge

## What the disassembly establishes

The [DTK workshop sequence](https://ameblo.jp/t-watch-blog/entry-12959707282.html) shows the same 3861 in several states. Compare images 7–9 for the long yoke and leaf, 11–14 for the slotted blade, connector and guide heads, 23 and 28 for the exposed bridge, 29 for the loose striped face and 30 for the underside. The [service film](https://www.youtube.com/watch?v=gJDGvSYPijA&t=176s) and photographs of the same watch count as one source. The [second service](https://www.bilibili.com/video/BV1dUZ4B2EYr/?t=340) also shows the fork near the runner.

The central field is level with the surrounding stripes. A faint change in grain is visible. The images cannot establish the cause or depth of that mark. The striped side now has a continuous rim at the former diagonal recess, three openings below the large boss, the click post opening and a window onto the winding teeth. A single port clears the hour stud. Both sides share the bores and screw axes. The underside has a shared curved counterbore for the three openings, two peripheral steps, an annular barrel groove and counterbores around the jewel settings. The through screws leave with the disassembled parts in the comparison camera.

The outer land starts at 1.046 model mm. The main floors start at 1.238 and the annular seats at 1.298. The estimated 0.192 step replaces the 0.096 trial. The click shoulder ends at 1.185 under the 1.189 seating plane. Its pilot and the assumed 0.004 gap are reconstruction choices. A local depth pass samples the underside of the bridge once at load so the walls shade the floors when the parts separate. It uses the same geometry as the assembled watch.

## Crown wheel

The gray ring in DTK 30 has teeth around its perimeter. The mesh has an open bore, a raised lip and a separate center. A 14-leaf pinion drives the 42-tooth ring, then a 56-tooth ratchet on the barrel arbor. One turn advances the ring 120° and the ratchet 90° in the opposite direction. The four-port center cancels the rotation of its parent in the viewer. The concentricity, sleeve function, fixed mounting and shade are estimates. The photo does not establish a black surface treatment. See [the tooth-count study](REVISION-48.md) for the alternate counts under different camera assumptions.

## Chronograph hardware

The old selection used one ID for seven parents, including the friction spring and unrelated fasteners. The previous fixed layer duplicated outlines over the slotted operating blade and pointed connector. The supposed recessed screw had a 0.534 gap to the nearest fixed group in the ready pose. The disassembly does not support a second stationary assembly there. The duplicate plates, edge fragments and screw have been removed. The two real guide screws stay fixed as the blade translates. The narrow bend at the catch guide retains its clearance to the wire. Its shape is estimated.

The exploded view keeps the friction spring, adjacent screw and stop pin on the bridge. An early trial put the return post there too. A separation sweep found the yoke passed through the post at 0.2938 of relative axial travel. The post now lifts with its spring and yoke. The mounting underneath several retained screws remains uncertain. A clearance test cannot establish fastening or preload.

The remaining 47 fitting regions include the coupling spring screw at levers.seat.4, previously levers.seat.5. Use the fitting name when comparing with older registers. The old levers.seat.4 was the removed screw. Picking a head still returns its own description. The mesh contact tag or unique parent name limits highlighting to one of 14 details. The model groups and their motion IDs remain unchanged.

## Checks and open measurements

With Node 24.14 and Yarn 4.13 run the following commands in the site checkout. Python checks require the evidence dependencies and local service stills numbered by the photo index. Supply PHOTO_DIR and SERVICE_340 for the image checks.

```sh
yarn moonwatch:build
node scripts/moonwatch/verify.mjs
yarn jest --runInBand src/features/moonwatch/__tests__/mechanism.test.ts
python3 scripts/moonwatch/evidence/bridge_faces.py "$PHOTO_DIR"
python3 scripts/moonwatch/evidence/bridge_steps.py "$PHOTO_DIR" "$RESULTS"
python3 scripts/moonwatch/evidence/bridge_under.py "$PHOTO_DIR" "$SERVICE_340" "$RESULTS"
python3 scripts/moonwatch/evidence/fittings.py
python3 scripts/moonwatch/evidence/axial_stack.py
python3 scripts/moonwatch/evidence/assembly.py
python3 scripts/moonwatch/evidence/all_pairs.py
python3 scripts/moonwatch/evidence/gears.py
```

The step survey resolves 23 of 25 marks. The other two overlap openings. The median distance is 1.63 source pixels. Eight front openings measured across three photos give a 3.70 pixel median. Eleven withheld underside marks give a 6.10 pixel median and an 18.20 pixel maximum. Keep the unresolved rim, screw seats, lens sensitivity, central spring angle and fixed hub assignment open.

The original video register is retained. At 57 seconds the pick at (123,346) scores 90.68 pixels to the nearest remaining levers vertex. In both revisions the optical ray hits switchTail first, 0.34 pixels from a yoke vertex. A nearest vertex in a hidden group cannot verify a visible contour. Recheck the attribution against an independent angle before changing the register. Two bridge vertex distances at 176 seconds increased by 0.57 and 0.39 pixels. The independent contour checks moved from 14.27 to 14.15 and 0.48 to 5.67 pixels. Keep both comparisons.
