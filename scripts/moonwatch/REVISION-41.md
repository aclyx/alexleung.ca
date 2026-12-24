# Revision 41 · Which side carries the escape pinion?

[DTK 25](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/ff/39/j/o1080086415760513421.jpg) shows the escape assembly with the bridge removed. A small toothed wheel is visible over the gold teeth. The loose assembly in [DTK 27](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/80/56/j/o1080074715760513427.jpg) exposes the same rim. In the [second service at 5:44](https://www.bilibili.com/video/BV1dUZ4B2EYr/?t=344), the large wheel to the left meets that rim. Both 5:44 and 5:46 show the small pinion from the caseback. They are two frames of one service.

Revision 40 put the toothed pinion on the plate side and showed a smooth centre from the back. Moving the working pinion to the caseback side required moving the rim that drives it. The pinion at the other end of the intermediate shaft stays at the fourth wheel. In the model the intermediate wheel makes 3.75 turns per minute. Driving 13 leaves with 78 teeth gives 22.5 turns per minute at the escape wheel. Each of its eight long teeth takes two beats to pass. The shaft speeds and timing remain unchanged.

## Tooth count and size

[The profile script](evidence/pinion_profile.py) registers 13 hand picks from the steel tips and eight from the long gold tips in the original 1080 × 747 DTK 27. The script also checks the intensity signal. The strongest frequency in the unmasked grey ring was 12 in all nine one-pixel centre trials. This annulus includes the gold teeth and shadows. It cannot isolate just the pinion.

The 13 visible tip picks give a leave-one-out root mean square prediction error of 1.61 pixels. Drop one mark in turn and allow each candidate count its best missing stations on the same remaining 12 picks. Across the thirteen trials the errors range from 5.11 to 6.24 pixels for 12 leaves, 1.38 to 1.69 for 13, and 3.91 to 4.93 for 14. The picks favour 13. The choice of marks is a source of uncertainty. See the [previous tooth study](REVISION-20.md) for earlier measurements.

The apparent major radii are 42.91 and 142.27 pixels. Their ratio is 0.302. The ratio from the exported tips is 0.314. The long tips are harder to place, with a 6.39 pixel prediction error. The ratio difference and tilted camera leave the exact tip geometry open.

## Working levels

The ordering follows the exposed pinion. The following heights, towards the caseback, are reconstructed in model millimetres.

| Part                  | Revision 40 | Revision 41 |
| --------------------- | ----------: | ----------: |
| Intermediate rim base |       0.711 |       0.961 |
| Driven pinion base    |       0.711 |       0.961 |
| Long star base        |       0.901 |       0.761 |
| Short star base       |       1.002 |       0.862 |

The drive rim and pinion share a height. The two stars, roller, fork and working jewels moved together. The staffs retained their bearing seats. The lower bridge relief clears the larger wheel. The order between the two gold stars is retained as a working hypothesis. None of the available views measures their axial separation. The banking posts stay on the mainplate.

## Replay

Build the export with yarn moonwatch:build. Run node scripts/moonwatch/verify.mjs to check the tooth counts and cast 144 rays around the escape centre from the caseback. Every ray must hit the working steel pinion before either gold star with the bridge removed. This catches a reversed stack even when the tooth ratios pass.

Use the [assembly environment](evidence/assembly.py) with NumPy, SciPy and Pillow. The pinion script writes the prediction errors to standard output, records the input hash and frequency check on standard error, and writes the marked locations as a separate SVG.

```sh
python scripts/moonwatch/evidence/pinion_profile.py DTK/27.jpg points.svg
python scripts/moonwatch/evidence/gears.py
python scripts/moonwatch/evidence/regulator.py
python scripts/moonwatch/evidence/banking.py
python scripts/moonwatch/evidence/all_pairs.py
python scripts/moonwatch/evidence/assembly.py
```

Compare the isolated and installed views with the [earlier fork and bridge study](REVISION-40.md). The fork’s projected outline, end error and unresolved underside are unchanged.
