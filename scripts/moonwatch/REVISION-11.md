# Three different springs in the chronograph

## What was corrected

A short rocking yoke returns the upper input, a bent wire acts on a sliding catch, and a separate leaf holds the minute counter on its mark in this reconstruction. Earlier versions gave the short yoke the job of releasing the hammer. They assigned the wire beside the slot to the minute counter. Those two assignments are superseded.

The [3861 service album](https://ameblo.jp/t-watch-blog/entry-12959707282.html) and its [video sequence](https://www.youtube.com/watch?v=gJDGvSYPijA&t=81s) show the same disassembly. Count them once. The [original linked service](https://www.youtube.com/watch?v=PxaIw-LHwQw) shows an 861. Pages 11–12 of the [earlier 1861 guide](https://mccawcompany.com/wp-content/uploads/2020/04/omega_1861_updated.pdf#page=11) suggest names for the connecting piece, yoke, leaf, bolt and wire. The guide cannot establish dimensions, interchangeability or hidden interfaces on the 3861.

### Start and Stop

With the [hammer lifted](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/86/2b/j/o1080086415760513243.jpg), look for the stud on the right of the short yoke. Follow its long face down to the connector. [One step later](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/47/47/j/o1080086415760513245.jpg) the yoke is gone. The loop remains above the exposed point and post. The [loose parts](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/5b/a9/j/o1080060715760513248.jpg) separate the three pieces. A [second service](https://www.bilibili.com/video/BV1dUZ4B2EYr/?t=118) helps identify the sliding blade and guides.

The model solves the rocking yoke angle from the moving post and a straight contact face. The loop follows the stud. The historical IDs `resetTrip` and `tripSpring` still index the original picks on that screw and loop. They now respond to the upper pusher. The lower input acts separately. Its shared pivot in the model remains an inference.

### Capture and release

Compare the [hammer in place](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/f9/fd/j/o1080086415760513238.jpg), [wire and slotted opening](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/2f/27/j/o1080086415760513251.jpg) and [detached wire and pin](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/99/bd/j/o1080060715760513386.jpg). The slot and shoulder support a sliding interpretation. The exact direction and distance of travel, the hook ramp, lower shoe and anchoring under the plate remain hypotheses.

On first Start the upper cam lifts the rear hammer. Its sloping hook pushes the pin aside. Once the hook passes, the wire returns the pin behind the shoulder. On Stop the pin holds the raised hammer as the cam turns back. On Reset the shoe clears the pin before the hammer drops. A deeper push moves the hour slide. This model prescribes the cam index and hammer timing. It does not solve holding force, spring preload, rebound or frictional self-locking.

### Minute pickup

On the [detached bridge underside](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/f5/92/j/o1080060715760513394.jpg), use the centers of the two large jewels at (144, 435) and (536, 511). Reflect into the caseback plane before measuring. The small jewel at (356, 366) then misses the transfer pivot by 9.75 px. The two fitted centers of the rocker and leaf miss by 0.03 px after rounding because those picks set their positions. They supply no independent accuracy test. The toe is 15.52 px from its estimated location in the loose view. The working model places it on a tooth, under a separate spring.

The reconstruction puts the jumper below the hammer in the exploded sequence. Lifting it past an installed hammer foot produced a crossing in the trial during pickup and running. The final 41-layer separation withdraws the foot first. The bridge, posts, jumper and leaf remain individually inspectable.

## Repeat the checks

Run from the project root after building the watch. Use the Python environment in the movement README.

```sh
node scripts/moonwatch/evidence/linkage.mjs
python3 scripts/moonwatch/evidence/assembly.py
python3 scripts/moonwatch/evidence/pickup.py
python3 scripts/moonwatch/evidence/all_pairs.py
```

In the review kit run `python3 "$KIT/tools/linkage.py"` against the matching source. It checks the GLB digest and generates the three synchronized cuts and 257 samples for each of four actions. The CSV reports minimum distances between the named groups. A small surface distance alone cannot identify the loaded face. The independent unit checks trace the post normal, the loop toe, pin travel convergence and shallow-stroke clearance. The 3D surface sweeps test unintended intersections. The moving parts keep a small positive running gap. The springs rock at their roots or bends as a flexure approximation.

## Evidence still needed

The three original 1:50 marks are retained under their original ID. They lie on the wire and fixing area. Their increasing distance from the relocated jumper is an identification conflict. Never fit a minute lever to those three marks. Score a new, independently identified set on another 3861 before changing any reference labels.

In the 1080 px original, a two-anchor registration on center and fourth puts the shoulder 63.41 px and the wire bend 45.54 px from their candidate picks. Affine trials retaining those anchors and adding the yoke screw, cam or balance leave 34.64–56.84 and 27.16–41.05 px respectively. Camera angle alone has not resolved the mismatch. The yoke screw, stud and connector also miss by 24.92, 32.41 and 19.84 px in the installed view. The position of a pin in an uncased disassembly can differ from the ready state. Capture normal and oblique views of the same exposed stroke with a stationary fourth-wheel bearing, center and at least one off-axis guide visible. Identify which face moves with each post. Record Start after zero, Stop, restart, the shallow release and full reset, including the underside. A silent, disassembled still cannot provide that sequence.
