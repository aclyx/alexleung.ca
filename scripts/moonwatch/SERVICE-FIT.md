# What changes when the 3861 comes apart

Compare the [merged bridge revision](https://github.com/aclyx/alexleung.ca/commit/5fe6fab897c27685accdffb6797d6ee6fd5ee580) and the current reconstruction. The [part register](evidence/components.csv) keeps the original 102 identifiers and adds one assembly at the end. The [photo index](PHOTO-INDEX-31.csv) covers 329 observations. It contains both positive identifications and candidates. A mark may identify a hole or an empty seat. The 81 groups with indexed marks do not establish a factory parts count.

All DTK numbers use zero-based article order in [dtK's 3861 service](https://ameblo.jp/t-watch-blog/entry-12959707282.html). Pixel measurements use the 800-pixel JPEGs in the supplied print. The installed, loose and after-removal frames are one service. Bright bevels, unknown tilt and the separate scales of loose parts limit the fits. Dimensions and gaps in mm refer to the model. The tests exercise prescribed motion. They cannot establish the actual load path, timing, factory dimensions or tooth counts.

## Which piece came off?

- The screwed, striped intermediate support in DTK 23 has disappeared in 25. The wide train bridge remains until later. Record 003 separately from 002 and 005. Removal order within the pair of small bridges is unknown.
- In DTK 0 the hooked spring at left and the large slotted head beside the spacer appear together. DTK 1 shows a curved, pierced blade and large screw beside the spacer and its three smaller screws. DTK 2 exposes the circular seat while the hooked spring remains. DTK 3 shows that spring loose. Across 12 common centers on DTK 0 and 2, leaving one out at a time puts the large screw within 3.68–4.96 px of the exposed opening.
- Group 103 carries the additional blade and screw. Its seat stays on 007. The [stepped screw tip](BLADE-PILOT.md) enters a blind recess in 001. The recess depth is inferred. The long tab is hidden under 008 in the model. The clock assigns it no load or motion. The inferred installed angle, screw engagement, actual toe position and function remain uncertain. It lifts between the support and setting bridge. The hooked lock spring remains 065.
- Seventeen revised links cover those two loose items, the lock and rocker in 2 and 3, cam and lever hardware in 9 and 11, the two-eye brake candidate in 13, the liner in 29 and 30 and reverse settings in 45. Removal in a batch leaves several names tentative.

## Spacer, jewel openings and dial controls

The table records the spacer and blade revision. See [the subsequent train fit](TRAIN-BEARINGS.md) for the relocated first fixing, its pilot wall and updated window and port measurements.

Fit the three fixing centers and central opening, then measure the remaining contours on each image. Intersection over union (IoU) compares projected enclosed areas, with 1 meaning exact coincidence. The picks in [dial_blade.py](evidence/dial_blade.py) are independent of generator coordinates. The fitted outlines are evaluated on the same service that informed the edits.

| Held-out feature                                       |        Earlier export |       Blade revision |
| ------------------------------------------------------ | --------------------: | -------------------: |
| DTK 0 window area / traced opening                     |                 1.563 |                1.223 |
| DTK 1 window area / traced opening                     |                 1.758 |                1.376 |
| DTK 0 / 1 window IoU                                   |           .627 / .558 |          .711 / .712 |
| DTK 0 port misses, intermediate / fourth / third in px |  30.64 / 18.08 / 9.32 | 24.17 / 15.60 / 7.02 |
| DTK 1 port misses in px                                | 23.68 / 13.72 / 10.89 | 17.45 / 11.42 / 8.71 |
| DTK 0 large screw center miss in px                    |                absent |                 3.38 |
| DTK 1 blade exterior IoU, anchored on eye and far end  |                absent |                 .881 |

The upper boundary has to clear the modeled fork and balance. Tracing the photo edge literally would cover them. The three round ports are larger and slightly eccentric to the recessed bearings. Each leaves the entire setting visible. The blade clears the plate seat by .003 and the spacer by .012. The screw passes into the receiver and stops short of the intact mainplate deck. Recheck the full assembly whenever changing the installed bend.

See [the pierced levers](DIAL-JOURNALS.md) for 063–065, 068, 069 and 081. Compare [the winding and selector profiles](KEYLESS-AUDIT.md) with the 14 visible teeth in DTK 44 and the broader yoke in DTK 43. The sliding pinion is still too short. Shortening the stop horn to the loose image breaks both shoulder contacts. The bent stop blade and post orientation remain unresolved.

## From the drum to the oscillator

[Train sections](TRAIN-SECTIONS.md) records the joint fit of the drum rim, center pinion, nested runner and counter shafts, settings, two driven wheel pairs, co-axial wheel and fork. Keep the two star levels and three fork stones distinct. The working axes, rates and registration of the banking surfaces are unchanged. Both fourth and intermediate rims still exceed the conditional photographic radii. The center pinion still extends too far in the loose projection.

In DTK 22 the visible spiral extends farther toward the rim than the earlier model. Fit the gold rim at three color thresholds and vary the assumed rim half-height between zero and .215. [The balance comparison](evidence/oscillator_fit.py) holds out the adjuster tips, eleven crest points and the dark fitting near (218, 258).

| Radius, mm in the fitted model | Before | Current | Range of conditional medians |
| ------------------------------ | -----: | ------: | ---------------------------: |
| Four inward adjuster heads     |  4.610 |   4.360 |                  4.345–4.421 |
| Outer edge of the spiral       |  2.006 |   2.461 |                  2.409–2.462 |
| Stud center                    |  1.990 |   2.445 |                  2.467–2.482 |

The stud now enters a recess in the cock by .037 above the moving ribbon. The nominal axial gap is .008. The bevel clears the wall by .01122. Forced lateral offsets of .020 hit all four sides. This seat is an inference. The dark fitting's identity, exact shoulder heights, extra feature by the stud and roller jewel azimuth remain open. The balance test checks 175 ribbon angles at both ends and the assembly sweep uses the deforming ribbon.

## Chronograph controls

[chronograph_fit.py](evidence/chronograph_fit.py) scales each loose spring using the eye and working end. The middle of each blade is held out. At gray threshold 210 the resulting IoUs change as follows.

| Assembly                 | View   | Before | Current | Whole-spring to driven part gap, mm |
| ------------------------ | ------ | -----: | ------: | ----------------------------------: |
| 025 coupling spring      | DTK 8  |   .084 |    .582 |                     .007058–.007453 |
| 051 cam jumper candidate | DTK 13 |   .241 |    .529 |                     .005124–.006070 |
| 052 hammer spring        | DTK 10 |   .109 |    .411 |                     .006014–.006273 |

The working ends account for the closest approach in 193, 190 and 86 distinct transform pairs. The gap checks include [bending at the shared clamp](HAMMER-PAD.md#hold-the-shared-clamp-through-start-stop-and-reset) for 051 and 052. [The hammer and its spring](HAMMER-PAD.md) now share a revised landing. The unloaded spring has a different curve. The loose press marks on 025 do not uniquely locate the installed pin.

The switch cam journal passes through both plates. The larger openings, working shoulder and head belong together. The screw beside the hammer bolt and its seat move together. With the operating guide centers as controls, its residual drops from 12.68–20.95 to 1.64–5.99 px in eight views. The exact upper cam identity is tentative.

The unaltered coupling arm illustrates a camera ambiguity. Fitting tilt in DTK 20 changes the opening miss from 43.6 to 17.9 px without moving its center. Shifting that opening toward the loose image worsens three of six installed views. For 041 a third landmark reverses the apparent direction of a stud correction. The fitting carried out with the yoke in the service and its fixed mounting in the animated model remain distinct observations.

## Case controls and hidden parts

The [catalogue front](https://github.com/AVisiION/SEENET_GroupC/blob/0f89e75d9da68b7c9c78f9737a1e46c91cf1f9e6/MEDIA/Watch/l2.png) and the [assembled back](https://github.com/nmkr321/watchwireco/blob/af83392462460f79659637b1e5cdc50e8784a26b/watch-wire-engine/library/img/speedmaster-310/06.png) give scales of 13.83 and 25.38 px per model mm using register spacing and counter-to-runner spacing respectively. The crown reached 23.525 from the center against estimates of 22.755 and 23.065. Shortening the outer fluted shell gives 22.965 while preserving the tube, socket, raised mark and stem travel. Pusher widths rose from 4.70 to 4.916 against apparent diameters of 4.93–5.02. The guard openings change with them. [Button sockets](evidence/button_sockets.py) checks both complete caps against the guard, collar and rod through five strokes. [The upper plunger test](evidence/plunger.py) follows rotation as well as translation. The upper and lower strokes remain .90 and 1.19.

Changing the scale reference changes the residual. Fit the plain case arc at radius 20.088, holding the abscissa at pixel 409.5 on the front and 799.5 on the back. Use rows 410–565 and 860–1109 respectively and the first opaque sample above 128 of 255. Compare the opposite silhouette within 2.1 model mm of the crown axis. The median excess falls from 17.37 to 9.48 px on the front and from 22.05 to 7.59 px on the back. Scale, center and opacity variations shift those residuals. The two views disagree on pusher projection, so cap reach is unchanged.

### Reset input

DTK 12 and 14 show the screw beside the bolt. A pierced shoe over that screw would remain visible. DTK 15 shows a stepped pin beside a bent wire. The elongated opening stays with the bridge in 18, 21, 23 and 28. Scaling from the two operating guides gives an apparent opening about 1.60–1.67 by 0.89–0.94 model mm. Perspective and the bevel affect the edges.

The model cuts that opening directly into 002. Only the fixed bend of wire 045 remains in group 046. The pin extends under the bridge. The end of the reset rod (056, part of 100) moves with the rod during operation. In a deep press it overhangs the barrel. Pulling the whole rod toward the dial would take it through the barrel lid. The exploded view sections it at the broad end and lifts the inner flat between the lid and the bridge. That cut does not establish a real seam. Its inclined face drives the pin before the shorter cross pin reaches the recorder slide. Neither the hidden profile nor the precise shoulder height is visible. [The reset check](evidence/reset_input.py) follows 501 positions. Holding the bolt still causes the ramp and the hammer to strike it before the slide moves.

The remaining proxies are 011 (hidden mainspring), 035 (pickup) and 100/102 (pusher rods, including the hidden end in 056). Only 057 is a teaching overlay. The stem release, loose pink setting, dial backing, actual clamp, seals and retention still need independent views. The minute hand evidence still disagrees, so its length and bend are unchanged.

## Replay

Use the [mechanical review](MECHANICAL-AUDIT.md#reproduction) for the full assembly and print extraction commands. These additional checks run locally. No CI job or photo download is required.

```sh
git show 5fe6fab897c27685accdffb6797d6ee6fd5ee580:public/assets/moonwatch/movement.glb > /tmp/3861-before.glb
python scripts/moonwatch/evidence/chronograph_fit.py --before /tmp/3861-before.glb --photos /tmp/dtk
python scripts/moonwatch/evidence/train_photo.py /tmp/dtk /tmp/3861-before.glb
python scripts/moonwatch/evidence/selector_outline.py --photo /tmp/dtk/img-060.jpg
python scripts/moonwatch/evidence/clutch_profile.py --photo /tmp/dtk/img-061.jpg
python scripts/moonwatch/evidence/plunger.py
python scripts/moonwatch/evidence/button_sockets.py
```
