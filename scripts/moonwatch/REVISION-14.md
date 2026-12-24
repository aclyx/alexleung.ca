# The upper pusher inside the movement

In Chronograph, choose Pushers and follow the upper pusher. The copper highlight traces the rod from the cap to the teal operating lever. A short cylindrical shoulder enters a recess in the plate. The pin at the inner end bears on the pad under the blade. Two slotted guides let the lever slide as its pawl turns the cam. The cap, rod and pad return together. Stop uses the same path again. Reset uses the lower pusher.

## Evidence and construction

The [assembled rear at 0:56](https://www.youtube.com/watch?v=gJDGvSYPijA&t=56s) and [opposite face at 0:07](https://www.youtube.com/watch?v=gJDGvSYPijA&t=7s) show the movement outside the case. Keep the internal cylinder separate from the broad outer cap. Compare the [cased profile](CONTROLS.md) before altering the case opening, collar or reach.

Follow the metal end alongside the small round stud in the same [3861 service series](https://ameblo.jp/t-watch-blog/entry-12959707282.html).

| View                                                                                                  | Observation                                                                     |
| ----------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------- |
| [513234](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/0b/f7/j/o1080086415760513234.jpg) | The shoulder extends outside the movement at the right edge.                    |
| [513238](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/f9/fd/j/o1080086415760513238.jpg) | The apparent length changes as the angle changes.                               |
| [513243](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/86/2b/j/o1080086415760513243.jpg) | The outer end is wider than the neck at the blade.                              |
| [513245](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/47/47/j/o1080086415760513245.jpg) | A dark band is visible at the inboard end.                                      |
| [513251](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/2f/27/j/o1080086415760513251.jpg) | The operating lever has been removed. Look for the open channel below the stem. |

These photographs and the montage count as one service. In each 1080 × 864 view, fit the movement orientation using the visible train and switching centers, then express the two cylinder ends relative to the blade stud. Project both distances onto the upper button axis. The fitted span varies from about 1.03 to 1.14 model mm in the full registration. The revised shoulder runs from radius 13.71 to 14.77 at rest. The earlier shaft ran from about 15.20 to 16.22, with its wider band from 15.33 to 16.06. The pressed radius, exact cylinder diameter, slot depth and pin beneath the arm are reconstructed. A view from the side with a known scale is still needed. These images do not show a complete press.

The outer cap keeps its radius of 23.67 to the end face, 4.70 diameter and 0.68 travel. The raised pin and the operating lever translate together. The central trace and all cutaways use the same group transforms. The wide end of the rod was moved inward and the underlying plate cut only down to a floor. Leaving the plate unchanged produced a collision. The first pad was high enough to cross its own stud while the two levels separated. The revised pad ends 0.006 below the base of the stud, with a connecting arm between them.

## Comparison results

The original rear feature at 0:56 moves from 42.64 to 21.11 pixels away in projection. The opposite feature at 0:07 moves from 20.80 to 12.54. The isolated outline errors are now 21.14 and 12.31 pixels. All 25 two-anchor perturbations improve the nearest-vertex result in both views. In the service photographs the local stud alignment favors the revised axial positions across three sets of controls. The transverse mismatch reaches 0.89 model mm. Before local registration the worst stud miss is 64.57 pixels. Treat the four frames as calibration data from one service.

Across the five strokes the smallest sampled pin-to-pad distance was 0.009657 model mm. The shaft group stayed at least 0.05715 from the plate, 0.09000 from the bridge and 0.28642 from the sleeve. The contact is prescribed kinematically. These gaps leave room in the rendered surfaces and do not predict the clearances of a watch under load.

## Repeat the checks

1. Rebuild using `node scripts/moonwatch/build.mjs`. Run `node scripts/moonwatch/verify.mjs`. The latter measures the GLB shoulder and casts nine rays to check the floor and both walls. It also checks the separate exterior envelopes.
2. Run `python3 scripts/moonwatch/evidence/plunger.py > plunger.csv` with the assembly dependencies. It isolates the lifted pin and contact pad and checks the actual meshes at 257 steps each through Start, Stop, Restart, a second Stop and Reset. It checks cap motion independently. Follow with `assembly.py`, `all_pairs.py`, `supports.py` and the full kit separation test. Keep a separate record for any failed trial.
3. Compare the original 0:07 and 0:56 picks, every camera perturbation and the two isolated outlines. Retain differing results. The marks identify projected features only. The geometry still needs independent observation of the steel pin, the pad, end stops, channel floor, return mechanism and loaded stroke.
