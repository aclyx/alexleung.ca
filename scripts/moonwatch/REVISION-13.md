# Two rear springs and the hour recorder yoke

## Inspect the new path

Open the full Moonwatch page with `?view=page&detail=start`. Trace the turquoise blade from the hammer pin to the screw. The amber blade underneath bears on the lower switching cam. Start raises the hammer against the long spring. The short jumper passes over the cam shoulder. Stop turns the cam back while the catch holds the hammer up. Reset slides the catch aside and lets the long spring return the hammer to the two hearts. The recorder at six has its own hammer under the dial.

In the exploded view, lift the chronograph bridge, the hour recorder yoke, then the hammer spring with its screw. The cam jumper stays on the cam level. The two locating pins stay with the supporting plate. This is a way of inspecting the parts. It does not prescribe a repair sequence.

## Observation and interpretation

The [0:57 service montage](https://www.youtube.com/watch?v=gJDGvSYPijA&t=57s) and [photo series](https://ameblo.jp/t-watch-blog/entry-12959707282.html) show the same service. Count them once.

| Stage                                                                                                 | What to examine                                                                                             |
| ----------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------- |
| [513234](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/0b/f7/j/o1080086415760513234.jpg) | The long yoke covers one side of the screw near the left edge.                                              |
| [513235](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/d4/9f/j/o1080060715760513235.jpg) | Compare the detached yoke and the separate short coupling spring.                                           |
| [513238](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/f9/fd/j/o1080086415760513238.jpg) | The upper spring foot has a slotted head between two circular features. Follow the blade toward the hammer. |
| [513240](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/aa/10/j/o1080060715760513240.jpg) | Compare its loose three-hole foot with the plate below.                                                     |
| [513243](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/86/2b/j/o1080086415760513243.jpg) | The lower plate remains at the same site. The central socket and two pins are exposed.                      |
| [513248](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/5b/a9/j/o1080060715760513248.jpg) | A projecting pair on the loose lower piece supports the stacked interpretation.                             |
| [513251](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/2f/27/j/o1080086415760513251.jpg) | Check the open support and holes without the two leaves.                                                    |

The [earlier 1861 drawings, pages 11 and 15](https://mccawcompany.com/wp-content/uploads/2020/04/omega_1861_updated.pdf#page=11) inform the functional names. They cannot establish the dimensions of this 3861. The [operating 3861 at 3:58](https://www.youtube.com/watch?v=j0BzS9nggaw&t=238s) gives external reference states. The full exposed first stroke, the precise contact faces and the concealed vertical stack remain unverified.

## Compare measurements on the same target

The former lower bridge screw, `bridge.seat.6`, is now the rear spring clamp, `hammerSpring.seat.1`. The screw center in the movement plane stays at (8.667, −8.019). The radius and elevation change. The 0:57 pick at (92, 172) is still attributed to the support group. Its nearest vertex improves from 49.15 to 1.47 px. Its isolated contour improves from 49.14 to 4.30 px. The projected screw center misses by 6.23 px. These are three different tests. The first comparison is sensitive to grouping.

The second pin in the first trial would have missed by 25.07 and 25.62 px in the two open views. Moving it into the photographed position intersected the hour yoke. The final solution lowers both feet below the yoke, narrows one edge of the yoke and inclines the upper spring. The pin residuals become 3.50 and 2.98 px using ten controls. With a train-only fit they are 15.59 and 20.37 px. The proposed hammer pad still misses by 17.15 px in 513238. The two mounting views helped set the pin location. Neither is independent validation.

The 0:56 hour yoke pick at (105, 160) worsens from 0.98 to 1.36 px against the nearest vertex. Its isolated outline improves from 1.65 to 0.70 px. The vertex change ranges from −2.65 to +2.35 px under 25 camera perturbations. Keep the result open.

## Reproduce

With the documented Node, Yarn and Python dependencies installed, run these checks at the repository root.

```sh
node scripts/moonwatch/build.mjs
node scripts/moonwatch/verify.mjs
yarn jest --watchman=false --runInBand src/features/moonwatch
python3 scripts/moonwatch/evidence/assembly.py
python3 scripts/moonwatch/evidence/all_pairs.py
python3 scripts/moonwatch/evidence/supports.py
python3 scripts/moonwatch/evidence/fittings.py
```

In a working copy of the matching review kit, run the following from the source checkout. Use the Python environment with NumPy, trimesh and python-fcl. Point KIT to the copied kit. The leaf study checks the GLB digest against the candidate report and regenerates its two study files there.

```sh
python3 "$KIT/tools/register-springs.py" > clamp-new.csv
python3 "$KIT/tools/leaves.py"
python3 "$KIT/tools/separation.py"
```

The study isolates the two 96-sided tips, the lower cam contour and the hammer pad in the exported mesh. In 1,028 sampled positions the clearances span 0.00508–0.00607 and 0.00601–0.00627 model mm respectively. The nominal 0.006 gap separates model surfaces. It is not a factory specification. The renderer approximates the changing curve of each blade with a small rotation of its free span. The screw and perforated feet stay fixed. The test checks geometry. It does not measure or integrate force, elastic stiffness, impact or friction.

Confirm the underside, the contact on the hammer pin, the pin projections, the unloaded curvatures and the return direction in matched overhead and oblique views of a second 3861. Preserve the original crop, disputed matches, failed trial and all three camera fits until then.
