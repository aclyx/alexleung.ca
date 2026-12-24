# Which part moves when the ratchet turns?

Follow one tooth while turning the crown. Its flank lifts the short end of the click. The other end pushes against a long return leaf. As the tooth passes, the click drops into the next space. The pivot screw and the leaf post stay with the bridge. This is the winding stop. The chronograph has a separate pawl at its start lever.

## Evidence and interpretation

Compare the [bridge underside](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/19/5f/j/o1080060715760513824.jpg?caw=800) and [setting plate](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/14/16/j/o1080086415760513646.jpg?caw=800) with the [service sequence at 3:31](https://www.youtube.com/watch?v=gJDGvSYPijA&t=211s). The [album](https://ameblo.jp/t-watch-blog/entry-12959707282.html) and the sequence share images. They count as one source. They show the hardware at rest. An exposed, uninterrupted winding stroke would let us test direction, bending, backlash and reverse holding.

- **Two supports.** The slotted boss and round post set the new pivot positions. Their misses of 0.08 and 0.13 pixels measure a fit to those same marks. Omitting pairs of registration controls raises the misses as high as 5.84 and 6.48 pixels. The older crop and transform give a separate comparison on the same subject. The click miss fell from 59.90 to 2.40 pixels.
- **Ring and plate.** The ring now turns around a fixed four-port disc. The minute recorder passes through an offset sleeve. The two axes are 0.973 model units apart. The older crop's ring center miss fell from 23.77 to 11.10 pixels. The full image gives 9.61 pixels. The four openings still miss by 6.61 to 12.66 pixels. The photograph shows wider spacing between the large openings. The location and function of the hidden sleeve remain hypotheses. Keep the [44-tooth estimate and alternatives](REVISION-9.md).
- **Selector.** Moving the lever pivot required changing the journal, slot and track. The stop blade sweeps through a relief cut in the bridge. At [4:52](https://www.youtube.com/watch?v=gJDGvSYPijA&t=292s) the two frozen selector misses fell from 18.66 and 18.82 to 2.77 and 4.05 pixels. On the separate setting plate the selector, yoke and pinion miss by 14.98, 14.49 and 13.17 pixels. The pinion improves in the [3:56 view](https://www.youtube.com/watch?v=gJDGvSYPijA&t=236s) and worsens at [3:39](https://www.youtube.com/watch?v=gJDGvSYPijA&t=219s). Retain both camera fits. A farther shift toward the ring photograph caused interference at the selector and stop blade.

## What the sweep tests

The click follows the exported ratchet profile. The return leaf rocks about the second post to follow the rounded heel. The rigid leaf represents a changing angle. We still need to measure its true flex, preload and ability to prevent reverse rotation under torque.

| Surfaces             | Minimum gap | Maximum gap |
| -------------------- | ----------: | ----------: |
| Ratchet and nose     |    0.005992 |    0.010458 |
| Heel and return leaf |    0.010100 |    0.012016 |
| Click and screw      |    0.015197 |    0.015405 |
| Return leaf and post |    0.010000 |    0.010000 |

These gaps are in model units across 4,097 positions within a tooth pitch. The two fixed seats have 0.004 clearance to the bridge. The recorder shaft has 0.07562 radial clearance and the disc clears the winding ring by 0.01561. These are geometry checks. A positive gap cannot prove force transfer. Repeat the test in the winding cutaway, the full assembly and the separated layers. Only the click and leaf should move on their supports.

## Will the tooth lift the click in both directions?

The first fit passed the forward sweep but left the nose near the crest at whole crown turns. A frozen lever there missed the first half pitch of the forward engagement test. The revised nose sits in a gap at each whole tooth advance. The return speed is bounded over the short release interval. That limit illustrates the spring response. It is independent of any measured stiffness.

At each of the 56 seated positions, hold the lever still and turn the exported ratchet toward the nose in each direction. Search in 1/512 pitch steps, then bisect the first approach to 0.0001 model units. Differentiate that clearance with respect to a small lever rotation, using both 0.00001 and 0.000001 radians. The signed derivative gives the lever arm for a unit normal force under a frictionless contact approximation.

| Attempt | Fraction of a pitch | Signed arm | Result across all teeth |
| ------- | ------------------: | ---------: | ----------------------- |
| Wind    |             0.01334 |    +1.7690 | 56 lift                 |
| Reverse |             0.02635 |    −0.1228 | 56 seat                 |

The smaller reverse arm makes the result sensitive to the tip profile and pivot location. A complete crown revolution advances fourteen whole pitches. A partial turn or a hard stop at full reserve can leave the click between those positions. The simulation does not let a released crown recoil to the previous detent. The directional probe does not establish reverse holding torque or rebound behavior.

## Repeat the checks

Use the repository toolchain and the Python geometry environment described in [the previous revision](REVISION-9.md). From the repository root, the following commands rebuild the model and replay the picks and motion checks. Supplying two authorized local JPEGs as the last arguments to the underside script also verifies their digests. Use the unscaled 800-pixel versions in link order.

```sh
E=scripts/moonwatch/evidence
node scripts/moonwatch/build.mjs
node scripts/moonwatch/verify.mjs
node "$E/underside.mjs"
node "$E/underside.mjs" "$PHOTOS/ring.jpg" "$PHOTOS/motionPlate.jpg"
for test in click assembly gears all_pairs solids selector openings fittings supports ribbon pickup reset lock_return
do
  python3 "$E/$test.py" || exit 1
done
```

Keep the original camera fixtures, isolated contours and video picks frozen. Reject a change that hides a worse view by moving the camera. Recheck adjacent moving parts, shaft clearances, all 17 gear pairs, hand traces and supported separation settings after any change to these axes.
