# What covers the balance wheel?

The coarse center wheel and the finer chronograph seconds runner both pass in
front of the upper arc when viewed through the caseback. Only the runner stops
when the chronograph stops. The large five-spoke driving wheel sits beside the
balance. On that side it is the small bridge with a ruby bearing that crosses
the rim.

## Evidence for the order

The [uncased movement](https://www.webchronos.net/features/66767/2/) shows the
overlapping edges. The [DTK teardown](https://ameblo.jp/t-watch-blog/entry-12959707282.html)
and [service montage](https://www.youtube.com/watch?v=gJDGvSYPijA&t=152s)
let us follow each feature as the parts above it come away. The montage and the
article document the same watch. Frame numbers below are the zero-based image
indices in the service survey.

- In 21–25 the small bearing and fixing remain after the balance leaves. They
  disappear together before the broad bridge comes off. The yoke pivot stays.
  The small bridge now carries the jewel and slotted fixing as one assembly.
- In 28–30 the bearing locations can be compared with the detached bridge.
  The upper shelf and lower portion of the broad bridge have separate controls
  for inspection. There is no evidence of a joint at that display split.
- In 31 the exposed coarse wheel overlaps the third, which overlaps the fourth.
  The old model reversed these rims. An arbor can cross several planes while
  its teeth work in just one. Moving the rims also required changing the
  mating pinions, the shoulders and the bearing clearances.

| Part                       | Old tooth band or rim | New band or rim |
| -------------------------- | --------------------- | --------------- |
| Chronograph seconds runner | 2.678–2.780           | 2.678–2.780     |
| Center wheel               | 0.240–0.390           | 1.888–2.008     |
| Balance                    | 1.430–1.860           | 1.430–1.860     |
| Fourth wheel               | 0.740–0.890           | 0.240–0.390     |

Values are model millimeters toward the caseback. The photographs establish
local order. The heights, bearing lands and hidden shoulders are reconstructions.
The 47-layer control separates the parts axially. Its order differs from
watchmaker removal in places, particularly at the overhanging small bridge.

## Position and uncertainty

The balance radius changed from 5.18 to 5.56. Rotating the regulating group
0.077 radians about the intermediate staff moved the axis from about
(2.511, 7.911) to (2.216, 7.531) while preserving the distances within the
escapement. The crown stop now reaches the new rim. The arm width, mass
locations, roller and outer spring support follow this reconstruction.

In the 880-pixel photograph the runner (434, 411) and driving wheel (243, 414)
set scale and orientation. The projected bearing is 6.05 pixels from the
mark at (380, 621). Six rim distances differ by 1.05–6.25 pixels. These are
fit residuals because the same photograph informed the geometry.

[Support measurements](evidence/balance-screw-study.csv) retain both anchors,
the screw, jewel and pivot marks. For complex image coordinates with y down,
map each mark p to 6.777 × conjugate((p − center) / (drive − center)).
Five assembled views put the fixing around x 9.94–10.06 and y 6.53–6.64.
Its existing position predicts the uncased mark within 1.54 pixels. In 23
the same calculation misses by 20.13 pixels. An earlier fit using additional
points at different heights missed by 26.35 pixels. Do not average these
registrations. The exposed staff, camera pitch and receiving boss need another
view. The screw position stays provisional.

A second test holds the center, drive, small bearing and all three lower
screws out of the fit. Eight unchanged marks in [the service images](evidence/balance-registration.csv)
establish an image-to-image similarity. From 18 to 23 the small bearing
misses by 2.18 pixels, the fixing by 4.19 and the center mark by 23.77.
An affine fit gives 3.80 for the fixing and 23.62 for the center. The exposed
center bore in 23 and the high shaft tip in 18 cannot serve as interchangeable
image anchors. A second camera model helps identify the source of the
disagreement without proving the precise depths or a machining tolerance.
The affine fit extrapolates poorly near the lower edge in 21, with up to
11.80 pixels of screw error in the comparison to 23.

Camera A used to include the balance in a 14-point limit of 4 per 1000.
The new fit fails that original test. Keeping all 14 gives about 5.8.
The check now reports the 13 others at 3.42 and tracks the displaced bearing
separately at 17.90 with a ceiling of 21. Camera B is at 16.46. In the
288-point comparison with revision 32, 23 errors fell, 259 held and six grew.
The larger errors are the radius at 110 s, four escape bridge marks at 152 s
and a bridge mark at 176 s. The largest increase is 7.31 pixels. Retain those
marks and the earlier camera as open discrepancies.

## Reproduce the checks

Run from the watch checkout with its installed dependencies. The projection
uses NumPy, SciPy and trimesh in the measurement environment.

```sh
node scripts/moonwatch/verify.mjs
python3 scripts/moonwatch/evidence/balance_projection.py > rim.csv
python3 scripts/moonwatch/evidence/balance_registration.py > registration.csv
```

The first check includes 118 rays in seven sectors. The second reads the GLB
at rest, samples one point per degree clockwise from twelve o’clock, 0.14 mm
inside the gold rim, and reports the foremost surface from the rear. Pass an
older GLB as its argument for a comparison. Revision 32 exposed 270 samples.
Revision 33 exposes 195. Of the rest, 59 meet the chronograph bridge, 47
the cock, 22 the small bridge, 21 the runner and 16 the center wheel.
These are model samples. The wheel phase and camera affect the visible arc.

The assembled sweep sampled 721 balance angles. The closest distance to the
center wheel was 0.028 mm, to the small support 0.115 mm and to the escapement
bridge 0.009 mm. Each is a surface distance in this export. None measures
factory endshake, elastic deflection or operating tolerance. The lower plate,
two exposed screw seats, bridge underside and escapement bridge contour
remain visibly or dimensionally uncertain.
