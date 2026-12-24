# The dial support and the winding stem

## A covered jewel and two unsupported screws

Compare the upper arc and the lower edge of the window in the [exposed 3861](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/bd/8c/j/o1080086415760513221.jpg) and [the service film](https://www.youtube.com/watch?v=gJDGvSYPijA&t=7s). They are two presentations of one repair. We aligned the plate using its three screw centers and the center pipe. Adding the recorder center as a fifth control tests how much that choice matters.

The upper arc was too deep. The previous cutout also covered the fork jewel and left open sectors beneath two screw heads. We lowered the outside edge, opened the window and curved it around the neighboring screw. The rim discrepancy over ten chosen points fell from 43.02 to 4.06 pixels RMS. On the six points along the lip it fell from 24.83 to 1.61. With the additional control the results were 4.22 and 1.62 pixels. These points guided construction. A fresh independent view would be a stronger test.

At seven seconds, the two original errors of 26.38 and 20.02 pixels fell to 4.38 and 2.46. A third pick got 0.06 pixels worse. The fork and balance jewels clear the window at their outer radii. The escape jewel clears at 80% of its radius. At the rim, the screw seat still masks 53 of 360 rays. The inner edge near that screw is an estimate that preserves material under the head.

## Following the stem into the crown

In the previous model the stem followed the same rotation as the crown but ended 0.002 model units short. The revised stem extends into a socket by 0.510, with a narrower journal inside the winding mechanism. Across three service views and three thresholds, the exposed radius estimates range from 0.413 to 0.457. We used 0.435 where the old shaft measured 0.316. The shaft and crown share a rotation and displacement. The buried joint uses two concentric envelopes. We have no measurement of its actual thread, preload or driving torque.

## Which part is still there?

At [4:31](https://www.youtube.com/watch?v=gJDGvSYPijA&t=271s) and [4:51](https://www.youtube.com/watch?v=gJDGvSYPijA&t=291s) the visible target is consistent with the opening in the plate after the barrel has been removed. Projecting the center of that opening instead of the arbor brings the mark closer in 13 of 14 registrations. The original two observations stay in the register. At [4:32](https://www.youtube.com/watch?v=gJDGvSYPijA&t=272s) the slide mark ranges from 1.52 to 9.11 pixels under six alternate camera fits, compared with 20.86 under the original fit. The slide did not move. There is still no direct measurement of the contact under the cover during a press.

## Repeat the checks

Run from the project root. The [movement guide](README.md) covers dependencies. Give the width script the original service photographs 31.jpg, 34.jpg and 36.jpg with the verified source manifest from the review kit. Use [revision 25](REVISION-25.md) to check the upper guide and hammer alongside this change.

```sh
yarn moonwatch:build
node scripts/moonwatch/verify.mjs
python3 scripts/moonwatch/evidence/stem_widths.py /path/to/photos /path/to/verified-sources.json
python3 scripts/moonwatch/evidence/crown_socket.py
python3 scripts/moonwatch/evidence/dial_transfer.py
python3 scripts/moonwatch/evidence/operating_guides.py
python3 scripts/moonwatch/evidence/assembly.py
python3 scripts/moonwatch/evidence/all_pairs.py
python3 scripts/moonwatch/evidence/gears.py
```

The geometry check samples the support itself with 3,240 screw-seat rays and 2,160 window rays. The socket check measures the exported surfaces and compares crown and stem poses at all 360 control samples. It does not model thread flanks. For screen comparisons keep the original 288 observations separate from all alternate interpretations and fitted contours.
