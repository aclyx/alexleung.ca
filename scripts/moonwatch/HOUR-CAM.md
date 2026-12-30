# Contact at the high end of the hour heart

The hour hammer (066) follows the analytic tangent of the heart on the hour recorder (062) near six elapsed hours. The old export joined the 2.5° samples with chords. As the hand began its return the hammer could pass through the predicted tangency without touching the held mesh. The previous 1% stroke samples stepped over the affected interval.

## Correction

Subdivide each existing interval from 120° to 180° on both flanks into 16 equal angles. The new 0.15625° sampling keeps the original vertices and uses the same polar equation as the [motion solver](../../src/features/moonwatch/mechanism.ts). The 0.8 seat, 1.415 maximum radius, flat, hammer path, two return branches and 43/72 gearing are unchanged. Only the high flanks gain vertices. All lengths are in model mm.

[DTK 39](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/4a/0d/j/o1080060715760513641.jpg) and [DTK 40](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/7b/a5/j/o1080060715760513642.jpg) on page 15 locate the recorder, hammer and slide. Neither shows the hidden polar profile. This change aligns the reconstruction with its own kinematics. The force reopening the hammer through the [last part of release](REVISION-62.md) is still unknown.

## Check the exported surfaces

Stop at 22,369 and 22,371 elapsed seconds, bracketing the change of return direction. Replay each reset through 257 positions at stroke fractions 0.7271–0.7285. For each moving pose hold the cam and perturb only the hammer by ±0.000001 rad around its actual axis. Closing should reach the cam, opening should separate them.

| Check on the 510 moving poses               |    74bd398 |    Revised |
| ------------------------------------------- | ---------: | ---------: |
| Largest measured surface gap                | 0.00034966 | 0.00000147 |
| Misses under the closing probe              |        242 |          0 |
| Contacts under the opening probe            |          0 |          0 |
| Minimum clearance to the lifting lock (063) |   0.165264 |   0.165264 |

The [mesh test](evidence/hour_contact.py) also checks monotonic motion and the opposite rotation of 061 through both returns. The [unit test](../../src/features/moonwatch/__tests__/mechanism.test.ts) compares the generated outline and working plane directly. The offset probe is a numerical contact screen. It does not measure physical backlash or pressure.

```sh
yarn moonwatch:build
yarn jest --runInBand --watchman=false src/features/moonwatch/__tests__/mechanism.test.ts
python scripts/moonwatch/evidence/hour_contact.py
python scripts/moonwatch/evidence/reset.py > /tmp/3861-reset.csv

# The old exported heart must fail the closing probe.
git show 74bd398:public/assets/moonwatch/movement.glb > /tmp/3861-old.glb
python scripts/moonwatch/evidence/hour_contact.py /tmp/3861-old.glb
```
