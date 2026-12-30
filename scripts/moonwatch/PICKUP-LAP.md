# Can the pickup carry one minute on a different schedule?

The [63 misses](PICKUP-REVIEW.md#does-backlash-at-the-neighboring-gears-account-for-the-gap) reject the displayed timing with the drive flats loaded. They leave a separate question open. If the sweep can move off its marks and the minute counter can follow the actual tooth contact, can the modeled parts complete a step?

**Yes, conditionally.** Both positions tested below admit a sequence of contacts through the crest and room for the counter to finish its step. At the outward stop all nine start phases can reach the crest within one drive turn with a particular initial choice of tooth space. This requires the collar to be there, stay there under load and return there after reset. Only the holding condition has a candidate force balance here. The trial changes no dimensions or playback timing.

## One sweep of the hand

[Measure the raw export](evidence/pickup_lap.py) with the web driving the staff and the staff driving the collar. The staff leads the pickup by 0.09516°. Compare a centered collar with the outermost position allowed by the slot. To find that stop, rotate the staff into contact with both flats, then slide the collar until a staff vertex first meets an end wall. Another 0.00001 model mm violates the bore. The wall prevents further extension. It cannot hold the pickup out against an inward force.

Start with the counter seated and the transfer resting on the flank that the counter drove at the end of the previous step. In the export the transfer can rotate 0.31467° before it must lift the counter. Sample this free travel in 16 intervals, then advance the counter in 128 increments through half a pitch. Seat the transfer on its driving flank at each increment. Find the incoming finger angle by approaching the exported tooth to within 0.0000001 model mm. At every contact advancing the finger a further 0.00001 radian at fixed transfer causes interference.

| Quantity                                         |         Centered |     Outward stop |
| ------------------------------------------------ | ---------------: | ---------------: |
| Collar displacement, model mm                    |                0 |        +0.024986 |
| Sweep at first contact                           |       352.05576° |       351.64782° |
| Sweep as counter begins to lift                  |       352.25999° |       351.86038° |
| Sweep at half pitch                              |       359.29834° |       358.44684° |
| Moment on transfer per unit nose force, model mm | −1.263 to −0.719 | −1.383 to −1.370 |
| Inward fraction of nose reaction                 |      0.650–0.964 |      0.437–0.669 |
| Highest minimum static coefficient at collar     |          0.27952 |          0.07068 |

The finger, transfer and counter progress monotonically through the lift. The nose always resists the finger and drives the transfer in the required direction. The transfer and counter contact normals also give the correct torque signs, with moment arms above 1.31 and 2.00 model mm respectively. Resolve the two collar reactions in the frame of the slot. For the centered trial the closed form in the script agrees with the [independent friction cone calculation](evidence/pickup_drive.py). The worst of the seven displayed positions required only 0.23256. A test limited to those beats misses the more radial load at the actual centered crest.

Now hold the finger still. Grant the [jumper](JUMPER-FIT.md) positive torque just past dead center and sample the remaining half pitch in 128 increments. The counter first crosses the available backlash, then drives the opposite transfer flank. Both moments change sign. The transfer ends one pitch beyond its initial position. There is room for the finger to depart, with more than 0.07 model mm clearance when centered and more than 0.05 at full extension. The approach and departure checks bound angular intervals by maximum vertex displacement. The loaded contacts and the counter return are sampled, so this is a candidate path. It does not bound friction between teeth, losses at the bearings, the time required to finish or a spring's ability to overcome those losses.

## One turn of the fourth wheel

A sweep turn and a drive turn need not end together. At one drive turn use the actual loaded coupling and rim phases from the [crest test](evidence/pickup_crest.py). Seat the web 2.41982° ahead of the staff. Compare three initial choices of tooth space at each of nine whole-beat starts. Each choice is held for that turn. No tooth is skipped in mesh.

| Initial web registration               | Hand error at drive lap | Centered reaches crest | Extended reaches crest |
| -------------------------------------- | ----------------------: | ---------------------: | ---------------------: |
| Displayed space                        |      −3.464° to −1.463° |                    0/9 |                    1/9 |
| One further 2.25° space at every start |      −1.214° to +0.787° |                    6/9 |                    9/9 |
| Minimize absolute loaded hand error    |      −0.964° to +1.036° |                    7/9 |                    9/9 |

With one further space, extension leaves at least 0.33884° past the crest. With the nearest loaded space the centered hand falls short by 0.01188° and 0.26213° on two starts. As a sensitivity check, allow the hand to lead by up to one beat (1°), allow any common clocking of the web and choose any gap separately at each start. The centered window is 1.70166° wide. The nine loaded phases span at least 1.99916° modulo pitch. Even that allowance leaves 0.29750° uncovered. No reference establishes that one-beat tolerance.

The registration test uses loaded endpoints. It cannot establish which space captures during the carrier swing. A recording resolving the sweep, web port and fourth wheel through multiple starts could test the hand offsets. An underside recording indexed to those marks through pickup, unloading and reset could distinguish a centered slide from a normally extended one. The static calculation uses two sticking flats and a frictionless nose. It does not identify the actual material pair, lubrication or a radial return. A stationary reset can still require [repeated withdrawal](PICKUP-REVIEW.md). No spring or fastening has been added.

Run from the repository root in the assembly environment with SciPy.

```sh
python scripts/moonwatch/evidence/pickup_lap.py
```
