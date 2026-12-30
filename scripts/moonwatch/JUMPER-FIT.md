# Minute jumper and spring on the chronograph bridge

[DTK 16](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/fc/37/j/o1080060715760513391.jpg) shows the broad hooked return below the detached bridge. [DTK 17](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/f5/92/j/o1080060715760513394.jpg) shows a gold-colored ring around a bright center, a narrow spring and a split oblong at its root. Two dark marks flank the split. These are two faces of one assembly from [one service](https://ameblo.jp/t-watch-blog/entry-12959707282.html). Neither view resolves a distinct round pin at the working end. The installed view partly hides that region, and by [DTK 18](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/36/bd/j/o1080086415760513397.jpg) the assembly has been removed.

## Shape and pose

The old rocker narrowed to a point. A disk represented its contact with the counter. In plan view the web covered only 8% of that disk’s upper flat and 50% of the heel’s. The new return covers both fully. It carries a tapered working face with a rounded nose. The exposed gold collar now faces the camera on the underside. The model treats the two marks on the clamp as recesses. The depth of these features, the profile of the shoe, the heel, the stepped journal and the means of retention are reconstructions.

Use the [same camera](evidence/bridge_views.py) for both exports in each 800 × 450 frame. Measure from each image pick to the nearest point on the projected web edge, spring centerline or clamp envelope. The image landmarks used for registration exclude these features. The contours informed the fit. The table shows mean / maximum error in native pixels at each model’s zero reading.

| Feature               | Picks | [Before](https://github.com/aclyx/alexleung.ca/commit/2aa1c8c33879e1dfc50b97be3082ddb7712ae503) |       Refit |
| --------------------- | ----: | ----------------------------------------------------------------------------------------------: | ----------: |
| DTK 16 exposed return |    17 |                                                                                   21.66 / 44.61 | 3.15 / 9.06 |
| DTK 17 rocker         |    20 |                                                                                   12.63 / 38.41 | 1.52 / 4.71 |
| DTK 17 leaf           |     5 |                                                                                   15.11 / 16.42 | 0.95 / 1.37 |
| DTK 17 clamp          |     7 |                                                                                   19.07 / 35.22 | 1.42 / 3.55 |

Scanning both exposed flanks at grayscale thresholds 130, 165 and 210 gives mean errors of 22.49–23.26 → 3.16–3.69 px on 102 edges in DTK 16 and 21.82–22.13 → 3.32–3.99 px on 78 edges in DTK 17. The two cameras show different sides of the web. Shadows, sidewalls and spring unloading all affect this comparison. At an imposed rocker angle of −0.05 rad, the refit’s manual means change to 1.85 and 3.20 px respectively. The photographs cannot establish a loaded position.

## One axis per attachment

The old west fitting at (−9.099, 2.673) sat above a lower pivot at (−8.973, 3.296). The revised pair shares (−9.17, 2.84). The spring attaches below the existing north center at (−5.346, 7.263). A separate planar check fits the three jewels, opening and fixing for DTK 16/17 and [B442/B451](evidence/wire_crosscheck.py). It uses the two large jewels and north fitting in the [upright, uncased and A views](CASEBACK-FIT.md#west-fitting-position). Those three outer rim centers use opposing light transitions at 0.45 px blur and threshold 120. The [test](evidence/minute_jumper.py) records the pixel coordinates.

Map the observed west center back into the model plane in each view. Across the seven registrations the RMS error is 0.203 mm for the old upper center, 0.577 mm for the old lower center and 0.151 mm for the common axis. This compromise favors both detached faces over a closer fit to individual installed views. For example, the five-control B451 miss rises from 3.92 to 5.04 px for the top fitting while falling from 20.48 px for the lower pivot. The seven registrations include repeated views of the same parts. The common shaft is a mechanical inference.

## Contact checks

The new working arc addresses the adjacent valley, one whole pitch from the previous one. The switch keeps the counter phase and pickup timing. Across 1,052 poses the rotations of the counter, runner, transfer, finger, minute heart and minute indication match the preceding export’s animation exactly. The rocker and leaf angles change. This earlier fit rocked the strip as a unit. The [current spring](PICKUP-REVIEW.md#minute-spring-at-the-clamp) keeps the same seated registration and bends outside the jaws. The following gap measurements describe the earlier fit.

All distances below are model mm. Over 513 positions spanning one pitch, the shoe clears the teeth by 0.006000–0.006068 and the web clears the counter body by at least 0.11689. Holding the jumper down and forcing half a pitch makes the shoe intersect a tooth. The wider pickup and reset sweep measures 0.005993–0.006347 between the complete rocker and counter over 68,900 samples.

Over 144 distinct rocker and leaf angle pairs the spring clears the heel by 0.006000–0.006224 and the web by 0.010. Its normal has a positive moment arm of 0.2116–0.2640 about the pivot. The leaf clears the bed by 0.006 and each lip by at least 0.00714. Shifting either lip inward by 0.030 jams the leaf. The journal clears the moving bore and collar by at least 0.01877. The front and rear shoulders overlap the moving assembly in plan with axial gaps of 0.019 and 0.020. These sampled checks establish neither preload nor continuous freedom from interference.

Run from the repository root. The two arguments are optional. The photo directory should contain the original PDF extracts `img-031.jpg` and `img-032.jpg`.

```sh
git show 2aa1c8c33879e1dfc50b97be3082ddb7712ae503:public/assets/moonwatch/movement.glb > /tmp/before-jumper.glb
python3 scripts/moonwatch/evidence/minute_jumper.py --before /tmp/before-jumper.glb --photos "$DTK"
python3 scripts/moonwatch/evidence/chrono_bridge.py
python3 scripts/moonwatch/evidence/chrono_states.py
python3 scripts/moonwatch/evidence/pickup.py
```
