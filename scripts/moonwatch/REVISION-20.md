# Revision 20 · Two impulse paths

## What changed

In [the 3861 service at 3:12](https://www.youtube.com/watch?v=gJDGvSYPijA&t=192s) the intermediate rim and escape pinion are separate. In the [corresponding still](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/80/56/j/o1080074715760513427.jpg), the rim resolves to 78 tips over nine thresholds. Thirteen pinion tips fit the ellipse with 1.96 px leave-one-out error, compared with 6.08 at 12 and 6.13 at 14. Fourteen unoccluded tips on the other pinion favor 16 total. The previous 60 driving 10 and current 78 driving 13 both multiply speed by six. The 60-tooth fourth wheel remains inferred. See [Tooth counts](TOOTH-COUNTS.md).

The [roller at 2:40](https://www.youtube.com/watch?v=gJDGvSYPijA&t=160s) has opposed cuts, flats, an outer stone and a projecting pin. Its apparent table width is 102 pixels on a 550-pixel balance. The model now has a bored gold table, a collar and a separate safety roller. The fork has three jewels, two horns, a tail and a guard on a lower level. Both pivots reach their upper seats. The barrel underside also takes its brass finish from the removed barrel.

Four affine fits to service images 23, 25, 34 and 46 in the [corrected index](REVISION-21.md) place the escape and lever staffs near (5.064, 6.72) and (5.118, 9.04) in the shared back view. Each fit uses the center, fourth, intermediate and balance pivots. These fits share a service and assumptions about the anchors. Camera choice and parallax affect the estimate.

## How to inspect it

Open the regulator and select Direct, Via lever and Lock. At the middle of each impulse the balance passes neutral. On the direct beat the long star approaches a stone on the roller. On the return beat the short star approaches the middle jewel and the slot carries the roller pin. Look from underneath for the guard and safety roller. The fork follows the bearing of the pin between its banks. The outer jewels take turns approaching the long teeth.

Run `node scripts/moonwatch/build.mjs` and `node scripts/moonwatch/verify.mjs` first. Run `python scripts/moonwatch/evidence/regulator.py > regulator.csv` with the assembly test dependencies. It measures eleven pairs of tagged surfaces at 721 poses. Check both banks, both impulses and a deliberately invalid switch with the notch turned away. Continue with assembly.py, gears.py, all_pairs.py and solids.py. Compare the same frozen phases in the browser before accepting a change.

The [general Co-Axial function checks](https://www.cousinsuk.com/PDF/categories/8649_WI_54_E.CHECKING%20THE%20CO-AXIAL%20ESCAPEMENT%20FUNCTIONSpdf.pdf#page=8) inform the tests. They predate this calibre. The guard, stone fits, impulse duration, tooth sections and 0.13 rad banks are reconstructions. Positive model gaps allow for a faceted surface. The simulation prescribes the advancing train and oscillator. These checks cannot measure transmitted torque, friction, shock safety or rate.
