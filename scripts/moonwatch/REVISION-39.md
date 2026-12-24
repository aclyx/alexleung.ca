# Revision 39 · The bridge screws and the two faces of the plate

The 3861 service photographs support the arrangement of the bridges. They do not establish every outline, height or seat. A missing connection in the old export was visible only in section. The intermediate screw shank ended at 1.550 and its cap assembly began at 2.389, with bridge material between them. The revised screw passes through a stepped bore and rests on a shoulder at 2.306. The shank now spans 0.472 to 2.322. The head still reaches 2.574. All dimensions below are model millimetres.

## What the photographs show

DTK numbers refer to the order of the [photographs in this service](https://ameblo.jp/t-watch-blog/entry-12959707282.html). The [DTK video](https://www.youtube.com/watch?v=gJDGvSYPijA&t=152s) and photographs document the same dismantling. The [second service](https://www.bilibili.com/video/BV1dUZ4B2EYr/?t=340) is independent. Adjacent frames share a camera and subject.

- [23](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/7f/30/j/o1080086415760513412.jpg) shows the smaller striped bridge installed below the drive wheel. Its screw is near (426,751). Both screws of the curved bridge are still in place. The hole directly above the first screw is the empty carrier pivot.
- [25](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/ff/39/j/o1080086415760513421.jpg) shows the intermediate pinion and the exposed plate. [28](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/69/80/j/o1080086415760513429.jpg) shows the lower jewel after the wheel is out. The marks at (417,753) and (426,757) are openings. They cannot measure an installed head.
- [24](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/b2/7c/j/o1080060715760513417.jpg) shows the curved bridge, the two jewels, openings and two short screws. The independent service shows the train [before](https://www.bilibili.com/video/BV1dUZ4B2EYr/?t=344) and [after](https://www.bilibili.com/video/BV1dUZ4B2EYr/?t=354) the bridge is fitted. The loose screws cannot be individually assigned to the two holes.
- The forked friction spring lies at different angles in [21](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/41/94/j/o1080086415760513406.jpg), 23, 28 and [29](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/86/27/j/o1080060715760513821.jpg). In the second service at 5:40 the fork points to within about 1.5 degrees of the central bearing in projection. Keep this orientation in the working model. The views with the runner removed cannot establish running preload, the contact diameter or vertical travel.

## Which changes have support

Fit DTK 23 to 28 with eleven train features, excluding the three fixings and intermediate bearings. The installed head is 10.20 pixels from the empty hole in projection. The same empty hole in 25 and 28 differs by 2.75 pixels. The projected offset between the upper and lower intermediate jewels is (−11.52,−20.94). Scaling it by (2.574 − 1.415) / (2.508 + 0.595) leaves 3.43 pixels at the screw. This calculation assumes parallel axes, a locally constant projection and the model’s own heights. It increases the error on the outer screw from 2.05 to 3.02 pixels. The wider 19-point fit gives 11.17 and 2.13 pixels at the intermediate screw. Tilted-camera trials give larger errors, including 18.84 pixels for seven controls. These are diagnostics. They cannot justify moving the three axes.

On the pivot opening, sample the mean absolute intensity change across 192 radial lines using a 0.9-pixel Gaussian blur and an interval of 0.05 model mm. DTK 21 and 23 and frames 344–354 give apparent radii of 0.365–0.415 at approximate scales of 32–42 pixels per model mm. The ratio to the adjacent outer screw surround is 0.387–0.426. The old 0.254 opening is too small. The new lip has a radius of 0.388. The effective minimum at the bevel is about 0.382. The 0.338 stem and the profile at depth are inferred. The identity of the loose dark screw in DTK 20 remains open.

Sample the width of the left screw in 24 perpendicular to its axis. Thresholds 132, 171 and 200 retain four crests. At 171 their positions are 28.8, 42.4, 56.2 and 67.8 pixels. The mean spacing is 13 pixels and the projected head width is 112.16 pixels. Scaling to a 1.532 model head gives 0.178. The model uses three helical turns at pitch 0.18 on each small shank. The other screw is foreshortened. Three visible intervals give no guarantee of the full turn count or thread standard. The plate openings are smooth clearances. The model does not simulate female threads, clamping, unscrewing or material deformation.

## Differences on the loose curved bridge

Use the two jewel centres and two outer circular surrounds in DTK 24 as controls. A least-squares affine fit to the model has 5.11 pixels of RMS error. Its principal image scales are 76.55 and 65.86 pixels per model mm. For an orthographic camera the short direction also receives a contribution from height. Test both signs and the flat projection. The reported sign displaces lower surfaces toward the bottom of the image, consistent with the photographed walls.

Exclude both screw meshes and project the remaining triangles. Compare the largest connected body, its filled outside silhouette and the six connected bright areas in the original JPEG at intensity thresholds 198, 213 and 225. The first export with 0.395 clearance radii had screw openings of 57 × 47 pixels. DTK 24 gives 81 × 59 and 83 × 71 at 213. A common model radius of 0.55 follows from the two widths, the major scale and the projection through the lower step. The bores in the receiving plate remain at 0.366. Check head support at 0.65 radius, and the base at 0.63. Those circles lie on the remaining annular lands. The revised openings project to 81 × 68 and 80 × 67. Aperture overlap rises from 56.5% and 47.5% to 80.2% and 86.3%. Both screw surrounds helped set the fit, so use this comparison primarily for size.

The outside silhouette fills 88.8% of the union with the original. The projected large hole is 63 × 55 against 53 × 36. The smaller one is 46 × 39 against 40 × 28. The slot is 54 × 71 against 42 × 59. The far end opening is 62 × 54 against 54 × 37, with a 16.8-pixel centre offset. The installed view at 5:54 has different lighting and foreshortening. Compare the inside walls and top edges separately. Shrinking every opening to the bright region in this single view could introduce new errors in the mounted view.

## Check the opposite face before opening the plate

Compare [34](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/29/13/j/o1080086415760513633.jpg), [36](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/41/6f/j/o1080086415760513635.jpg) and [46](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/7e/e7/j/o1080086415760513650.jpg) to [45](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/6f/47/j/o1080086415760513649.jpg). Map the opposite face with an unconstrained projective fit. Exclude all six screw axes. The first trial using 18 marks mixed up small openings and stops on the lower edge. Discard those six controls. Seven bearings alone and twelve correctly paired landmarks describe the centre and left side, but leave the area near the stem outside the controls.

The twelve-point fit misses the proposed counter opening by 33.2–41.8 pixels. Adding eight features near the stem reduces the miss to 4.0–7.4 pixels. A separate local fit to only the eight right-side features gives 3.5–6.8. The wider twenty-point fit gives residuals of 0.47–7.37 pixels across all eighteen held-out observations, with control RMS of 4.37–5.81 pixels. The new landmarks were selected after inspecting the outlier, so this is a sensitivity study on one service. The opening also appears bright in 46. All six passages now extend through the three layers of the model plate. The exact depths of their steps, chamfers and threads are unmeasured.

## Reproduction and limits

Run from the root of the matching checkout after installing the project dependencies and the Python packages used by the movement evidence scripts. The support measurements use NumPy, SciPy and Pillow.

    python scripts/moonwatch/evidence/support_service.py DTK_IMAGES SERVICE_FRAMES OUTPUT
    yarn moonwatch:build
    node scripts/moonwatch/verify.mjs
    python scripts/moonwatch/evidence/well_supports.py
    python scripts/moonwatch/evidence/all_pairs.py
    python scripts/moonwatch/evidence/assembly.py
    python scripts/moonwatch/evidence/axial_stack.py

Use the numbered DTK JPEGs at their native sizes. Use 898 × 505 PNGs named frame-340.png and frame-344.png through frame-354.png at two-second intervals. Compare the input hashes and raw tables with the revision 39 review kit. It also includes the two earlier registration trials. In tilt-trials.txt each data row gives the control count, camera model, control RMS, head distance, horizontal and vertical errors, projection of a unit in depth and apparent head coordinates.

The check of 17 plate openings uses 816 rays from the two faces. The pivot checks cover 120 directions and the screw checks sample the walls, clearance, seats and pitch on the exported surfaces. The golden comparison uses 39 rendered states, 288 measurements and separate exposure tests. The legacy nearest-vertex score at (322,307) at 152 seconds increased from 0.28 to 0.51 pixels. Both vertices are behind the polished head. A depth check across all 154 feature marks finds 14 occluded within the group, nine edge cases and 131 that reach the group surface. Other assemblies, camera error, ambiguous identities and outlines remain separate checks. The 89 pivot and 45 radius measurements were outside that visibility test.

The new sections verify connectivity of the illustrated fasteners and clear paths for an axial lift. They provide no new evidence for physical heights in the real calibre. The curved windows, countersink dimensions, graining boundaries, runner contact and actual clamping faces still need direct evidence.
