# What changes when the chronograph comes off?

Compare the right side in DTK [18](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/36/bd/j/o1080086415760513397.jpg), [21](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/41/94/j/o1080086415760513406.jpg), [23](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/7f/30/j/o1080086415760513412.jpg) and [28](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/69/80/j/o1080086415760513429.jpg). The exposed metal continues past the screw and up beside the four holes. The assembled stack had led us to draw extra stepped outlines on that face. The same surface continues in [29](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/86/27/j/o1080060715760513821.jpg) with the bridge removed. Revision 48 removes those raised shapes, keeps the socket and gives the round insert a seat in its own bore. The loose plug in 29 may be that insert. Its identity and underside remain uncertain.

## Measured edges

The dark screw rims at upper left and right span 48 and 51 pixels in image 23. The previous render gave 42 and 46. The revised render gives 47.5 and 51. The plate recesses follow the heads. With the same camera, the two model radii fall inside the measured intervals for 23, 25 and 28. The drive-side head stays as drawn. The dark band combines the edge of the screw, its recess and shadow. Width measurements cannot distinguish all three.

The upper-left screw centre still misses by 26.03 pixels in the rim camera. The right screw misses by 7.53. The intermediate support screw and both pallet bridge screws still have wider rims in the model. The brake post, leaf screw and lower balance bearing lack comparable boundaries. The camera, traced edges and fitting residuals are retained with the review. A visual fit of a head does not measure thread pitch or seating depth.

On [the underside](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/19/5f/j/o1080060715760513824.jpg) I traced the outer step by the barrel arbor, the fourth-wheel shelf and the two bearing seats. At 23 of 25 marked positions a ray across the exported edge reaches both levels. The median absolute radial error is 1.63 pixels and the maximum is 5.85. At (619,156) and (638,256) the scan cannot resolve both lands. The 17 centre and third-wheel edge samples from [revision 47](REVISION-47.md) still pass. The 0.096 and 0.143 depth offsets are model dimensions. Additional machining around the screw seats and return spring remains unresolved.

## Crown wheel

An earlier frequency scan favoured 44 teeth with some camera models. This time the camera can be constrained by the inner disc, separately from the teeth. The continuous sector has 32 detected gaps. Fit 28 and predict four. With this camera fixed, the 42-tooth fit misses by 0.91 pixels RMS at a 79-pixel radius, compared with 5.37 for 41 and 7.92 for 44. The code repeats the fit with four centres, three radial bands and three blur values. It logs the trial without 32 detections. All 35 usable trials favour 42 with the camera fixed. With a flexible centre and ellipse, 23 favour 41 and 12 favour 42. The opposite sector has occlusions. A nearest-gap test there sometimes favours 45. These trials reuse one photograph. They cannot prove an exact count.

The four hole centres in 28 put the midpoint at (−7.7504, 0.0194). The axial model keeps (−7.75, 0). The underside midpoint in 30 still misses by 12–13 pixels. The mounting of the disc, sleeve assignment and exact depths need a second underside view. A darker finish separates the ring from the bridge. It is a lighting estimate.

Changing the provisional count changes the two pitch radii, winding pinion position, ratchet phase and click contact. The model advances the 42-tooth wheel one third of a turn per stem turn and the 56-tooth ratchet one quarter. The click nose rotates by the change in ratchet phase. Each of the 56 positions has a wind and reverse contact check. The two pinion marks improve by 1.31 and 0.90 pixels. The ratchet radius error at [3:39](https://www.youtube.com/watch?v=gJDGvSYPijA&t=219s) increases from 2.31 to 3.96 pixels. At [2:56](https://www.youtube.com/watch?v=gJDGvSYPijA&t=176s) the bridge mark improves by 0.98 pixels. These video frames and the photographs come from the same service.

## Repeat the comparison

Start in the matching checkout with the dependencies described in the evidence directory. DTK is the verified service-photo directory. KIT is the revision 48 review folder. Use an empty OUT directory.

```sh
node scripts/moonwatch/build.mjs
node scripts/moonwatch/verify.mjs
python3 scripts/moonwatch/evidence/bridge_under.py "$DTK" "$SERVICE/frame-340.png" "$OUT"
python3 scripts/moonwatch/evidence/bridge_steps.py "$DTK" "$OUT"
python3 scripts/moonwatch/evidence/crown_arc.py "$DTK" "$OUT"
python3 scripts/moonwatch/evidence/gears.py
python3 scripts/moonwatch/evidence/click.py
python3 scripts/moonwatch/evidence/assembly.py
python3 scripts/moonwatch/evidence/axial_stack.py
node "$KIT/tools/mainplate.cjs" "$OUT/plates"
python3 "$KIT/tools/train-widths.py" "$DTK"
python3 "$KIT/tools/train-rims.py" "$DTK"
python3 "$KIT/tools/winding-poses.py"
node "$KIT/tools/check-candidate.cjs" "$OUT/replay" --renders
```

Compare fresh plates with the archived camera files before using the width tools, which read the kit's stored renders. Review the changes against the preceding version separately from the identical-input replay. The 2,554 changed motion samples belong to the crown wheel, click, return spring and click contact table. The six displayed hand rotations are unchanged. A passing replay establishes reproducibility of the model. Manufacturer dimensions, invisible interfaces and physical tolerances require independent evidence.
