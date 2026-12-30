# Third wheel spoke width · 014

The upper right wheel in [dtK 33](https://ameblo.jp/t-watch-blog/entry-12959707282.html), reproduced on page 9 of the audit, exposes the two sides of each spoke. The short staff and its position among the loose train parts suggest the third wheel. Confirm that identification with a continuous removal view. In the [earlier mounted fit](MECHANICAL-AUDIT.md#relative-scale-of-the-hidden-train), DTK 31 gave a spoke half-width of 0.084 times the outer tooth radius. Other wheels visible through the openings can inflate that reading.

The loose view also favors a wider spoke. The model now uses 0.075 of the tip radius per side, up from 0.060. This increases the full width from 0.36559 to 0.45699 model mm within the original 0.150 thick web. Both pitch circles, tooth phases, hub, rim and bearing seats retain their dimensions. The change affects the five window outlines. The simulation does not compute inertia or bending stress.

## Register on the rim

Fit the support of the outer tooth envelope over 257° of directions, omitting the sector that contains the protruding staff. Include the projected thickness in each support distance. For gray 190 and the modeled thickness, the center is (949.81, 181.59) in the 1080 × 607 image. The ellipse semiaxes are 132.79 and 69.84 px, with the long axis clockwise 55.23° from horizontal.

Use the spoke that points down and left for calibration. Its transverse cut runs along the long axis, where the modeled thickness contributes zero width in the orthographic approximation. Read the bright transitions at both edges at eleven radii from 0.51 to 0.61 of the tip radius. The median width is 20.58 image px. The previous GLB projects to 15.94 px and the revision to 19.92 px. The measured half-width fraction is 0.0775. At the 0.005 resolution used here the two neighboring values are equally close. The lower one needs less extra material.

Use the other four spokes as spatial checks. For each, subtract the projected side wall contribution from the apparent half-width after rectification. At spoke angle θ from the long axis, this contribution as a fraction of the tip radius R is `depth / (2 R) × sqrt((a/b)² − 1) × |cos θ|` for fitted ellipse radii a and b.

| Spoke angle | Observed fraction | Previous absolute error | Revised absolute error |
| ----------: | ----------------: | ----------------------: | ---------------------: |
|        162° |           0.07489 |                 0.01489 |                0.00011 |
|        234° |           0.06585 |                 0.00585 |                0.00915 |
|        306° |           0.07460 |                 0.01460 |                0.00040 |
|         18° |           0.07764 |                 0.01764 |                0.00264 |

The mean absolute error for the four other spokes falls from 0.01324 to 0.00308. The 234° cut is worse. Across gray thresholds 170, 190 and 210, thicknesses 0.120, 0.150 and 0.180 and spoke directions shifted by −1°, 0° and 1°, the calibration result ranges from 0.07165 to 0.08100. The mean error for the other four improves in 21 of 27 variants. The median across all spokes and variants varies from 0.07335 to 0.07460 over the eleven stations.

These are correlated cuts in a single oblique view. The tilt correction assumes a circular rim and parallel projection. Perspective, lens distortion, reflections, bevels and partial occlusion by the pinion remain sources of uncertainty. A normal view with a separate edge view is needed for corner curvature and actual thickness. The sharp corners remain an approximation.

## Mechanical checks

[The regression](evidence/third_spokes.py) finds the 75-tooth extrusion in the GLB and measures both side walls at 55 stations. A conservative annulus spanning 0.35 to 0.76 tip radii at Z 0.786–0.936 contains the changed material through a full rotation. The center and fourth assemblies clear this annulus at all relative angles by at least 1.04075 and 0.59458 model mm respectively. Other components have no triangle crossing the annulus in the assembled rest pose. This check excludes the working teeth, which still need close contact. The [power path check](evidence/power_path.py) measures 0.120 axial overlap and 0.002054–0.002247 gap on the input mesh, 0.150 overlap and 0.001699–0.001787 gap on the output. The main verifier checks the two edges and center of every spoke at three radii.

Run from the repository root with the assembly environment plus Pillow, SciPy and rtree. The first check uses recorded measurements. The optional image pass checks the embedded JPEG digest. The final command is a negative control and must fail at the width assertion.

```sh
python scripts/moonwatch/evidence/third_spokes.py
python scripts/moonwatch/evidence/power_path.py
yarn moonwatch:verify

work=$(mktemp -d)
pdfimages -j -f 9 -l 9 "$AUDIT" "$work/p9"
python scripts/moonwatch/evidence/third_spokes.py "$work/p9-002.jpg"
git show 8dbcec6:public/assets/moonwatch/movement.glb > "$work/before.glb"
python scripts/moonwatch/evidence/third_spokes.py --model "$work/before.glb"
```
