# Calibre 3861 · Which teeth can we count?

**No concealed tooth count in this model has factory confirmation.** The evidence supports a revised timing hypothesis between small seconds and the escapement. The inspector distinguishes photo estimates, timing hypotheses and other estimates. Use **Explore → Inspect → Intermediate wheel** to see the new gearing.

## What the recordings change

The [3861 entry in the calibre data](https://github.com/peterhudson/timegrapher/blob/360c9b98f4d379ce58be3d1af7578ddff5bc4510/crates/timegrapher-core/data/train-wheels.json) cites Omega for a 3 Hz oscillator, Co-Axial escapement and nominal 50-hour reserve. Its only wheel entry for the 3861 is the balance. A [separate Speedmaster simulation](https://github.com/colinstark/watch-escapements#about-the-simulation) explicitly simplifies its layout. The related 1861 uses a different escapement. The later loose-part photographs below help distinguish the counts.

I measured two dial-up recordings, [A with a nearby Witschi reading](https://github.com/peterhudson/timegrapher-corpus/releases/tag/omega3861_coaxial_DU_10min_witschi) and [B](https://github.com/peterhudson/timegrapher-corpus/releases/tag/omega3861_coaxial_DU_10min). The [recording notes](https://github.com/peterhudson/timegrapher-corpus/blob/main/takes/omega3861_coaxial_DU_10min_witschi/README.md) say both came from the same contributor and may be the same watch. Both yield 2,880 beats over eight minutes, with mean fitted spacings of 166.671 and 166.669 milliseconds.

| Repetition in full balance cycles | Nominal time | Repetitions per minute | Relative power A / B | Phase agreement A / B |
| --------------------------------: | -----------: | ---------------------: | -------------------: | --------------------: |
|                                 3 |          1 s |                     60 |        2.528 / 3.533 |         0.408 / 0.578 |
|                                 8 |      2.667 s |                   22.5 |        2.170 / 2.263 |         0.382 / 0.372 |
|                                18 |          6 s |                     10 |        1.214 / 1.437 |         0.113 / 0.167 |
|                                40 |     13.333 s |                    4.5 |        0.974 / 0.981 |       −0.012 / −0.007 |
|                                48 |         16 s |                   3.75 |        1.513 / 1.770 |         0.193 / 0.259 |

I compared spectra around the whole beat and shorter intervals around the impacts. Each candidate period uses only harmonics coprime to that period, which excludes exact repeats of its shorter divisors. Relative power compares those bins to their six neighbors. A value near one means no local excess. Phase agreement is the cosine similarity of the complex coefficients for earlier and later repetitions. It ranges from −1 to 1. These are exploratory diagnostics. Neither statistic is a probability. Periods were chosen after looking at the data. A signal can come from meshing, a rotating part, a harmonic or a combination. Sampling once per oscillation also aliases higher frequencies.

The [ETA 2824 control with a photographed 20-tooth escape wheel](https://github.com/peterhudson/timegrapher/blob/360c9b98f4d379ce58be3d1af7578ddff5bc4510/docs/research/2824-train-wheel-counts.md) scores **16.394** at 20 cycles, much stronger than the 3861 results. It also has a 48-cycle signal of 1.406. The [Omega 8500 comparison](https://github.com/peterhudson/timegrapher-corpus/releases/tag/omega8500_coaxial_DU_3h) shows 4.137 at 8 cycles, 2.308 at 40 and 0.979 at 48. Matching a period alone cannot identify a physical part.

## Why the model changed

The previous last two pairs were 80 driving 8 and 36 driving 16. This gave a 10 rpm intermediate shaft and a 22.5 rpm escape shaft. The 10-per-minute signal can already arise at the proposed ten-leaf fourth pinion, or as a harmonic of the once-per-minute shaft. The 48-cycle component survives the removal of harmonics shared with an eight-cycle period. The revised candidate explains that additional pattern.

- Assign one turn per 48 balance cycles to the intermediate shaft and one per eight cycles to the escape shaft. That gives 3.75 rpm and 22.5 rpm. At half a star tooth per beat, eight star teeth yield 360 beats per minute.
- If 60 repetitions per minute represents fourth-wheel tooth passage, a one-rpm fourth wheel has 60 teeth. At 3.75 rpm its mating pinion needs 16 leaves.
- The required next ratio is six. For the model's pivot spacings the 60 and 10 pair has module 0.1154, close to 0.1032 for the previous pair. Module here means pitch diameter divided by tooth count in model units. This is a modeling preference. The pivot spacing itself is partly inferred.
- A 48 and 8 pair or a 72 and 12 pair also gives six. Even the first stage could be 45 and 12 if the 60-per-minute signal has a different origin. **The recordings do not choose among these counts.**

The virtual bridge relief now follows the swept tooth tips. Its depth and outline are construction choices. The measured 16-second span in the simulation recording contains 96 synchronous steps. The five spokes turn 360.01° in the decoded video. This tests rendering only.

## Loose parts in revision 20

[The later service evidence](REVISION-20.md) gives the intermediate wheel 78 teeth and its mating pinion 13 leaves. This replaces the 60 and 10 hypothesis above. The ratio and rates are unchanged. With the revised spacing the module of the last pair is about 0.079 in model units. The 16-leaf estimate for the preceding pinion has two hidden positions.

## Complete model inventory

The first number in each pair drives the second. A pinion’s teeth are also called leaves. An arrow between pairs denotes a common shaft unless the row describes a clutch or an indexing finger.

| Path                      | Teeth used                    | What is constrained                                                                                                                                                 |
| ------------------------- | ----------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Barrel to center          | 86 driving 12                 | The loose drum shows 86 tips. The center pinion is inferred. See [the joint constraint](REVISION-9.md).                                                             |
| Center to small seconds   | 80 driving 10 → 75 driving 10 | Net speed increase of 60. Individual counts remain estimates.                                                                                                       |
| Fourth to escape          | 60 driving 16 → 78 driving 13 | The fourth count is inferred. The loose wheels support the other three counts.                                                                                      |
| Crown to ratchet          | 14 → 43 → 56                  | The loose [pinion](REVISION-8.md) and [ratchet](REVISION-9.md) show both end counts. The [loose ring](REVISION-69.md) shows 43 teeth.                               |
| Time setting              | 12 → 14 → 14 → 36 → 12        | Estimated. One stem turn per cannon turn while pulled. Earlier playback incorrectly doubled stem rotation.                                                          |
| Ordinary minutes to hours | 12 driving 36 → 12 driving 48 | Net reduction of 12. The pinion sizes are estimated.                                                                                                                |
| Chronograph drive         | 80 → 60 → 160                 | The [drive](REVISION-21.md) turns a [single 60-tooth rim](REVISION-37.md). Each point advances two runner gaps, giving one runner turn per drive turn in the model. |
| Minute recorder           | One finger → 20 → 30          | The counter advances by 12° each minute. The transfer size cancels out. 20 teeth fit the loose wheel.                                                               |
| Hour recorder             | 43 → 72                       | The 43-tooth pinion is inferred. The steel register shows 72 tips. One turn takes 12 elapsed hours.                                                                 |

### The partially covered rim

The [straight rear view](https://github.com/nmkr321/watchwireco/blob/af83392462460f79659637b1e5cdc50e8784a26b/watch-wire-engine/library/img/speedmaster-310/06.png) shows a short gold arc behind the central runner, distinct from the fine points at the runner’s edge. The [oblique image](https://github.com/nmkr321/watchwireco/blob/af83392462460f79659637b1e5cdc50e8784a26b/watch-wire-engine/library/img/speedmaster-310/02.png) shows the different heights. Neither proves which lower shaft carries the arc.

On the 730-pixel crop defined in [CONTROLS.md](CONTROLS.md), the script locates 15 successive tips using the red minus blue channel. Fitting equal angular steps and a free center gives 77.72 to 79.17 teeth across four color thresholds. At threshold 50 the RMS tip error is 0.338 pixels at 78 teeth, 0.349 at 79, 0.370 at 80 and 0.389 at 75. Fixing the center to the runner gives 73.68 with a larger error of 1.557 pixels. Cropping the ends changes the best fit as well. Assigning an exact integer from such short, possibly retouched arcs would overstate the image precision. The reconstruction retains the 80-tooth center wheel. A relief in the bed now reveals a portion of that wheel behind the fine runner, where an arc appears in the photographs. The relief follows the visible envelope. The third wheel and balance can overlap the coarse arc from this direction. The modeled center-wheel assignment, exact count and depth remain provisional. Selecting a different count would also affect the going train. The reconstruction adds no second gear on the runner shaft.

## Repeat the checks

Use Python 3.11 or later with NumPy, SciPy, Pillow and FFmpeg. The scripts check file hashes. Use the four original FLACs in [README order](README.md#reproduce-the-measurements). The period scan reports all divisors of the sample length between 3 and 100 cycles. The earlier single-window study is retained in README for comparison.

```sh
python scripts/moonwatch/evidence/periods.py witschi.flac second.flac eta.flac 8500.flac
python scripts/moonwatch/evidence/partial_rim.py 06.png
yarn moonwatch:build
node scripts/moonwatch/verify.mjs
python scripts/moonwatch/evidence/assembly.py
python scripts/moonwatch/evidence/gears.py
```

The geometry check counts tips on the exported parts, tests 14 coplanar gear pairs and measures tooth passage on both branches of the stem. The assembly script requires trimesh and python-fcl. It checks both perpendicular gear pairs through the change of stem position. Tooth profiles, perpendicular engagement, backlash, forces and the escape impulse sequence remain simplified.

For a service-level count, the decisive evidence would be a 3861 train drawing with tooth and leaf annotations, or identifiable disassembly photos of both sides of each wheel and its pinion. The crossing of a bridge or a partial view of a jewel cannot identify the attached wheel. The dial-side hour recorder and keyless works require separate exposures.

### Checking the exported teeth

Run `python scripts/moonwatch/evidence/gears.py` from the site root after `yarn moonwatch:build`. It uses the same dependencies as `assembly.py`. The test compares the viewer’s angles with each pair’s tooth counts. It also turns the exported solids through the least common multiple of both counts at 16 positions per tooth pitch. This brings both shafts back to their starting angles. With the driver held at each sample, turning the other member by 6% of its pitch either way must produce flank interference. A visible gap on its own could hide a disconnected pair.

The stem has a 12-tooth face clutch on the winding side. The 14-tooth winding pinion and the 12-tooth setting end each turn a wheel on a perpendicular shaft. Their tooth profiles follow the swept clearance of the mating rim. The two teaching diagrams use the solid wheels’ outlines and phases.

The values describe a reconstruction. The images do not establish the hidden tooth forms, backlash or manufacturing tolerances. The counter finger, escapement, click, jumper and friction drives have distinct actions. The assembly sweep checks them separately from continuously meshing gears.
