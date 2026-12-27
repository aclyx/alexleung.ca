# Pierced plates and the fourth pinion

The comparison starts at [f6748c1](https://github.com/aclyx/alexleung.ca/commit/f6748c1bb16e3897840b291a5e9e8ede497dce9e), with the same pivots, camera and operating poses on both sides. All distances refer to the model.

## Why the background showed through the seconds heart

In **Chronograph → Teeth**, turn five steps right and eight down from the preset with the glass hidden. At this angle the near edge of the opening should hide the background behind the inner wall.

![The seconds heart from the same angle. The blue background shows through the original opening on the left. On the right the wall lines the opening.](evidence/seconds-heart-bore.png)

These are native 400 × 400 crops from independent loads of the two packed models on a 1600 × 1000 canvas. The corrected wall covers 9,192 pixels that were transparent before, counting at least 50% coverage after antialiasing. The straight assembly view hid the issue.

When the perimeter and a hole both run clockwise, the extrusion can leave the wall facing away from the opening. Reversing the input path would also change the bevels. At export, the generator follows shared edges from the upper face of each affected solid and reverses the triangles and normals that point the wrong way. It checks for normals shared with unaffected faces.

This corrects 23 openings across 13 solid ranges, including both rear hearts, the coupling yoke, the brake and the hour recorder yoke. The wall change alone reverses 2,432 triangles and 5,330 normals. All coordinates and construction boundaries stay fixed. A separate scan welded identical positions on 799 connected, closed solids with measurable volume. The count of conflicting shared edges fell from 960 to zero. The other 377 ranges did not meet those conditions.

## How closely do the teeth follow the curve?

Hold the 75-tooth third wheel still. Turn the 10-leaf fourth pinion back until the driving flanks first touch. Repeat over one tooth pitch at 512 positions. The range of those angles shows how much the straight segments used to draw each curved flank affect contact.

![Contact angle at 512 positions. Increasing the pinion from seven to fourteen segments reduces the range from 0.06088° to 0.02053°.](evidence/fourth-pinion.png)

Only the fourth pinion uses the finer sampling. The same involute passes through all 180 previous outline points. The 140 new points lie at most 0.000398 mm from the old chords. The range fell 66.3%. The animation still uses the same fixed ratio. This test cannot establish timekeeping accuracy, backlash or wear in a real watch.

Across 2,400 positions of the third and fourth wheels, both exports cleared by at least 0.0016986 mm. The fourth and intermediate wheels cleared by at least 0.0020440 mm over 3,840 positions. Forcing contact on either flank produced interference in every case. The combined changes add 560 triangles and 23,520 bytes to the source file. The packed file grows by 8,544 bytes to 17,512,248 before HTTP compression.

## Repeat the checks

Use Node 24 and the locked project dependencies. The optional fourth pinion sweep uses the Python environment for [gears.py](evidence/gears.py). Run from the repository root with a writable scratch directory in `$D`.

```sh
yarn moonwatch:pack
yarn moonwatch:verify
git show f6748c1bb16e3897840b291a5e9e8ede497dce9e:public/assets/moonwatch/movement.glb > "$D/before.glb"
python scripts/moonwatch/evidence/fourth.py "$D/before.glb" public/assets/moonwatch/movement.glb "$D/fourth.csv"
```

The verifier checks both ends of the exported pinion. It identifies each pierced plate by component, finish and axial limits and checks the direction of shared edges, stored normals, enclosed volume and number of openings. For each of the 13 ranges, I restored the old triangles and normals in one copy and reversed only the corrected wall normals in another. The checks rejected all 26 copies.
