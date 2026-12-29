# Dial works, display and case

See [the service follow-up](SERVICE-FIT.md) for the revised spacer, separate curved blade, reverse settings and case controls.

Numbers follow the supplied audit's component IDs, matched to GLB group names. Export order differs. The [DTK teardown](https://ameblo.jp/t-watch-blog/entry-12959707282.html) documents the movement. The steel reverse-panda [dial references](DIAL-FIT.md) and [case references](CASEBACK-FIT.md) document the exterior. Distances are model mm. None is a measured factory tolerance.

## Minute-wheel support · 059

The 3861 sequence shows a bright centre in the installed pinion ([DTK 42](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/14/16/j/o1080086415760513646.jpg), extracted image 059), an open bore through the loose pinion ([43](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/cf/fd/j/o1080060715760513647.jpg), 060) and a projecting post in the empty circular seat ([45](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/6f/47/j/o1080086415760513649.jpg), 062). A fixed post through the rotating wheel accounts for all three views. The exact bearing length and retention are unresolved.

The [mount check](evidence/dial_mounts.py) holds out the wheel centre (475, 263) and exposed post (482, 272) on the original 800 × 640 frames. Fit the two plates using the centre, fourth, third, intermediate and balance axes. Add the counter, idler and apparent yoke pivot in turn. The installed centre predicts the exposed post within **1.65–2.42 px**. Projecting the model axis into those same photographs gives 4.24–8.97 px installed and 2.82–7.76 px exposed. These fits support the correspondence. They leave the exact axis and its height uncertain.

On the old GLB (`82725851`), clipping all triangles to a 0.8-wide square around the wheel axis finds **no other surfaces** over the hub's full −2.590 to −2.140 span. The nearest dial plate ends 0.050 away. The revised steel pinion, brass rim and joining sleeve have a continuous bore over a fixed post on the plate. The bore radius uses the opening's apparent fraction of the loose wheel. Parallax, the dark inside wall and the choice of edge affect that fraction. The post diameter and length are inferred. The nominal bore radius is 0.330. The innermost polygon chord lies at **0.32366**, leaving **0.01166** radial clearance around the 0.312-radius post. Its tip projects 0.071 beyond the pinion face. This checks radial support and clearance. Axial retention is still an open question.

## Inventory

| Audit and GLB group                      | Shape, role and limits                                                                                                                                                                                                                                                                           |
| ---------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| 007 `dialPlate`                          | Recesses, screw seats, bearings and posts visible in 059 and 062. Plate layers represent machined relief. Polished centres at the third, intermediate, escape and fork bearings are fixed visual proxies in the baseline. A bright centre alone cannot prove a separate plug or a through pivot. |
| 008 `dialSupport`                        | Windowed spacer, central tongue and three screws in 009–010. See [the new aperture and blade comparison](SERVICE-FIT.md) for 008 and 103. Hidden seating and endshake remain inferred.                                                                                                           |
| 058 `cannon`                             | Stepped hollow pinion inside the hour pipe, visible in 015 and loose in 019. Carries the minute hand. The [earlier proportion check](REVISION-18.md) supports the enlarged lip. Friction is prescribed.                                                                                          |
| 059 `motion`                             | Solid-web compound wheel with a smaller pierced pinion. The modeled 12-to-36 and 12-to-48 meshes reduce the cannon speed by twelve at the hour wheel. The installed views favor twelve leaves on 059. The loose view depends on contrast.                                                        |
| 060 `hourWheel`                          | Gold wheel with flared pipe over the cannon. Image 019 shows a continuous web around the central shoulder. The former “spoked” index entry was misleading. The reverse face and washer section remain uncertain.                                                                                 |
| 084 `subplate`, 085 `dial`               | White register floors below a stepped black face, polished aperture rims, applied markers and twin plots at twelve. One continuous backing is modeled. The photographs do not resolve attachment, feet or varnish depth. The viewer supplies printed scales.                                     |
| 086 `bezel`                              | Steel carrier, rehaut and ceramic insert, 39.62 across. The tachymeter artwork follows the front views. The hidden shoulder and locking geometry remain estimates.                                                                                                                               |
| 087 `second`, 088 `minutes`, 089 `hours` | Small polished pointers on fourth, minute counter and hour recorder. Shared 1.300 hubs fit two views. The dark underlay improves legibility and belongs to the blade finish. It has no independent part identity.                                                                                |
| 090 `hour`, 091 `minute`, 092 `sweep`    | Central hour and bent minute blades fit nested pipes. The earlier audit's proposed strip shortening was implemented in #398. It did not settle minute-hand length. The chronograph needle extends beyond the luminous arrow and resets with its heart.                                           |
| 093 `caseBand`                           | Asymmetric steel middle, twisted lugs, through bores and control recesses. The lug hallmarks, strap, bracelet and spring bars are absent. Interior clamping details remain unresolved.                                                                                                           |
| 094 `rim`                                | Six tool recesses and a stepped window seat. The interrupted inner spacer arcs are approximate. The caseback thread, movement retention and gasket stack are unresolved.                                                                                                                         |
| 095 `frontGlass`, 096 `rearGlass`        | Raised domed front and flat rear sapphire. The outer profiles follow product photos. Inner curves, buried seats and seals cannot be recovered from assembled views.                                                                                                                              |

[Chronograph hardware](CHRONOGRAPH-AUDIT.md) covers 048–056 guides, screws, return springs, yoke, pawl and inner end of the reset pusher, plus 097–102 pusher collars, buttons and rods. The signed crown and stem are [070–071](KEYLESS-AUDIT.md). **057 `resetScale` is a teaching overlay**. Its two rings, 90 ticks and two pointers are section-only geometry. Exclude them from physical inventories and collision checks. A standalone physical export should omit that group. Avoid counting finish layers, paired construction solids or a grouped set of screws as individual service parts without teardown evidence.

## Checks

Run `python scripts/moonwatch/evidence/dial_mounts.py` and `python scripts/moonwatch/evidence/hands.py` from the repository root. Pass a prior GLB to the first command to reproduce the missing support. The bearing check compares the minimum projected bore radius over every moving triangle with the maximum post radius, checks axial coverage and verifies post attachment to the plate.

All six hands form internally connected groups. Axial overlaps in 087–092 order are 0.139, 0.143, 0.139, 0.078, 0.044 and 0.065. The first five keep phase with their shafts through 1,052 poses. The sweep tracks the heart. Its 0.04115 rad variation against the runner is an intentional model distinction. The hand fits leave roughly 0.0005 clearance, so attachment remains kinematic.

At rest the white layer clears the spacer by 0.034 and the black dial by 0.010. Crystal-to-surround gaps are 0.0568 front and 0.1262 rear. Displacing either crystal sideways by 0.250 causes interference. The sweep clears the front by 0.8046 and the chronograph bridge clears the back by 0.234. These are distances between exported surfaces. They establish neither sealing nor actual retention.

## Minute pinion · 059

The model turns the hour wheel through the smaller steel pinion on the
compound minute wheel. The [rim survey](REVISION-9.md) counted the 36 teeth
on the large wheel. To test the pinion separately, use DTK 4 and 42
installed and DTK 43 loose. These are three views from one service.

The [offline count](evidence/minute_leaves.py) centers the annulus on the
post or opening. It compares the strongest angular repeat from 6 to 24
cycles without using the gear ratio or the model pitch. Each view gets
81 trials across three annuli, ±0.5 px center shifts on both axes and
±3.5% vertical scaling. The second signal favors the gray steel tips over
the yellow web by subtracting the absolute red–blue difference from blue.

| View   | Center, native px | Twelve strongest by mean RGB | Twelve strongest by steel contrast |
| ------ | ----------------- | ---------------------------: | ---------------------------------: |
| DTK 4  | 476.12, 265.63    |                        81/81 |                              81/81 |
| DTK 42 | 474.72, 262.59    |                        78/81 |                              81/81 |
| DTK 43 | 139.76, 204.67    |                         4/81 |                              80/81 |

The loose wheel favors eleven by intensity in 77 of 81 trials. The shadow
under the pinion is also visible between the tips. These trials measure
sensitivity to how we read the same pixels. The two mounted views support
keeping twelve leaves on 059. This does not independently count the
partly hidden leaves on 058, resolve the seat depth or establish the
working profile.

For comparison the script intersects the exported 059 flanks with three
circles at each of three heights. Each slice has 24 crossings in two
sets at 30° pitch. Run from the repository root with the assembly
environment and Pillow. Omit the photo option for just the GLB check.

```sh
python scripts/moonwatch/evidence/minute_leaves.py --photos /path/to/extracted-images
```
