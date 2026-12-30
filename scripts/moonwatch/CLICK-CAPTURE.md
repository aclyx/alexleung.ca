# Winding click at partial release · 075–077

[Revision 67](REVISION-67.md) checked first contact in each of the 56 spaces with the click already seated. Releasing the crown then always rounded the ratchet travel down to a whole tooth. A late interruption could therefore return almost a complete pitch of wind through a click that had already crossed onto the locking side.

![Release from empty and a second short wind](evidence/3861-review/16-click.png)

## Where the reverse reaction changes sign

Freeze the click at its current lift and turn the ratchet backwards to first contact. The normal through the moving nose changes from lifting the click to seating it when its line of action crosses the pivot. This argument uses a frictionless normal and assumes the lever follows the existing finite-rate return during winding.

In the [clock](../../src/features/moonwatch/mechanism.ts), the pivot-to-contact distance is the reach to the farthest vertex of the 20-sided nose. For each straight segment on the tooth profile, add that reach to the signed radial distance of its supporting line from the wheel centre. Divide by the wheel-to-pivot span to find the cosine of the required normal angle. Accept the reverse solution only when the perpendicular foot lies on the finite segment. The resulting critical lever angle is 0.006995 rad. Inverting the falling part of the existing lift table puts the transition at 0.991448 of a tooth. The [generator](controls.mjs) now shares the previously implicit segment count with the solver.

The [independent triangle probe](evidence/click_capture.py) freezes the lever on either side of that transition. It approaches to 0.00001 model mm before measuring the signed change of gap per radian of click rotation. All 56 teeth agree in each direction.

| Fraction wound | Lowest arm | Highest arm | Reverse reaction |
| -------------: | ---------: | ----------: | ---------------- |
|       0.991348 |   0.001227 |    0.001234 | lifts            |
|       0.991548 |  −0.001224 |   −0.001217 | seats            |

At the second probe, lowering the click at the attained wheel angle leaves gaps of 0.008744–0.013214 over 1,848 poses. Keeping the click down and winding the rest of that pitch leaves 0.006089–0.009874 over 952 poses. These are sampled gaps. The small distances are intentional play in the reconstruction.

## What changes on release

The first branch still returns unheld wind to the last whole pitch, subject to the work already spent. On the second branch the click settles immediately. The clock retains the attained angle within the available play. A further turn must still supply the rest of the pitch before the next lift. The ratchet, arbor, gear train, crown and reserve stay on the same angular account. As at whole pitches, the model omits travel across the running clearance under load.

For a reproducible interruption, start from empty, wind by `1.995 / 14` crown turns and inspect at 100 ms. The prior clock retains 1.000 pitch and 460.61 seconds. The revised clock retains 1.995 pitches and 919.03 seconds. A further `0.005 / 14` turn reaches 2.000 pitches. At 1.990 both clocks return to 1.000. The normal full wind still captures 390 pitches. The tests include crown pull, run down, a second wind and energy conservation.

This predicts a transition **in this reconstruction**. Treating the nose as a perfect circle changes its reach to the centre distance plus the radius and its direction to the centre bearing. The same calculation then gives 0.015049 rad and 0.990118 pitch. Neither precision is available from the service images. To determine real recoil and the loaded resting position, track a marked tooth and the click through slow and fast interrupted winding, with the underside visible. A force model also needs the leaf preload, nose profile, backlash and friction.

```sh
python scripts/moonwatch/evidence/click.py
python scripts/moonwatch/evidence/click_capture.py
node scripts/moonwatch/evidence/work.mjs > /tmp/3861-work.csv
yarn jest --watchman=false --runInBand src/features/moonwatch
```
