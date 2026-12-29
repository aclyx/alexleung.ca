# 103 · The projecting end of the dial blade screw

In [dtK's 3861 service](https://ameblo.jp/t-watch-blog/entry-12959707282.html),
DTK 0 shows the slotted head beside the spacer. DTK 1 shows the loose
fastener beside a curved blade and the three smaller spacer screws.
A narrower light end projects beyond several dark ridges. DTK 2 shows
an open seat at the earlier head position. See the
[installed registration](SERVICE-FIT.md#which-piece-came-off) for the
identification. This is one service. The exact screw joint, blade angle
and purpose of the projecting end remain uncertain.

## Fit the head, measure the tip

Use the native 800 × 450 print JPEG. Crop x = 576–664, y = 139–232.
Scale by the width of the head perpendicular to the screw axis.
Sample the head outline with six parallel lines offset by ±35%, ±38%
and ±41% of that width. Fit the twelve crossings by trying orthographic
tilts from 0° to 60° in 1° steps and rolls in 30° steps. The broad head
sets the scale and all twelve crossings lie clear of the shank. Hold
out the end and measure how far short it falls along the projected axis.
Positive errors are short. The photograph also informed the change.

| Axis toward the head | Previous tip error | Revised tip error |
| -------------------- | -----------------: | ----------------: |
| Initial 197.7° ±2°   |    4.13 to 5.22 px |  −0.20 to 1.11 px |
| Head fit 203.8° ±2°  |    4.67 to 5.40 px |   0.50 to 1.33 px |
| 203.8° at cutoff 155 |            5.09 px |           0.93 px |

Angles increase from positive X toward image Y. The second direction
minimises head error at cutoff 155 over a 195.7–206.8° search in 0.3°
steps. Head RMS drops from 1.69 to 0.41 px with this camera change.
For each direction vary the line ±2° in 1° steps and grayscale cutoffs
from 115 to 195 by 20. At 34 px toward the tip the visible width is
14.00–16.25 px in the second set. The nominal new projection gives
15.32 px. Extending the broad shank at full diameter misses this step.
The sensitivity ranges do not include perspective or lens distortion.

## Fit inside the movement

Keep the head, blade, seat and axis in place. The broad threaded
portion stops earlier and the smooth pilot extends the screw to
Z −1.879, gaining 0.184 model mm. The three turns and thread profile
are illustrative. The exposed receiver stays on 007. Its thread is
represented by a smooth bore so the viewer can lift the screw straight
out. The narrower pilot reaches a blind socket in the first skin of 001. The photos cannot establish that hidden construction or its depth.

The revised pilot clears the socket wall by 0.02077 and the intact floor
by 0.01300 model mm. Moving it axially by 0.016 hits the floor. A 0.030
offset along either transverse axis in either direction hits the wall.
The blade assembly retains its previous gaps of 0.003 to 007, 0.012 to
008 and 0.034 to the subplate.

Run offline with the dependencies for `assembly.py` and Shapely. The
optional JPEG argument also needs Pillow and SciPy. Without it the
head comparison uses the archived nominal crossings.

```sh
python scripts/moonwatch/evidence/blade_pilot.py --photo /path/to/img-010.jpg
python scripts/moonwatch/evidence/dial_blade.py
```
