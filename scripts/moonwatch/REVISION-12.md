# The hammer catch in the 3861 · [Revisit the part identification](REVISION-11.md)

## What the watch shows

Start with the [open slot](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/2f/27/j/o1080086415760513251.jpg) and the [loose pin and wire](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/99/bd/j/o1080060715760513386.jpg). Look toward the stem, above the gold minute wheel. In the open photograph the wire returns near (646, 225). The shaft appears at the opening near (725, 135). The slotted head above it is a separate observation. A head and a shoulder do not establish how two hidden pieces are attached.

The [service album](https://ameblo.jp/t-watch-blog/entry-12959707282.html) and its [1:50 montage frame](https://www.youtube.com/watch?v=gJDGvSYPijA&t=110s) show the same disassembly. [The running caseback](https://www.youtube.com/watch?v=j0BzS9nggaw&t=238s) and [second service](https://www.bilibili.com/video/BV1dUZ4B2EYr/?t=118) help locate neighboring parts. None of these views follows both pin ends and the loaded underside through an uninterrupted press. A comparison to an 861 or 1861 cannot close this gap.

## What the model does

- **Lift.** On the first Start the cam lifts the hammer. The sloped entrance pushes the red shaft along an inclined slot. The moving end of the blue wire follows it. Travel reaches 0.222 model mm in the sampled sequence. The gold shoe stays home.
- **Capture.** Once the hammer reaches full lift the wire returns the pin behind the short straight edge during the last 12% of the modeled input. The wire is approximated by a fixed curved return and a leg turning about the bend. The bend retains a small modeling seam.
- **Stop.** The return load would act across the slot on the straight face. A trial rotation of −0.001 rad toward the hearts would penetrate the seated pin. The guide constrains this direction, while the shaft can move along the edge for reset. In the stopped samples the isolated hook and shaft are 0.005009 model mm apart. Resume leaves the pin seated.
- **Reset.** The lower shoe withdraws the pin. The first part of the press clears the rear hook before the hammer drops. At full stroke the travel is 0.600 model mm. The hour slide and hammer engage later, under the dial. The first shoe trial lost contact near the end of travel. Extending the straight face restored the sampled gap to 0.005–0.005881 model mm.

The angle of 0.30 rad from model Y, the split between ramp and stop, pin length, guide, shoe, dimensions, preload and timing are estimates. The operating blade has local relief to pass the inclined shaft. The adjacent ledge supports the guide. This construction constrains motion geometrically. A positive modeled running clearance leaves a small amount of play. No spring force, stiffness, wear, impact, friction or self-locking margin was measured.

## Four registrations

Use the 1080 × 864 originals. Fit a local affine projection separately in each view using the center, cam, minute counter, outer guide, short yoke screw and brake bearing. Where screws have been removed, the visible socket serves as a proxy. The hammer pivot, transfer jewel, fourth and balance stay outside that fit. The shaft and wire were used to choose the new geometry. The other photographs helped identify the parts. None is a blind accuracy test.

| Service stage                                                                                                 | v11 pin miss | v12 pin miss | Open photograph mapped directly to this frame |
| ------------------------------------------------------------------------------------------------------------- | -----------: | -----------: | --------------------------------------------: |
| [Open slot](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/2f/27/j/o1080086415760513251.jpg)      |     32.02 px |      9.69 px |                                        Source |
| [Hammer removed](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/86/2b/j/o1080086415760513243.jpg) |     51.31 px |     13.77 px |                                      20.59 px |
| [Hammer raised](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/f9/fd/j/o1080086415760513238.jpg)  |     46.54 px |     12.80 px |                                      14.64 px |
| [Hammer down](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/0b/f7/j/o1080086415760513234.jpg)    |     47.51 px |     14.28 px |                                      15.48 px |

The filled and empty pivots are at different heights. The open photograph gives withheld misses of 6.03 px at the hammer, 4.20 at the transfer, 32.84 at the fourth and 26.05 at the balance. Moving the wire return reduces its local error from 13.68 to 2.30 px. The direct image-to-image projection above uses no part dimensions. Its spread cautions against reading pixel differences as stroke length.

**Check the original camera as well.** The two-anchor calculation gives 39.94 px at the pin and 31.73 at the wire, previously 63.41 and 45.54. Adding each of three alternative third anchors leaves 19.33–34.44 and 15.92–27.75 px. The six-control fit gives much smaller errors near the slot at the expense of accuracy away from it.

**Keep the old labels.** In the 584 × 475 player crop, the three historical marks remain in the minute-jumper group. Testing a different identification against the same camera puts the pin center 22.65 px from (390, 73), the return 20.11 px from (348, 126) and the proposed fixed screw 42.54 px from (400, 50). These are center-to-pick distances. The original feature comparator uses nearest vertices. Never combine the two scores or promote an identification on this basis alone.

## Repeat the review

From the matching project root, use the kit and Python dependencies in the v12 validation kit. This source archive can build and test the movement independently. The kit adds the frozen observations and comparison helpers. Run these commands against a copy of the kit. The final script rewrites its section and contact files.

```sh
node scripts/moonwatch/evidence/linkage.mjs
python3 scripts/moonwatch/evidence/assembly.py
python3 "$KIT/tools/register-catch.py"
node "$KIT/tools/inset-check.cjs"
python3 "$KIT/tools/linkage.py"
```

The contact table includes full-group minimum distances, the separate lip-to-shaft test, both components of travel and their vector length. The inset test checks both pin coordinates, radius, slot, ramp, shoe, spring, hammer and support indication against the clock. The browser checks exercise all five stages at 390 and 1170 px. The separation sweep and assembly checks cover the surrounding groups.

**Still needed.** Obtain matched overhead and side views with a scale or calibrated fixed landmarks, identify the screw independently and follow the pin across a full operating cycle before using the proposed shape or travel as a reference for a real movement.
