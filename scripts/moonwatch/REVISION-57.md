# Revision 57 · The catch pin and spring

## Why the pin moved

In the [DTK strip-down](https://ameblo.jp/t-watch-blog/entry-12959707282.html) the operating blade passes under two guide heads. The [installed blade](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/86/2b/j/o1080086415760513243.jpg) leaves before the [pin and wire](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/2f/27/j/o1080086415760513251.jpg). A [second 3861](https://www.bilibili.com/video/BV1dUZ4B2EYr/?t=129) shows that pin and the spring without the blade. The [two loose parts](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/99/bd/j/o1080060715760513386.jpg) include a bent end on the wire. Neither exposed view supports the extra fixed wedge or the old eye on the blade.

The earlier reconstruction carried the pin as well as an eye on the moving blade. Moving just the pin to the photographed position made the stud pass through the pin in 12 of 30 test poses. The corrected blade terminates short of the pin. Its two levels meet around the outer slotted guide. The underside of that junction remains an estimate.

## Measurements

The wire study maps eight nearby controls to the exposed bridge in DTK 23. The pin, wire and screw stay out of that registration. The pin and wire are used to reconstruct the new geometry. Their new residuals describe the fit to those observations. They do not give an independent manufacturing tolerance. All distances below are pixels in the registered image.

| Feature           | DTK 14 before | DTK 14 after | Second service before | Second service after |
| ----------------- | ------------: | -----------: | --------------------: | -------------------: |
| Pin center        |         19.77 |         0.88 |                 19.23 |                 0.97 |
| Visible wire end  |         40.54 |         3.67 |                 36.87 |                 0.04 |
| Near edge of bend |         15.81 |         0.73 |                  9.22 |                 0.72 |
| Slotted screw     |         13.08 |        13.08 |                 10.94 |                10.94 |

The curved portion now has a centerline radius of 0.606 model mm. The fixed leg runs at 17.33° to the model horizontal. Its turned end finishes 0.005 model mm above the floor. A short lining represents the guide in the lower opening. Neither the exact attachment nor the lining depth is visible in the service sequence.

## Motion and separation

The pin center, slot axis and tangent at the bend drive the shared motion calculation. The moving wire leg follows the shaft. The available length of 0.786 model mm is the modeled slot length. Only 0.5843 is used in the sampled stroke. The gap between the two rigid pieces that illustrate the bending wire ranges from 0.0056 to 0.0123 model mm. Wire flexure, preload and force transfer are not simulated.

The first separation trial raised the thick part of the pin through the moving leg. The collar now sits above that leg. Both legs and the lining stay with the plate as the pin lifts. The assembly check measures the guide against the bridge. The earlier test required its proximity to the unsupported wedge. The support check now tests both stationary pieces against the bridge separately and also checks the continuity of the fixed leg.

## Reproduction

Use Node 24.14 and Yarn 4.13 in the site checkout. Build with `yarn moonwatch:build`. Run `node scripts/moonwatch/verify.mjs` and `yarn jest --runInBand src/features/moonwatch/__tests__/mechanism.test.ts`. The evidence folder contains assembly.py, supports.py, axial_stack.py and all_pairs.py. Run each with Python from the site root. The review package includes the script and measured output for each photographic comparison.

The earlier 288 film marks remain in their original coordinate systems with their historical labels. The old minute jumper picks at 1:50 belong near the wire, screw and pin. These newer measurements are recorded separately. The two film sources show removal and placement. They do not establish the concealed mounting or spring rate.
