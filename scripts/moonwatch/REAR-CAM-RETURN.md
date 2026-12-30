# Rear heart return at the high points

The seconds and minute hearts (031 and 032) sit under two finite hammer faces. The corner of each face reaches the high point before the broad tangent fits. In the previous calculation, the last 2.5° chords of each cam could dip toward the staff before reaching the next vertex. The same hammer position then admitted several solutions. The branch search could skip a measurable angle as contact passed from one facet to another. The transfer wheel (034) inherited 1.5 times the minute error, in the opposite direction. The pickup (035) inherited the seconds error.

## Reconstruction and limits

The existing tangent-distance law in [mechanism.ts](../../src/features/moonwatch/mechanism.ts) already defines a continuous cam. The revised solver uses that law for the final 10° of normal angle on either side of each high point. It matches the distance of the hammer corner from the staff to the radius of the cam point, then rotates the point onto the corner. A hand stays still until its own return branch reaches that contact. The contact at the 170° join remains on the near corner of each finite face. The rest of the motion still uses the clipped polygon.

The [geometry generator](caseback.mjs) reads the same profiles. Subdividing those four intervals into 16 chords each retains all original vertices and keeps the exported surfaces close to the smooth contact. The two flats, staff bores, 1.82 model mm maximum radius, indices, hammer stroke and all timings are unchanged. The seconds heart now chooses its branch at the same modeled limit throughout reset, around 24.306 s. Using 30 s until first contact introduced an extra numeric turn for intervening readings. A change of 360° alone has no visible effect on the rendered orientation.

[DTK 18](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/36/bd/j/o1080086415760513397.jpg) and the [installed wheels](https://www.bilibili.com/video/BV1dUZ4B2EYr/?t=421) show the two hearts and their orientation. The exact high-point shape, section, contact forces and duration cannot be recovered here. The correction concerns continuity of the reconstructed motion.

## Regression

The [mechanism test](../../src/features/moonwatch/__tests__/mechanism.test.ts) starts the actual clock, stops at each beat below and begins reset 350 ms later. Compare the poses at the stated stroke progress ±0.00000001, selected by narrowing the old discontinuities. Angles below are absolute changes within the same short interval. These are numerical probes, well below the time resolution of any reference footage.

| Stop beat | Recorder | Stroke progress |  74bd398 |   Revised |
| --------: | -------- | --------------: | -------: | --------: |
|       145 | Seconds  |      0.26005195 | 0.85699° | 0.000273° |
|       146 | Seconds  |      0.26003634 | 1.19440° | 0.000307° |
|      5756 | Minutes  |      0.30458963 | 1.61548° | 0.000434° |
|      5757 | Minutes  |      0.30459264 | 1.58355° | 0.000427° |

The new assertions require the correct direction on either side of both limits, less than 0.001° change across each bracket, hammer clearance between −0.0000001 and 0.000003 model mm, continuity of the transfer ratio and a seated hand. The baseline fails the first bracket. A normal large-time-step playback can skip the entire interval.

```sh
yarn moonwatch:build
yarn moonwatch:pack
yarn moonwatch:verify
yarn jest --runInBand --watchman=false src/features/moonwatch/__tests__/mechanism.test.ts
python scripts/moonwatch/evidence/recorder_faces.py
python scripts/moonwatch/evidence/chrono_states.py
```
