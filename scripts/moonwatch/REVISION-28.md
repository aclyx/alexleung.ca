# 3861 · Opening the drum, holding a cam position and tracing hand speed

[Previous build](REVISION-27.md) · [Validation](README.md)

## What crossed on the way out

The assembled movement and the fully separated movement both passed their original tests. In between, the old 86-tooth disc swept through the spring, its hub hook crossed the floor, and the lower reset screw seat came through the lever.

The rim now has an opening. Its wall and catch lift with the floor, leaving the dial-side cover and friction spring together. The crown cutaway omits the floor and keeps the wall on the barrel. The broad seat stays on the bridge and the shank meets the seat at 2.247. The last change removed 0.022 of buried shank. All dimensions here are model millimeters.

The opening animation first flexes the two spring ends by 0.030 in opposite directions. They clear both hooks before any axial movement. The stack closes before the ends settle. This illustrates how the model separates. The service film does not show the hook shapes or the removal path. The flex changes sampled centerline length by at most 0.0184 and leaves at least 0.0132 radial clearance between turns.

Run these checks from the checkout with the dependencies in the validation notes.

```sh
python3 scripts/moonwatch/evidence/axial_stack.py
node scripts/moonwatch/evidence/snap_replay.mjs
python3 scripts/moonwatch/evidence/end_lift.py
python3 scripts/moonwatch/evidence/anchors.py
```

The sweep tests 10 poses in three stacks across the complete range of relative axial offsets. It samples 3,054,620 distances including repeated geometry. Surface intersections at zero separation must be matching end faces. Seated hammer faces must remain on the heart planes. A separate replay exercises 496 opening and closing sequences. Finite sampling can miss a short-lived interference. These tests cannot verify an actual assembly procedure.

## Under the barrel

At [2:34](https://www.bilibili.com/video/BV1dUZ4B2EYr/?t=154) the cover has three bores. At [2:37](https://www.bilibili.com/video/BV1dUZ4B2EYr/?t=157) the loose pinion has a through hole. The shaft now passes through a pierced cover, spring mount and pinion. Both tongues follow the flange. The jewel pivot belongs to the shaft. The two slotted heads are 3.80 apart across a 10.36 cover. Check the source outlines with the following command.

```sh
python3 scripts/moonwatch/evidence/hour-drive-fit.py
```

Mean distance from the selected outline picks fell from 12.95 to 2.23 player pixels outside and 4.80 to 1.03 inside. These are fitting samples. The independent still gives a slightly larger spacing ratio. Depths, loading and friction are estimates. The spring turns with the drum. When the lock stops the recorder, the spring slips on the stationary flange. Start clears the lock. Reset drives the pinion back through the meshed recorder.

## The return after a press

The exposed [lower cam](https://www.bilibili.com/video/BV1dUZ4B2EYr/?t=370) confirms two openings. Two supported stems now enter the plate. Its two measured orientations agree with the model within the uncertainty of the picks. Compare [Start](https://www.youtube.com/watch?v=j0BzS9nggaw&t=239s) and [Stop](https://www.youtube.com/watch?v=j0BzS9nggaw&t=243s). The visible connector edge retreats while the cam pin stays indexed. The working contact below the upper plate is occluded. The first drive and the end of the hour hammer return remain prescribed.

```sh
python3 scripts/moonwatch/evidence/cam_bores.py
python3 scripts/moonwatch/evidence/edge_angles.py
python3 scripts/moonwatch/evidence/operating_trace.py FRAMES
python3 scripts/moonwatch/evidence/hour_leaf.py PHOTOS VERIFIED_SOURCES_JSON
```

The last two commands require the original playback observations or photos. The separate review kit includes coordinates, procedures and results. The hour strip projects across the hammer heel in five fits. A projected crossing cannot establish contact or its direction.

## Rates and lighting

The Hands tab starts with six releases per second. Its timing path divides by the downstream gearing back to each branch. The power path starts at the barrel. A test compares every displayed wheel and hand with actual angular travel over 60 running seconds. The transfer and minute recorder jump once per minute, so their rates are averages. The 43-tooth friction pinion remains an inference.

The caseback steel shader contained a three-cycle cosine term. Successive recesses are 60 degrees apart, reversing its sign. The floor now responds to the reflected light and local grain. On identical geometry the head-on range of the six mean intensities fell from 66.47 to 0.12 on a scale of 255.

The frozen 288-point test measures projected locations and selected vertices. The older and newer builds have the same errors at this precision. Seventeen points remain at least 20 pixels away. Eleven persist under the original sensitivity trials. Keep the original labels, camera and errors alongside any alternative reading.

## One chamber for the strip

[DTK 32](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/83/5a/j/o1080060715760513631.jpg) shows the two outer faces. The separate 3861 [open-barrel sequence](https://www.bilibili.com/video/BV1dUZ4B2EYr/?t=150) supports the winding pattern inside the rim. Neither source measures the strip height. The earlier section confined it to a 0.092 cavity above a second partition, an empty layer and a solid backing.

The reconstruction now has a single winding chamber. The external faces, clutch screw positions, radial pitch and wind law stay fixed. The strip extends from −1.205 to 0.065 in model mm. That leaves 0.034 above the inside face of the cover, 0.027 above the screw ends and 0.017 below the opposite floor. The arbor steps up inside the cover to support the inner turns. Both eyes and catches move to the middle of the strip. These are illustrative joints. The steel hook remains part of the arbor and the wall catch lifts with the drum.

The [ribbon sweep](evidence/ribbon.py) checks both axial boundaries, the live faces at 201 levels and the projection of every chamber wall triangle. [Withdrawal](evidence/end_lift.py) translates the released strip beyond the taller hooks in both directions. The [anchor sweep](evidence/anchors.py) exercises the loaded and reverse shoulders on the live ribbon.
