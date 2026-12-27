# Reset in two 3861 recordings

In the [owner’s dial view](https://www.youtube.com/watch?v=UFBDXrpmQWQ&t=667s) the sweep hand points near 55½ seconds at 667.733333 s. It appears aligned with twelve at 667.766666 s. Those are adjacent displayed frames, 33.333 ms apart. The nearly vertical minute hand stays in place. The thumb covers part of the pusher. The camera cannot time the beginning of its travel.

In the [webChronosTV caseback view](https://www.youtube.com/watch?v=j0BzS9nggaw&t=246s), the requests for 246.26 and 246.30 s in [revision 68](REVISION-68.md) displayed frames timestamped 246.233 and 246.300 s on replay. Another frame at 246.266 s shows a blurred hammer. A second pass through the player reproduces all three. The 40 ms interval describes the two original seek requests. The displayed poses are 67 ms apart. Exposure time and editing are unknown.

These recordings show different watches and different stops. One constrains a short hand return. The other shows a hammer moving between its two positions. Neither times an hour reset or a second press at zero.

## Checking the short return

Run the movement tests with Node 24 and the project dependencies.

```sh
yarn jest --runInBand src/features/moonwatch/__tests__/mechanism.test.ts
```

The new test stops at 55½ seconds and waits for the upper pusher to return. It checks that the sweep approaches twelve clockwise from 27° short of zero and that two poses one video frame apart can show the full change. It leaves the phase of the camera relative to the pusher free.

At 1×, advancing the model in 0.1 ms steps puts the sweep at 1% of that return after 63.9 ms and at 99% after 71.2 ms. Revision 67 took 64.8 ms to traverse that fraction of the sweep. Revisions 68 through 70 take 7.3 ms. The short hand return begins late in the 32 ms hammer drop as the hammer closes on the heart. The model retains the 112 ms hour seating and 240 ms cap return as estimates. The films cannot establish those values or distinguish 7.3 ms from other short durations.

## Runner teeth at the start of Reset

The model aligns the runner teeth with the coupling wheel when the chronograph starts. That adjustment belongs to the toothed rim. The sweep hand, heart and indexing finger stay together on the staff.

At 1×, start at 120 ms, stop at 1,220 ms and press Reset at 1,920 ms. The stopped rim is at 7° and the sweep hand at 6°. Previously the rim jumped to 6° on the press while the brake still held it. The fixed camera below shows the brake shoe above the runner. Follow the dashed line from the first column to the second.

![A runner tooth used to move away from the dashed line on Reset. It now stays centered while the brake holds it.](evidence/reset-runner.png)

The rim now keeps its offset until the brake reaches full lift, about 43 ms into the stroke. The offset then eases to zero as the rear hammer seats at 72 ms. The hand still follows the heart. This timing uses the existing model stroke. The recordings do not establish relative motion between the rim and staff of a real 3861.
