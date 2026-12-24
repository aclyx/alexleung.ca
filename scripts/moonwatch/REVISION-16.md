# The split yoke and the screw beside the balance

The larger slotted head secures the train bridge. The smaller screw below it retains the split end of the moving coupling yoke on a fixed shoulder. The fork rotates while the retaining slot stays still. Inspect Start, Stop and Reset from the back, then isolate the bridge to see the support underneath. The yoke belongs to the chronograph. It is separate from the escapement fork.

## Register the photographs

Orient each 1080 by 864 service image on the runner and fourth-wheel centers. With image Y increasing downward, use the unit vector from runner to fourth wheel for movement X and the perpendicular toward movement Y, `(uy, -ux)`. Take 6.777 model mm as the distance between those centers. Measure both targets relative to the fourth wheel. The table gives the original picks in pixels.

| Service view                                                                                       | Runner  | Fourth  | Minute counter | Train screw | Yoke pivot |
| -------------------------------------------------------------------------------------------------- | ------- | ------- | -------------- | ----------- | ---------- |
| [234](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/0b/f7/j/o1080086415760513234.jpg) | 539,380 | 357,497 | 715,273        | 383,731     | 347,642    |
| [238](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/f9/fd/j/o1080086415760513238.jpg) | 541,379 | 384,528 | 693,237        | 454,753     | 402,675    |
| [243](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/86/2b/j/o1080086415760513243.jpg) | 544,387 | 368,521 | 711,259        | 417,756     | 373,671    |
| [245](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/47/47/j/o1080086415760513245.jpg) | 541,379 | 352,493 | 724,247        | 373,732     | 338,641    |

These are four views of one service. Allow at least two pixels on each manual center. Changes in viewpoint and height can introduce larger errors. The drive to pivot span ranges from 4.55 to 4.64 model mm on this registration. The adopted estimate of 4.565 falls within that range. Keep the pivot on the perpendicular bisector of the two observed coupling centers. Preserve both stops and the 2.1° change of bearing about the drive. The rigid yoke now turns 1.112° around its own shoulder.

In the upright 730-pixel reference system the train screw falls near (619,204). The old center was (615,218). Move its seat, slotted head and polished lip together. The screw now sits in the bridge surface. Moving the pivot alone intersected the bridge. The new shoulder relief, transition to the arm, lip and channel floor clear the moving jaws. Surface rays check the slot, flat, well lip, jewel, channel and exposed shoulder. The original slot point now lands on the polished flat.

## Tests and limits

- Repeat the photo fits using the counter to drive span and the [uncased 3861 view](https://www.webchronos.net/features/66767/2/). Both distances improve under both local alignments in all five images. The uncased image motivated the investigation. Its agreement is a cross-check, with no claim of an independent specimen.
- Use [Xbiao at 217, 222 and 227 seconds](https://www.youtube.com/watch?v=aXo58ITFG7c&t=217s). Hold out both the screw and pivot together. Under the expanded fit all five readable comparisons improve. At 227 s the smaller pinhole fit worsens the pivot from 14.03 to 24.77 px. The expanded fit improves only from 21.86 to 21.38 px. Do not discard the conflicting fit. The 217 s insert may reproduce a still. Obtain an aligned macro of the yoke in motion to resolve the remaining discrepancy.
- From the checkout, run `node scripts/moonwatch/build.mjs` and `node scripts/moonwatch/verify.mjs`. Check the train screw cap against its exported axis, both seating surfaces at two radii and 120 azimuths, and the unchanged steel photograph. Run `yarn jest --watchman=false --runInBand src/features/moonwatch`, then the movement and browser checks in [README](README.md).
- In the review kit run `tools/fork-sweep.py` with the extracted v15 site directory. The 401 equally spaced angular stops bound the entire rigid rotation. Subtract the farthest carrier radius times half the angular step from each minimum triangle separation. The lower bound is 0.01064 model mm. This concerns the carrier against the train bridge only. It does not establish elastic behavior, force, real running clearance, bearing wear or spindle dimensions.
