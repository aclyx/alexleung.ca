# Can the transfer use a rounded tip?

The [counter](PICKUP-REVIEW.md#one-crest-under-the-jumper) uses a circular crown tangent to its final two flanks. [Applying the same construction](evidence/transfer_crowns.py) to the 20-leaf transfer improves the fit to a photograph but loses contact before the jumper reaches its crest. The exported transfer keeps its current profile.

## Shape in the service photograph

Use the loose gold wheel at lower right in [DTK 19](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/76/02/j/o1080060715760513400.jpg), as embedded on page 13 of the audit. Find the first outward crossings of a red-minus-blue threshold. The wheel gives 20 peaks. Fit an affine projection of a circle to alternate peaks. Evaluate the other ten teeth, then exchange the two sets. Estimate each local tooth axis from its upper edge. Compare height along the axis at the center and at angles ±0.025 radians. Divide the mean drop by the local peak radius.

| Quantity                                               | Normalized drop |
| ------------------------------------------------------ | --------------: |
| Median measured across teeth, range over 12 trials     | 0.00447–0.00744 |
| Exported chord                                         |               0 |
| Tangent arc with existing tip radius                   |         0.00692 |
| Median across trials of mean absolute error, chord     |         0.00674 |
| Median across trials of mean absolute error, trial arc |         0.00303 |

The arc is closer on 14–20 teeth per trial. The four color thresholds and three local axis choices sample the same compressed photograph. The signal is less than a pixel on a wheel of roughly 90 px radius. Blur, visible side walls, perspective and illumination can round a flat tip. This view supports studying curvature but cannot determine the working profile.

## Reach at the present registration

Keep the pivot positions, pitch, outside radius, phase and finger reach. The trial arc radius is 0.079395 model mm. The flanks below its tangency end at radius 1.616594 or less about the transfer. The finger cannot reach within 1.634655 of that axis at any angle, even including 0.0003 of numerical clearance. Only the trial crown can engage.

Give every crown its full bounding disk and the finger its entire swept disk plus the same clearance. Let D be the center distance, B the radius traced by a crown center, β the positive amount of transfer travel and δ the existing 0.024 rad phase offset. Up to half a pitch, the nearest crown center has squared distance D² + B² − 2DB cos(β − δ) from the runner. Once that distance exceeds the sum of the disk radii, no finger angle can push the tooth.

- The disks permit at most **0.460795 pitch** with the [refined nose](PICKUP-REVIEW.md#contact-at-the-rounded-nose), down from 0.461205 in #457 of advance. The stable return after the jumper crest starts at 0.5 pitch. This leaves a gap in positive drive even with a restrained finger.
- For the nominal analytic finger, the radial overlap required just to touch at the crest is at least 0.023048 model mm, compared with 0.019 today. Mere tangency would leave the torque and reset clearance to verify.
- Rephase the analytic circles independently at each of the 63 displayed loaded poses. Allow a gap from zero to 0.0006 on the incoming side. The largest lower bound on phase correction is +0.95517° and the smallest upper bound is +0.59710°. One phase shift cannot preserve all those positions.

These bounds test one alternative without stored energy or inertia to bridge the missing motion. Any replacement needs the transfer and mating counter profiles, indexing, nose geometry, release time, restraint and reset travel checked together. A head-on macro of the transfer beside a scale and synchronized marks on both wheels and the finger through a change would help distinguish competing profiles.

Run with the assembly environment, SciPy and Pillow. Omit the JPEG argument to run just the geometric tests.

```sh
pdfimages -f 13 -l 13 -j "$AUDIT" /tmp/p13
python scripts/moonwatch/evidence/transfer_crowns.py /tmp/p13-002.jpg
```
