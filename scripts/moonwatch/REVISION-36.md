# Revision 36 · Train bridge screws and openings

The original exposed view was a reconstruction. [DTK image 23](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/7f/30/j/o1080086415760513412.jpg) shows the equivalent stage of a real 3861. The drive, intermediate support and curved pallet bridge remain. The comparison has a different wheel angle and spring position. Use [28](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/69/80/j/o1080086415760513429.jpg) for the unobstructed top and [29](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/86/27/j/o1080060715760513821.jpg) for the detached bridge.

## What changed in the export

The three perimeter heads previously ended at the bridge. Each now has a shoulder, shank and helical thread. A wider recess takes the head. A narrower hole passes the shank through the bridge to a support on the plate. The heads use the orientation visible in image 28. Slot angles change when a watchmaker tightens the screws.

The mainplate openings remain smooth. There is no simulated tap, screw torque or unscrewing. In the normal exploded view the fasteners travel with the bridge. The inspection images separate them to show the seats. The seam around the three central bearings is a display split. The service photographs show one broad bridge.

The unloaded assembly passed a visual check before the first motion test found interference. The plate crossed the click spring in 21 winding samples and the balance stop in 94 crown samples. Reducing one support and cutting a flat on another cleared both paths. The final sweep checked 5,050 group pairs over 692 mechanism states and 360 control samples. The plate and bridge meet at model height 1.046. The shared plane generated 9,507 triangle contacts. The collector has room for 16,384 contacts. The plane tolerance is unchanged.

## Three installed heads and three loose screws

The dark boundaries in 23 and 28 give radii of 0.780–0.785 at the rim, 0.835–0.839 by the counter and 0.890–0.896 by the drive in model units. The dark band includes some of the seat. The modeled head radii are 0.746, 0.790 and 0.821. The order of the loose screws in 29 cannot establish which screw came from which hole.

At a gray threshold of 185 the three transverse head widths in 29 are 45.0, 45.25 and 47.125 pixels. The corresponding 90th percentile shank widths are 25.125, 26.75 and 26.5 pixels. Sampling 21 strips along each shank gives a repeat distance of 6.69, 6.82 and 6.87 pixels. The ratios support an approximate pitch of 0.24 relative to a head diameter of 1.58. The seven-turn display thread, runout, handedness, cap thickness, support heights and thread depth are reconstructions. The oblique view does not establish a factory thread specification.

## Independent service and camera sensitivity

[DTK service photos](https://ameblo.jp/t-watch-blog/entry-12959707282.html) and [DTK footage](https://www.youtube.com/watch?v=gJDGvSYPijA&t=176s) count as one service. The [second teardown at 2:21](https://www.bilibili.com/video/BV1dUZ4B2EYr/?t=141) and [2:22](https://www.bilibili.com/video/BV1dUZ4B2EYr/?t=142) shows the mounted screws. [5:40](https://www.bilibili.com/video/BV1dUZ4B2EYr/?t=340) shows only the counter corner. The adjacent frames are repeated observations of the same second movement.

The working plane uses five train axes in 28. Twelve marks on the bridge locate that plane in each other view, ten in the cropped corner. All three screws are excluded from those controls. The centers informed the revision. This measures fit to the available evidence, so further validation needs an independent image. A two-pixel reading band flags residuals for review. It is a working estimate of picking precision.

The second service gives errors of 1.00, 0.49 and 1.26 pixels at 2:21 and 1.03, 0.46 and 0.89 at 2:22. At 5:40 the counter screw is 3.69 pixels away. The drive screw still misses by 4.50–5.20 pixels in the three mounted DTK views. The rim fit worsens in 25 and 29. The five-axis similarity fit to 23 on the entire 880-pixel canvas still shows an appreciable offset. The legacy nearest-vertex reading at 176 seconds (458, 181) worsens from 1.46 to 5.96 pixels. Its target in 25 is (839, 332), close to a screw centered around (844, 338). Keep the old target and compare both measures.

The seven small bores have 80 sampled wall angles each. Project each marked point into the mesh with its own mark removed from the fit. All 46 visible picks fall inside the modeled openings. This includes the construction view. The earlier five-axis and wider fits miss several marks. Drill F in 29 is 0.120 model units from the center with this local fit, inside a radius of 0.279. The strongest visible edges at A and C vary substantially between views. The margin scan includes reflections and bevels. Neither a clear ray nor an edge fit determines the bore diameter or internal finish.

Plate images 31 and 46 have three candidate openings that correspond within 2.34–3.42 pixels using 26 other landmarks. That supports their identity across photographs of the plate. The seats, the concealed threads and the function of the separate cylinder in 29 remain open.

## Reproduce the measurements

Run from the checkout root with NumPy, SciPy, Pillow and trimesh. The first three commands use the [saved coordinates](evidence/bridge-service.csv) and the export. The optional image commands verify the [source hashes](evidence/bridge-source-hashes.csv). Use 23.jpg, 25.jpg, 28.jpg and 29.jpg from DTK. The wheel check uses a separate frame-140.png at 898 × 505. Frame hashes refer to the player captures. A later encode may differ.

```sh
python scripts/moonwatch/evidence/bridge_service.py
python scripts/moonwatch/evidence/bridge_bores.py
python scripts/moonwatch/evidence/plate_candidates.py
python scripts/moonwatch/evidence/bridge_photos.py IMAGES heads
python scripts/moonwatch/evidence/bridge_photos.py IMAGES loose
python scripts/moonwatch/evidence/bridge_margins.py IMAGES
python scripts/moonwatch/evidence/bridge_photos.py FRAMES wheels
```

In the first report the model column refers to the three GLB screw axes. The other projected points compare photographs. At 2:20 the estimated drive and coupling centers are 198.5–200.3 pixels apart across four color thresholds. With an 80/60 pitch model and the current addendum, the predicted drive tip error spans −2.19% to +0.80% and the coupling error spans +0.40% to +3.54%. The result depends on which part of the rim catches light. Keep the [earlier rim survey](REVISION-35.md) alongside it. No gear dimensions changed in this revision.

## Curved bridge and small support in the second service

[DTK image 24](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/b2/7c/j/o1080060715760513417.jpg) supplied the shape of the curved bridge in an earlier revision. The [second service at 5:54](https://www.bilibili.com/video/BV1dUZ4B2EYr/?t=354) provides a check of that shape in place. The observed screws, escape jewel and fork jewel control a local affine camera. Their root mean square residual is 2.49 pixels. They cannot independently validate the camera. The two circular ports and slot center are separate checks. They differ by 2.50, 2.03 and 3.29 pixels. The aperture near the top is covered.

Rasterize the exported escapement bridge and its fittings at four samples per pixel in each direction. The 47 initial hand picks give a median edge distance of 3.47 pixels and a maximum of 11.79. Sample along the local normal within eight pixels of each pick. The contrast test requires a rise of at least 90 gray levels over three pixels. Of the 47 searches, 42 meet that threshold. Their median is 1.45 pixels, the 95th percentile is 4.43 and the largest is 6.86 near the outer screw. Picks 30–32, 35 and 47 remain ambiguous. The rejected set includes the largest manual error. This score covers only the visible arc.

The model projects the two screw heads at 59.9 × 56.6 and 59.2 × 56.0 pixels. The apparent boundaries are about 62 × 56 and 61 × 60. These estimates include uncertain bevels. Width and height rows in the report use the two coordinate columns for those dimensions. Differences near the camera residual alone do not justify changing a radius.

At [5:44](https://www.bilibili.com/video/BV1dUZ4B2EYr/?t=344) and [5:46](https://www.bilibili.com/video/BV1dUZ4B2EYr/?t=346) the arch is absent. Fit the balance bearing and six plate holes to 5:54, withholding both screw seats. The empty centers fall within 0.97–5.84 pixels of the installed screws. This supports their identity. It does not establish the shank depth.

At [2:23](https://www.bilibili.com/video/BV1dUZ4B2EYr/?t=143) through 2:25 the small support fixing candidate misses by 18.5–21.2 pixels using six train axes and 5.0–7.5 pixels using four nearby axes. The four-point fit worsens the inner arch seat. The crown-side center and the wheel tips are at different heights from the support. In 5:54 the drive center misses by 19.02 pixels under the local arch fit. Leave the small support and wheel alignment under review. Record the original camera and local fit together.

Run `python scripts/moonwatch/evidence/arch_service.py` for the center, width and manual edge checks. Append a directory containing the original frame-354.png and a new CSV path to reproduce the edge search. Inputs are identified in the source hash table.
