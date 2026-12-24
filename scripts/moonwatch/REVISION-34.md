# The balance well and its screw seats

## What the teardown shows

The [DTK service sequence](https://ameblo.jp/t-watch-blog/entry-12959707282.html)
and [video](https://www.youtube.com/watch?v=gJDGvSYPijA&t=166s) show the
same watch. The photograph numbers below follow the zero-based service index.

- [23](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/7f/30/j/o1080086415760513412.jpg)
  exposes the curved two-jewel bridge and the adjacent striped support.
- In 24 the detached arch has two stepped screw holes, two jewel settings,
  three open circular ports and one oblong slot. In 25 the two bridges
  have left while the intermediate wheel, escape wheel and fork remain.
- The broad plate is still present in 28, then is shown from both sides
  in 29 and 30. The receiver holes at the balance remain after its removal
  in 31. In 46 the two curved windows also show through the mainplate.

The reconstruction now locates all three lands on the mainplate. The arch
has two stepped ends with inset slotted heads and projecting shanks. The
small support reaches its own lower seat. The old train-deck patches in this
recess and their dark circular trim are gone. A stepped field with overlapping
circular graining and pierced openings stays with the plate during separation.
The shanks, thickness of the arch, profile behind the wheels, surface pattern,
thread engagement and loaded clearance are estimates. Slot direction can
change during service.

## How the coordinates were chosen

The [picks](evidence/well-registration.csv) use six reference axes.
The affine image-to-model fit excludes all three mounting centers. Average
the two arch hole locations from 23, 25 and 28. Fit the loose part to those
seats and the two bearings using their centers in image 24 at (742, 235),
(246, 384), (533, 145) and (399, 234). The mechanical pivots remain fixed.
The three circular ports and the two ends of the slot use (405, 149),
(476, 190), (882, 272), (296, 234) and (306, 269). The new 1.125 and 1.415
model-mm seats are reconstructed contact planes.

For screw positions, 31 and 46 are checks outside the fit. Other features
of 31 informed the outline and openings. The two checks are views from
one service, so they cannot establish manufacturing tolerances.

| Source | Inner error in pixels, 33 → 34 | Outer error in pixels, 33 → 34 |
| ------ | ------------------------------ | ------------------------------ |
| 31     | 5.75 → 2.29                    | 11.37 → 5.25                   |
| 46     | 8.71 → 8.99                    | 17.96 → 12.25                  |

The small bridge fixing remains at the earlier assembled estimate. Error
ranges from 3.04 to 17.00 pixels. A common similarity across the five main
train axes in 23 has a larger residual at the outer arch screw than the
six-axis local calculation. Perspective and feature depth matter here.

## Where the model still differs

A whole-bridge comparison with 23 exposes a separate-looking central shelf
and angular silver patches where the photograph shows one continuous bridge.
The long stepped slot, short channel, pivoted lever, recesses and several
posts or fasteners are missing or incorrectly represented in the cutaway.
The displayed upper bearing surface belongs to the broad plate. It does
not demonstrate another removable manufactured part.

At 0.025 mm sampling, the 54-point boundary in 28 and the combined projection
of both display layers have intersection over union 0.878, up from 0.685.
The metric fills interior holes. It cannot score the missing slots, details
on top or the reverse surface. The median boundary distance is 0.412 model mm.
The five-spoke wheel projects to about 183 pixels versus 195–202 in 23.
The [uncased view](https://www.webchronos.net/features/66767/2/) gives 169
versus 181–184. The model appears undersized. Verify its count and pitch
together with the coupling and runner before adjusting any radius.

In the frozen 288 observations, 11 errors decreased, 270 stayed fixed and
seven increased. The old nearest-vertex metric assigns multiple features
at 152 seconds to the arch even where the projection meets other components.
At 176 seconds the two display layers reduce the 20.90 px distance at
(246, 293) to 6.51 px. Neither score proves a feature match. At 317 seconds
the (463, 294) plate mark now differs by 22.85 px and remains unresolved.
Retain all earlier picks and the construction-camera disagreement in revision 33.

## Repeatable checks

From the checkout root, using the existing movement measurement environment
with NumPy, SciPy, trimesh and python-fcl, run the following commands.

```sh
node scripts/moonwatch/verify.mjs
python3 scripts/moonwatch/evidence/well_registration.py
python3 scripts/moonwatch/evidence/well_supports.py
python3 scripts/moonwatch/evidence/assembly.py
python3 scripts/moonwatch/evidence/axial_stack.py
python3 scripts/moonwatch/evidence/all_pairs.py
```

The seating check covers contact on both sides of each assembled land and
releases it on separation. The connectivity check covers the six fixed
assemblies around the balance. It tests touching solids in the export.
It does not identify the physical fastening method.
