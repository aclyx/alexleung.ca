# Balance cock locating pin

[DTK 22](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/ef/9a/j/o1080060715760513408.jpg) shows two pins on the same face as the fixing bore. [DTK 23](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/7f/30/j/o1080086415760513412.jpg) and [46](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/7e/e7/j/o1080086415760513650.jpg) show the receiving plate at two stages of one service. See [revision 43](REVISION-43.md) for the candidate holes and the sensitivity of their assignment.

A similarity fit on the screw and near pin maps the far center to X −7.62, −7.59 and −7.56 in the three views. This comparison uses the original picks at 1080 px width. The Y estimates range from 10.03 to 10.41. The model moves the far pin and its receiving holes together from X −7.37 to −7.55 and keeps Y 10.24. The near pin, screw, wheel axes and poses stay fixed.

| Registration and far center error in pixels | Before | After |
| ------------------------------------------- | -----: | ----: |
| DTK 22, screw and near pin                  |  14.29 |  9.75 |
| DTK 23, screw and near bore                 |   7.42 |  3.42 |
| DTK 46, screw and near bore                 |   8.32 |  5.62 |
| DTK 23, six axes, relative to screw         |   6.11 |  7.45 |
| DTK 46, six axes, relative to screw         |   6.14 |  0.42 |
| DTK 22, 800 px PDF, balance pivot and screw |  26.29 | 21.55 |

The six-axis camera uses the center, fourth, intermediate, escape, fork and balance. DTK 23 favors the previous position under this calibration. The pivot-based fit mixes heights and still misses substantially. The photographic estimates constrain a direction more reliably than a precise displacement.

Run `python scripts/moonwatch/evidence/bridge_landmarks.py` at the repository root. The exported pin clears the landing wall by 0.047782 model mm. Its center lies 0.554568 inside the heel. The full bore lies under the heel. The locating function, depth, tilt correction and exact tolerances remain inferred.
