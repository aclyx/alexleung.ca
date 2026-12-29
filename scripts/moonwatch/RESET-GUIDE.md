# 044–046 · Reset bolt and guide

DTK 14 and 15 show an exposed guide and a loose stepped pin candidate.
In the [3861 teardown](https://ameblo.jp/t-watch-blog/entry-12959707282.html)
the loose view is uncalibrated. Register the end centers near (368,84)
and (680,188) on the 800 px image. On that 329 px axis the wide collar
spans roughly 62 px and centers at 137.5–142 px. Vary both endpoints by
2 px, the transverse origin by 1 px, gray cutoffs 100/135/170 and the
collar width criterion 40/42/44 px. At stations 55, 140 and 230, width
estimates are 19.6–23.8, 52.7–55.8 and 32.4–35.2 px.

The previous center was 95.4 px. Preserve the input and hammer pilot
diameters and the end planes. Model the thicker lower land through the
slot, widen the slot floor around it and seat the wire below the collar.
The opposite orientation would run into the bridge. The mouth, axes,
bolt path, stroke and hammer timing stay fixed. The moving leg follows
the new tangent. Its elevation, return depth, spring law and even the
identity of the loose pin are inferences. 046 represents the stationary
part of the bend. There is no extra slot liner.

Run `python scripts/moonwatch/evidence/reset_input.py` at the repository
root. It sections the exported slot and bolt, checks the moving contacts
at 501 positions, and tests a blocked bolt and a wire at the old height.
The wire in that check is the rigid bearing segment. The separate
`axial_stack.py` check includes the deforming root used by the viewer.
All numerical clearances are model millimeters.
