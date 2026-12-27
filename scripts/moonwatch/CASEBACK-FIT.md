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
