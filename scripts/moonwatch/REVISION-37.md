# Revision 37 · Chronograph coupling

## What the images establish

The assembled [3861](https://ameblo.jp/t-watch-blog/entry-12959707282.html) shows only part of the coupling wheel. [Image 18](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/36/bd/j/o1080086415760513397.jpg) exposes the three wheels under the chronograph bridge. [Image 20](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/57/1f/j/o1080060715760513403.jpg) shows the detached carrier. A second watchmaker turns the part over at [6 min 04 s](https://www.bilibili.com/video/BV1dUZ4B2EYr/?t=364) and [6 min 08 s](https://www.bilibili.com/video/BV1dUZ4B2EYr/?t=368). The two views show a pointed rim and five spokes. Neither face resolves a second row of finer teeth. Overlapping parts can hide an edge.

[Image 26](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/ce/87/j/o1080060715760513425.jpg) shows both faces of the loose drive. Following brightness around a full turn gives 80 repeats in red and green on both faces. All 20 combinations of channel, face and trial frequency agree. Red minus blue loses contrast on the right and gives 81 or 82. The separate check of the installed wheel found 68 visible peaks consistent with 80.

The service video yields 36 or 37 visible coupling peaks on arcs of 223° and 230°. At four red thresholds the best angular fits are 59, 62, 60 and 60 at 6 min 04 s and 61, 60, 60 and 59 at 6 min 08 s. The uncased photograph gives 33 visible peaks compatible with 60. The same method on the runner in image 18 finds 72–78 peaks on a partly occluded arc. The best fits are 158 or 159. In the [side view](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/76/02/j/o1080060715760513400.jpg) the opposite edge fits a projected radius of 159.06 pixels. The number of repeats inferred from the near grooves varies from 156 to 173 when the sampled arc, projection and radius change. That view cannot settle the count.

## Why the wheel changed

Revision 36 added a second rim with 120 teeth to get equal drive and runner speeds. The available views do not establish that hardware. Revision 37 uses one five-spoke wheel with 60 teeth. Each coupling tooth advances the runner by two of its fine spaces. The 80-tooth drive turns once per minute, the coupling once per 45 seconds in the opposite direction, and the 160-point runner once per minute while engaged. Stop moves the coupling away from the runner while it stays meshed with the drive. Reset acts on the hearts with the coupling still clear.

[British Horological Institute, October 2024](https://bhi.co.uk/wp-content/uploads/2024/11/10-HJOctober24-AOTM.pdf#page=2) describes alternate spaces on a Glashütte Urofa 59. That is a precedent for this arrangement. It cannot identify the construction of an Omega. The 160 count follows from 80, two spaces per point and equal speeds. Only the first of those counts has a strong full-turn image measurement. The exact pitch, axial levels, pressure angle, pivot travel under load and pointed profiles remain reconstruction parameters.

## Fit across cameras

| Source                                                                                                                  | Drive diameter error | Coupling diameter error |
| ----------------------------------------------------------------------------------------------------------------------- | -------------------- | ----------------------- |
| Supplied uncased photo                                                                                                  | −0.48% to 0%         | +0.52% to +0.82%        |
| [Second service, 2 min 20 s](https://www.bilibili.com/video/BV1dUZ4B2EYr/?t=140), along the line of centers             | −0.92% to +2.11%     | −0.20% to +2.92%        |
| [DTK 23](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/7f/30/j/o1080086415760513412.jpg), shared plane fit | −8.29% to −5.63%     | Removed                 |
| [DTK 25](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/ff/39/j/o1080086415760513421.jpg), shared plane fit | −7.06% to −3.56%     | Removed                 |

Each range uses the same four color thresholds. A negative value means the rendered wheel appears smaller. The service views are oblique. The shared plane fit uses landmarks at different depths. It cannot separate depth, lens distortion and a real diameter error. Preserve the mismatch for an independent comparison with a calibrated view. No axis moved to improve these percentages.

## Validation and limits

The export has 60 points on each face of a continuous rim between model heights 2.56 and 2.77. The drive and runner working faces overlap different parts of that thickness. The tip radii are 3.0396816, 2.252772 and 2.9647728 model mm. Only these three rotating gear groups changed geometry. The teaching animation gates the display at the sum of the coupling and runner tip radii. During a 200 ms stroke the rims reach one another between 109 and 110 ms on Start and separate between 90 and 91 ms on Stop. These times describe playback. The model allows the illustrated runner rim to index separately from its hand as the teeth meet. The carrier correction stays within half a fine pitch. A force or friction calculation would be needed to predict a real hand jump.

The exported meshes were sampled at 16 positions per working pitch. The drive and coupling passed 3,840 poses. The coupling and runner passed 15,360, covering both possible first gaps. At each position both directions of a forced turn of 6% of one driven tooth pitch produced contact. Across 17 pairs there were 108,640 positions, 217,280 forced probes, no sampled collisions in the normal turns and no missed probes. Another 2,214 clutch samples check entry and exit across nine drive phases at three speeds. A finite sweep cannot establish continuous contact under load.

## Reproduce

Use Python with NumPy, SciPy and Pillow. Keep the numbered DTK originals in a separate directory. The player captures use the original 898 × 505 viewport. The analysis prints SHA-256 hashes. Different captures require manual registration before using the optional --unverified flag. The mesh checks also use trimesh and python-fcl.

```sh
python scripts/moonwatch/evidence/chronograph_rims.py DTK_DIRECTORY PLAYER_DIRECTORY
python scripts/moonwatch/evidence/runner_edge.py DTK_DIRECTORY/19.jpg
python scripts/moonwatch/evidence/bridge_photos.py PLAYER_DIRECTORY wheels
yarn moonwatch:build
node scripts/moonwatch/verify.mjs
python scripts/moonwatch/evidence/gears.py
python scripts/moonwatch/evidence/assembly.py
python scripts/moonwatch/evidence/all_pairs.py
python scripts/moonwatch/evidence/axial_stack.py
```

Use the [previous bridge study](REVISION-36.md) to check the positions below the drive. The reproducible photo comparisons record both the matched surfaces and the remaining uncertainties.
