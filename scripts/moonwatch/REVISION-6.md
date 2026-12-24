# What advances the minute hand?

Start the chronograph and open **Power flow → Elapsed minutes**. Choose **Pause on the next minute step**. The long hand is one beat short of twelve. The minute hand at three has moved half a division. **Finish the step** lets the spring drop into the next tooth space. Both operations spend the watch’s own reserve. The readout counts completed beats. At ordinary speed, Stop keeps the last completed beat, even if the command arrives within the short release interval.

## What the sources show

- The [loose 3861 wheels](https://qna.smzdm.com/202212/30/63aec545a4d1f2667.png_e1080.jpg) and [installed wheels at 2:08](https://www.youtube.com/watch?v=gJDGvSYPijA&t=128s) constrain the counts and the proposed pivot assignment. See [the 20 and 30 tooth fits](REVISION-5.md). The assembly hides the underside of the runner.
- In [the 3861 minute recorder discussion](https://omegaforums.net/threads/speedmaster-3861-movement-minute-recorder-issue.142615/), owners describe movement before twelve and different completion times. The watchmaker describes adjustment of the changeover. These accounts support an advance over several beats. They do not establish a unique factory curve. The [older demonstration](https://www.youtube.com/watch?v=Kh4MmGccwMo&t=36s) predates the 3861.
- A [watchmaker’s description of the finger](https://omegaforums.net/threads/speedmaster-servicing-question.110032/) supplies related Speedmaster evidence. A [3861 discussion of the jumper](https://omegaforums.net/threads/3861-chrono-minutes-hand-moves-on-its-own.139863/) concerns retention. The assumed radial travel, the transfer phase and the instant the spring takes over remain reconstructions.
- In [this owner’s review of a 3861](https://www.youtube.com/watch?v=UFBDXrpmQWQ&t=663s), the long hand stops near 55½ s. Compare 11:03, the two sides of the lower push around 11:07, and the aligned hand at 11:08. It returns clockwise through roughly 27°. The dial is the black .001. This checks the direction of the short return only. The owner resets before a natural crossing. The [fault demonstration](https://www.youtube.com/watch?v=yhjstT-1Xw0) is excluded from nominal timing.

## How the new geometry works

The older model counted a minute entirely within the final escape release. Its short finger could not follow the tooth. The revised clock computes the runner angle from the barrel through the fourth wheel and coupling. Two circles determine when the rounded finger can reach the transfer. For the incoming flank, solve for the tooth corner at the nominal nose radius plus 0.00030 model mm. This guard keeps the faceted export apart numerically. During pickup the changing contact angle determines the turn of the transfer. Every 18° of transfer rotation turns the counter, its heart and its hand 12° in the opposite direction.

The phase puts the start of the lift near 58½ seconds and the midpoint at the last completed beat before twelve. The exact duration is a choice. At half pitch the spring is assumed to carry the wheel forward to its seat. The finger can then fall behind the tooth. The gap can reach 0.16229 model mm during that free movement. The last release still spans an illustrative 6.67 ms. It now completes only the spring-assisted part. The jumper follows the generated tooth outline. There is no force or rebound calculation.

The minute heart starts each reset at the actual fractional angle of the counter. Independent heart returns can carry a tooth across the finger. The model lets the open collar and tip retreat up to 0.019 model mm along a radius. This is a clearance construction. The real flexure needs a moving profile view. The 30-to-20 mesh also means that one complete turn of the counter leaves the transfer half a turn around. Keeping that orientation prevents a hidden 180° jump on reset and on the next start.

## Repeat the checks

Use the [project setup](README.md) and its geometry environment. Run these commands from the repository root with NumPy, trimesh and python-fcl installed.

```sh
node scripts/moonwatch/build.mjs
node scripts/moonwatch/verify.mjs
yarn jest --runInBand --watchman=false src/features/moonwatch
python3 scripts/moonwatch/evidence/pickup.py > pickup.csv
python3 scripts/moonwatch/evidence/all_pairs.py
python3 scripts/moonwatch/evidence/assembly.py
python3 scripts/moonwatch/evidence/reset.py > reset.csv
python3 scripts/moonwatch/evidence/gears.py
```

- Check 1,290 positions across ten releases. The 1,059 loaded samples measure 0.000259–0.000525 model mm at the finger. Fail if the measured gap exceeds 0.0006 while loaded, the counter reverses, or the tip meets a tooth solidly. The jumper gap over the full step is 0.00600–0.00702. Measurements are distances between exported triangles.
- The reset matrix covers all 30 counter positions at 11 stops per position, including 55½ seconds and nine partial steps. Each reset has 201 samples. The smallest nose clearance across 66,330 reset samples is 0.000261 model mm. Maximum withdrawal is 0.018964. Check the 55½-second short return separately. These are computed trials of one hypothesis.
- The assembled check includes 146 pickup samples and 65 partial-reset poses. It checks all 4,095 physical pairs in each of 1,052 states. The 41,438 reported triangle pairs at the three hearts are tested against their moving hammer planes. The greatest crossing is below 0.00000018 model mm. The test fails on a contact off the flat or outside the allowed state. This addresses the new contacts near the end of the dial-side return. Numerical contact alone cannot establish force or timing.
- The two recorded comparisons use the same time coordinates. For a future capture, keep the entire natural minute change, including the stopped reading before a reset. Record an overhead view with the dial visible and a registered view under the runner. Identify the finger, the incoming tooth, the counter and the spring in the same cycle. Keep pickup, loss of contact, return direction and seating as separate observations. Preserve v1 and v5 when changing this hypothesis.
