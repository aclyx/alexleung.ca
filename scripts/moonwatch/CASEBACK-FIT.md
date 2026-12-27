# Caseback geometry compared with photographs

The baseline is [e57a749](https://github.com/aclyx/alexleung.ca/commit/e57a7493d8c16d1a649f0dd0a7fc003dd97caff4). Each pair shows the packed models in the viewer with the rear glass hidden, from the same two angles at rest. The photographs informed model construction. Repeating fits on them tests sensitivity to alignment and edge detection. It cannot establish factory dimensions or the shape of a hidden face.

The comparisons use native pixels from the [upright](https://github.com/nmkr321/watchwireco/blob/af83392462460f79659637b1e5cdc50e8784a26b/watch-wire-engine/library/img/speedmaster-310/06.png), [uncased](https://github.com/nmkr321/watchwireco/blob/af83392462460f79659637b1e5cdc50e8784a26b/watch-wire-engine/library/img/speedmaster-310/04.jpg) and [review](https://github.com/nmkr321/watchwireco/blob/af83392462460f79659637b1e5cdc50e8784a26b/watch-wire-engine/library/img/omega-monochrome-watches-05.jpg) views. Lower root mean square (RMS) error means a closer fit to the selected edge. Distances are in model mm. Run `yarn moonwatch:pack` and `yarn moonwatch:verify` to check the exported surfaces in both assets.

## Chronograph bridge

![The striped upper face ends earlier beside the balance in the right column. The outer wall stays in place.](evidence/chronograph-bevel.jpg)

The bright face ends sooner toward the balance in all three views. The opposite edge of the dark band varies with lighting and the parts beneath. The change widens only the upper bevel, using a smooth taper from Y = 3 to 6. The 0.120 maximum in the design gives a 0.1162 maximum inset at the sampled vertices. The return past Y = 4.5 is inferred. Across 321 sections the outer wall stayed fixed and retained at least 0.2579 of straight height.

Align the two large jewel centers and the north fitting. At 13 sections from Y = 3 to 4.5, scan along projected X for the first high-contrast transition off the lit face. With 0.95 px Gaussian smoothing and half contrast, the RMS errors changed as follows.

| Native pixels | Upright | Uncased | Review |
| ------------- | ------: | ------: | -----: |
| Before        |    7.83 |    6.31 |   9.17 |
| After         |    6.08 |    5.12 |   7.09 |

All 297 combinations of view, camera fit, blur and threshold improved at the bright edge. The far edge remains uncertain. Its median error in the review photo rose from 3.78 to 3.82 px under the movement-wide fits. The maximum width and depth are estimates. The top face needs fresh triangulation because moving the old vertices alone inverts three triangles.

## Coupling jewel cap

![The diagonal bevel between the jewel and the screw widens toward the far end. The right column shows the revised cap from each angle.](evidence/coupling-bevel.jpg)

The yoke carries a small triangular plate above the coupling wheel. The difference between the projected edge of its upper face and the visible edge grows toward the screw. On the original 3.845 mm diagonal, the new edge recedes by up to 0.160 mm. The bevel keeps its 0.084 mm depth. Deepening it by the same amount would cut into the lower bevel. Subdivision into 32 segments keeps the wall and underside within 0.000001 mm of their original lines.

Align the jewel and screw centers, using the nearby driving wheel to estimate foreshortening. Sample 27 normals from 15% to 80% along the original edge. On the same scans, compare the drop in brightness with the intersection of each exported upper face. The nominal fit uses a Gaussian width of 0.85 px and a drop of 35 grayscale levels.

| Native pixels | Upright | Uncased | Review |
| ------------- | ------: | ------: | -----: |
| Before        |    5.62 |    2.73 |   5.07 |
| After         |    3.17 |    1.15 |   2.10 |

Of 3,159 settings, 68 lacked a stable edge. Among the remaining 3,091 settings, 3,088 improved and three uncased results worsened by at most 0.054 px. The return curve beyond 80% is inferred. At Z = 3.200 the cap section still supports 96.18% of the projected ring base. The slight overhang predates this change.

## West fitting on the chronograph bridge

![The right column shows the wider dark surround at the original steel center.](evidence/west-surround.jpg)

The two smaller fittings appear to have similar outer diameters in the upright and uncased photographs. The west fitting now matches the north surround at a radius of 0.324 mm. The previous radius was 0.270 mm. The steel center, height and position stay fixed. The nearest edge of the supporting deck is 0.095 mm beyond the new radius.

Fit the camera to the two large jewel centers and the north fitting. Sample outward every degree on the west fitting, using the rise from the dark surround to the bright deck. Compare the same accepted edge points with the projected polygons of each export. With 0.45 px Gaussian smoothing and half contrast, the RMS error fell from 3.536 to 2.975 px upright and from 2.808 to 2.383 px uncased. All 36 local and 15 movement-wide settings in each readable view favored the wider ring. The rear view had insufficient contrast.

The photographed boundary can include a reflection or a shadow. The residual center error remains. Moving the fitting as well risks leaving too little supporting metal. These comparisons do not establish the diameter or depth of any hidden pin.
