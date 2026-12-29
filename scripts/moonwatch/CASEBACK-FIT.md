# Caseback geometry compared with photographs

The initial baseline is [e57a749](https://github.com/aclyx/alexleung.ca/commit/e57a7493d8c16d1a649f0dd0a7fc003dd97caff4). The paired screenshots use the packed models with the rear glass hidden. Each row keeps the camera and pose fixed. The photographs informed model construction. Repeating fits on them tests sensitivity to alignment and edge detection. It cannot establish factory dimensions or the shape of a hidden face.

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

The two smaller fittings appear to have similar outer diameters in the upright and uncased photographs. The first revision widened the west surround from 0.270 to 0.324 mm to match the north one. It kept the steel center, height and position fixed. This left 0.095 mm of supporting metal at the nearest edge.

Fit the camera to the two large jewel centers and the north fitting. Sample outward every degree on the west fitting, using the rise from the dark surround to the bright deck. Compare the same accepted edge points with the projected polygons of each export. With 0.45 px Gaussian smoothing and half contrast, the RMS error fell from 3.536 to 2.975 px upright and from 2.808 to 2.383 px uncased. All 36 local and 15 movement-wide settings in each readable view favored the wider ring. The rear view had insufficient contrast.

The photographed boundary can include a reflection or a shadow. The diameter change left a center error. The [position check](#west-fitting-position) below measures the available support after moving both discs. These comparisons do not establish the diameter or depth of any hidden pin.

## Rib across the chronograph runner

![The brass strip below the central ruby widens in the right column. Both views show the runner at 220 degrees.](evidence/runner-rib.jpg)

The first rib revision changed its width. The [placement study](#runner-rib-and-opening-placement) below addresses the remaining offset. The flat widened from 0.155 to 0.280 model mm and the full width including bevels from 0.1829 to 0.3304. Both end centers, wheel phase, teeth and Z range (2.560–2.771) stayed fixed at this step. The rounded ends reach farther into the existing brass web. The images use the production movement at 36⅔ seconds, with the crystals hidden.

Measure the strip along transverse lines centered at (793, 1036) upright, (606, 584) uncased and (994, 980) in the review photo. The strip runs at 97°, 92° and 181° respectively, clockwise from image X. Scan the red minus blue channel on both sides at half local contrast with 0.45 px Gaussian blur. Compare the median width with a projection of the complete exported rib, including the bevel, using the surrounding landmarks to set scale.

| Native pixels | Upright | Uncased | Review |
| ------------- | ------: | ------: | -----: |
| Photo         |    8.80 |    6.80 |  11.98 |
| Before        |    4.60 |    3.24 |   7.86 |
| After         |    8.29 |    5.83 |  12.01 |

Across eight camera fits per image, three angles, three blur widths and three contrast thresholds, the new width agreed more closely in 648 of 648 comparisons. A second check using brightness improved in 574 of 576 usable comparisons. These settings reuse three images. They test width with centers aligned. Registering instead on the ruby and adjacent round port still leaves edge errors of 6.52, 9.23 and 2.33 px. The evidence does not settle the wheel angle.

The verifier measures both sides at three positions and three heights. The rib retains 0.008 mm clearance to the gold lip. The closest external surface in the assembled view is a teaching scale 0.019 mm above it. A conservative check across 3,276 sampled poses kept the entire rotating rib at least 0.089 mm from the other physical groups. The sweep cannot exclude interference between samples.

## Where the coupling cap bevel ends

![The wide bevel continues to the turn below the large screw in the right column. The vertical wall stays in place.](evidence/cap-return.jpg)

The [first cap comparison](#coupling-jewel-cap) stopped at 80% of the diagonal. The 15–80% result also holds in the [three earlier construction views A, B and C](README.md#photographic-reconstruction). Those views were omitted from the initial bevel fit, though they contributed to the wider reconstruction. The original taper turned back toward the wall too early near the screw.

Register the two centers as before, allowing for foreshortening from the screw rim in A, B and C. Extend the scan to seven more stations at 82.5–97.5% in steps of 2.5%. The table shows root mean square distance to the photographed light-to-dark transition on that end alone. The comparison starts from the first cap revision.

| Native pixels | Upright | Uncased | Review |    A |    B |    C |
| ------------- | ------: | ------: | -----: | ---: | ---: | ---: |
| First taper   |    6.82 |    3.79 |   6.45 | 5.67 | 6.84 | 2.48 |
| Later return  |    4.61 |    2.27 |   3.70 | 4.18 | 4.97 | 1.38 |

All 72 combinations of six fixed camera fits, three blur widths and four edge tests improved. The upper face now keeps its 0.160 mm inset to the end of the diagonal. The return around the curve uses an estimated 0.55 mm transition measured perpendicular to that line. The photos support continuing the bevel along the diagonal. They do not establish the curve beyond it.

Comparing the exported solids shows 0.00452 mm³ removed and no added material within numerical precision. The bore, lower bevel, underside, exterior wall and 96.18% ring support remain unchanged. The verifier checks the end of the diagonal and four further slices through the turn.

## Runner rib and opening placement

![Two camera angles show the same wheel position before and after the rib moves clockwise and the crescent narrows.](evidence/runner-opening.jpg)

Starting from [5ebc1ae](https://github.com/aclyx/alexleung.ca/commit/5ebc1ae51a93e3810026ebbbfb6e9b1e4cc1f975), align the toothed rim and the round port in each photograph. This leaves the rib and both ends of the opening free for comparison. The viewer pairs use the same 226° wheel position with the crystals hidden.

Measure clockwise from the port in the brass plane. The rib center moves 8° to 117.43°. The walls move to 35.75° and 168°. The angle between the rib and far wall falls from 66.59° to 50.57°. Turning the entire wheel would leave that angle unchanged. The three photos give 50.90°, 50.70° and 49.91°. Varying the camera, contrast threshold and blur over 288 settings gives 48.56–55.29°.

Fit the rim and port circles separately. Locate the rib center halfway between the two transitions in red minus blue. Scan across the near wall at radii 2.00–2.30 mm and the far wall at 2.22–2.42 mm. Compare the exported lines at those same radii, projected onto the original photographs. All 60 sampled rays were clear. The table shows RMS errors in native pixels at half contrast with 0.45 px smoothing.

| Feature    |     Upright |     Uncased |       Review |
| ---------- | ----------: | ----------: | -----------: |
| Rib center | 8.01 → 0.30 | 6.19 → 0.39 |  8.15 → 0.79 |
| Near wall  | 5.77 → 0.18 | 3.60 → 0.16 |  7.31 → 0.52 |
| Far wall   | 7.29 → 2.00 | 4.85 → 1.17 | 12.50 → 2.60 |

The same images informed the fit. The visible far edge spans only a short strip near the rim, so both walls remain radial. Their shape behind the heart is uncertain. The port, teeth, posts, staff, rib width and axial levels are unchanged. The rib still overlaps the web at both ends, clears the gold lip by 0.008 mm and stays at least 0.089 mm from other physical groups over 3,276 sampled poses.

## West fitting position

The following comparison records the previous upper fitting. The [joint fit](JUMPER-FIT.md) now uses both detached faces, the installed views and the working jumper to place the head and pivot together.

![The dark rim and steel center move together toward the middle of the rounded bridge tip.](evidence/west-position.jpg)

The dark rim and steel center sit on the same flat. The model shifts both 0.162 mm west and 0.135 mm south to (−9.099, 2.673). These two model solids have no pivot or motion of their own. The bridge outline, diameters, heights and bearing centers stay fixed.

Align the photographs on the runner jewel, minute counter jewel and north fitting. Fit the west rim from opposing pairs of light transitions. Measure its center error in the image. Then align the centers and compare the lit plate edge on up to 89 rays from 70° to 246° in the model plane. The second score isolates the spacing between the fitting and the plate edge.

| Native pixels  |     Upright |     Uncased | [A](README.md#photographic-reconstruction) | [Larger C](https://github.com/nmkr321/watchwireco/blob/af83392462460f79659637b1e5cdc50e8784a26b/watch-wire-engine/library/img/speedmaster-310/02.png) |
| -------------- | ----------: | ----------: | -----------------------------------------: | ----------------------------------------------------------------------------------------------------------------------------------------------------: |
| Center error   | 4.23 → 1.74 | 3.39 → 2.48 |                                5.07 → 1.68 |                                                                                                                                           5.21 → 1.59 |
| Plate edge RMS | 4.04 → 1.28 | 2.98 → 0.80 |                                2.94 → 1.23 |                                                                                                                                           3.75 → 1.19 |

Both errors fell in 225 of 225 readable fits across the first three views. Varying the registration, blur and thresholds left 18 settings unreadable. Larger C repeats a construction view at higher resolution and needed brighter thresholds. After shifting the three camera landmarks by ±1 px, the new position improved relative spacing in all 256 fits and center error in 227. Shifting the plate instead improved its absolute edge fit only in the uncased image. The exact position and hidden attachment remain estimates.

The minimum supporting margin increased from 0.095 to 0.148 mm. The rim still meets the plate and overlaps the steel center by 0.003 mm. Across 3,276 sampled poses, the closest separate solid was the rear glass at 0.332 mm. The verifier checks the common center at all eight rim levels in both exports.

## Straight bevel between the chronograph jewels

![The diagonal between the two jewel settings has a wider bevel on the right. The same edge appears dark in the top row and bright in the bottom row.](evidence/bridge-diagonal.jpg)

The striped face ends sooner between the minute counter and the runner in all four views. Move the upper edge inward by 0.220 model mm and blend the offset back to zero over 0.65 mm of the perimeter at each end. The wall below stays fixed. The bevel is now 0.248 mm wide with the original 0.028 mm drop. The inset leaves 0.063 mm to the projected central rim. Larger offsets suggested by the first three views would extend under that rim.

Align the two large jewel centers, north fitting and bridge screw. At 37 stations from 5% to 95% of the original diagonal, measure the first transition from the dark band to the striped face. Compare both exported edges with those same points. View [A](https://github.com/BankimKamila185/ecommerce-/blob/caa44c5917814287397aabaaba02b4f42ea834c4/media/image/Banner-Omega-Speedmaster-3861-Caseback_1100x.png) was held out when choosing this inset.

| RMS in native pixels | Upright | Uncased | Review |    A |
| -------------------- | ------: | ------: | -----: | ---: |
| Before               |    8.95 |    6.51 |  10.38 | 4.26 |
| After                |    3.45 |    2.90 |   3.39 | 1.10 |

All 1,656 readable first-edge comparisons improved as the camera, blur, search width and contrast criteria varied. Another 126 lacked enough samples. Taking the strongest rise anywhere in the search window favored the earlier edge in 359 of 1,725 readable comparisons, mostly in the review view. Reflections and the second edge leave the slope uncertain.

The exporter rebuilds the upper triangulation around the same four openings. Moving the original vertices without rebuilding would reverse seven triangles. Seven fixed sections check the upper edge, bevel, wall and underside on both decoded assets.
