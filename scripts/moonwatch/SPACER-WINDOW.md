# The dial spacer and lower balance setting

The window in 008 now exposes both retaining tongues of 001 when viewed straight through from the dial side. Neither the three fixings nor the six bearing centres move. This corrects a visibility defect in the reconstruction. The real aperture still appears flatter across the top.

## How much of the setting can be seen?

The earlier ray test checks circles on the front face of the spacer. Its bevel leaves a narrower opening inside. Project every triangle of the plate along the staff axis, including both bevels, and subtract the opening from the outlines of the two polished tongues. The covered fractions were 4.83% and 7.95% at `74bd398`. They are now both zero.

The lower curve and the turn below the first screw follow the two DTK views. Above them two semicircular cuts follow the fork and balance settings. The assumed tool radii include the 0.016 model mm bevel and an allowance for the straight chords of the exported arcs. The minimum radius through the spacer at the balance increases from 0.82779 to 0.92146 model mm. This clears the 0.919 sleeve in plan. The fork and escape surrounds have radial margins of 0.00699 and 0.65279 over their 0.600 radii. The first screw retains the [full pilot wall](TRAIN-BEARINGS.md). The [separate curved blade](BLADE-PILOT.md) still clears the spacer by 0.012. These are sight lines and assembly clearances. They give no evidence of a load on the blade.

## Camera sensitivity

Fit an affine camera to the three screw centres and central opening as in the [earlier comparison](SERVICE-FIT.md). DTK 0 and 1 are two views of the same watch and informed the new curve. For a second service, mark the same four controls in the 891 × 501 frame at [08:09](https://www.bilibili.com/video/BV1dUZ4B2EYr/?t=489) in the audit on page 11. Hold out the access window and three smaller ports. Compare projected window area divided by marked area, and intersection over union (IoU). Each pair is before and after.

| View             | Area ratio      | Affine IoU      | Similarity IoU  | Affine IoU improved in ±1 px trials |
| ---------------- | --------------- | --------------- | --------------- | ----------------------------------- |
| DTK 0, installed | 1.1562 → 1.1443 | 0.7552 → 0.7649 | 0.7559 → 0.7461 | 256/256                             |
| DTK 1, loose     | 1.2992 → 1.2859 | 0.7400 → 0.7504 | 0.7231 → 0.7269 | 256/256                             |
| 08:09, installed | 1.2297 → 1.2171 | 0.7071 → 0.7106 | 0.7258 → 0.7297 | 248/256                             |

Move each of the eight image coordinates by one pixel either way. Use each camera unchanged for the two meshes. The video IoU gain ranges from −0.00050 to +0.00616. A similarity fit even favours the old DTK 0 outline. The tube hides part of the central port and the loose spacer shows the side walls. A planar fit cannot separate parallax, screw-centre errors, uncalibrated distortion and tilt. The area improvement is modest. The reason to retain the change is the full-depth opening.

The intermediate port still misses by 14.38 and 6.92 px on the two DTK prints and 12.96 px on the video. A literal fit at the present axes needs a centre offset of 0.61–0.92 model mm from the 0.450 setting. The 0.766 opening allows at most 0.316 before accounting for polygonal walls. The present offset is 0.291. The port stays put. A near-normal photograph with the spacer on and off the same plate and a side view across the settings would test both the opening and the bearing registration.

## Replay

Use the [assembly environment](evidence/assembly.py) with Shapely. The paired comparison assumes unchanged screw centres. Passing the earlier GLB as the positional argument instead fails on the hidden setting.

```sh
git show 74bd398:public/assets/moonwatch/movement.glb > /tmp/3861-window-before.glb
python scripts/moonwatch/evidence/dial_blade.py --before /tmp/3861-window-before.glb
python scripts/moonwatch/evidence/train_bearings.py
python scripts/moonwatch/evidence/dial_mounts.py
python scripts/moonwatch/evidence/blade_pilot.py
yarn moonwatch:verify
```
