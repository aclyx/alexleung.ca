# Crown and hour reset · fourth reconstruction

## A shaft that stays keyed

In the previous export the stem turned with the sliding pinion through a common angle. At full pull the shaft stopped at x = −9.048. The nearest tooth began at −8.957, leaving 0.091 between the two. A surface collision test cannot detect a missing connection.

The loose parts in the [3861 service sequence](https://ameblo.jp/t-watch-blog/entry-12959707282.html) show a stepped stem with a long flat, a smaller end and two separate pinions. The [exposed yoke](https://www.youtube.com/watch?v=gJDGvSYPijA&t=292s) runs across the groove. These images support the arrangement. The internal square, its length, the hidden journal and the depth of engagement are reconstructed. Do not infer an exact bearing section, force or detent profile from this model.

The wound position puts the square flats between −9.629 and −7.181. The keyed sleeve spans −9.382 to −8.61812. At full pull, stem travel is 1.24 outward and pinion motion is 0.54 inward. The revised flats share 0.421 at the shortest position and 0.76388 at the longest. The winding pinion retains a circular bore. All lengths use the model scale in millimeters.

The new test reads four corners at each bevel shoulder from the actual mesh. Across the 360 control samples it checks axial overlap, clearance between the flats and the inability of the corners to pass at 45 degrees. The flat gap is 0.006. Actual torque, backlash, wear and friction remain unmeasured. Angular motion follows the shared clock. The model does not integrate forces.

## Two posts under the setting cover

Compare the [assembled plate](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/bd/8c/j/o1080086415760513221.jpg?caw=800), [uncovered motion work](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/78/83/j/o1080086415760513636.jpg?caw=800), [removed cover](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/30/67/j/o1080060715760513645.jpg?caw=800) and [two posts exposed](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/14/16/j/o1080086415760513646.jpg?caw=800). The dark blade and folded wire have separate axes. The [loose cylinder beside the rear bridge](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/86/27/j/o1080060715760513821.jpg?caw=800) is identified in the article as part of stem removal. Its resting seat needs a clearer view. The cylinder did not locate either pivot.

Fit the central plate opening and the setting axis. Keep the cover, spring and yoke out of the fit. In the four crops, the distance to the yoke pivot falls from 18.50 to 11.86, 23.47 to 4.49, 31.07 to 8.72 and 22.11 to 3.87 pixels. These crops depict the same service and informed the revision. Shifting one anchor coordinate by three pixels can move the result by roughly five. The old two-screw registration remains useful for the heads. Do not combine that calibration with this one as independent evidence.

The yoke now pivots at (−9.73, 6.19). The return wire pivots at (−8.32, 5.91). A rounded end tracks the follower by solving the triangle between the post, follower and toe. The assembled surfaces stay 0.0090 to 0.0123 apart through the sampled motion. The contact model is a rigid approximation of a flexing wire. Its shape under load and the exact interface behind the post are still estimates.

## A fold above the hour hammer

Compare the [installed slide](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/4a/0d/j/o1080086415760513641.jpg?caw=800) and the [loose parts](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/7b/a5/j/o1080060715760513642.jpg?caw=800). The revised upper surface follows the dark strap at [4:32](https://www.youtube.com/watch?v=gJDGvSYPijA&t=272s). The return folds toward the lower pusher. A lower flat takes up free travel before pushing the hook. The hammer lifts the lock and moves the hour heart to zero. The hidden fold depth and the order of contacts are estimates. This disassembly does not show a continuous operating cycle.

At rest the upper fold clears the hammer by 0.057 while the driving face is 0.578 from the heel. Separate the faces by their height range before comparing with the take-up calculation. The full object must stay clear too. All 3,819 samples still check the lock, slide, heart and two rear seats. Three corners at 272 seconds are within two pixels. The fourth may be a fold inside the silhouette. Two earlier marks are worse. Keep the conflict visible.

## Repeat

Use the project environment and dependency instructions in [revision 2](REVISION-2.md). Also run the [revision 3 checks](REVISION-3.md). Run the following from the project root. KIT points to the unpacked v4 review directory. The last three commands use its frozen crops and recorded pose. Regenerating the comparison script writes to the kit, so use a working copy.

```sh
python3 scripts/moonwatch/evidence/selector.py > selector.csv
python3 scripts/moonwatch/evidence/reset.py > reset.csv
python3 scripts/moonwatch/evidence/assembly.py > assembly.log
node "$KIT/tools/service.mjs" > service.csv
node "$KIT/tools/boundary.mjs" > boundary.csv
python3 "$KIT/tools/selector-view.py"
```

The outline test projects every triangle in each selected group onto the registered plane. It unions occupied cells and measures the closest transition to empty space, including openings. Compare 64 and 128 cells per model millimeter. The maximum difference was 0.072 image pixel. This tests grid sensitivity alone. A covered recess, a screw head or a change in finish can be far from that boundary. Preserve the original vertex metric for direct comparison and show both readings separately.
