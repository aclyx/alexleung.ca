# The two tubes under the main hands

The [loose parts from the 3861 service](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/f3/ad/j/o1080060715760513231.jpg) show a dark stepped cannon pinion and a gold hour wheel with a flared pipe. Use the 1080 px source. Read across each part separately. A scale shared by the two objects would be unreliable in a montage.

| Feature                         | Approximate pixels | Fraction | v17   | v18   |
| ------------------------------- | ------------------ | -------- | ----- | ----- |
| Cannon end over tooth diameter  | 88 / 181           | 0.486    | 0.233 | 0.483 |
| Hour collar over tooth diameter | 171 / 500          | 0.342    | 0.171 | 0.342 |

These are projected ratios. The first diameter is read vertically across the end at the left of the photograph. The other is read horizontally across the rolled rim above the hour wheel. The model ratios come from the actual exported rings. Allow six pixels on either span for the visible bevel and edge selection. Perspective, true depth, the intermediate bands and concealed wall thickness remain open.

Compare the [hour wheel installed](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/e3/6c/j/o1080086415760513225.jpg), [cannon exposed](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/c1/de/j/o1080086415760513229.jpg) and [shaft left behind](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/98/20/j/o1080086415760513232.jpg). The photographs share a service. Keep the installed diameters as checks separate from the loose-part fit. Do not use the dial counters or the apparent diameters of the hand hubs as proxies for the pipes.

## Path through the center

From the center out, the chronograph staff passes inside the center arbor. The cannon pinion fits over that arbor and carries the minute hand. The compound wheel turns the hour wheel around the cannon. The outer gold pipe carries the hour hand. Pulling the crown stops the regulator. Turning it then drives the cannon through the setting train, with relative rotation at the friction fit. The model computes this motion kinematically. It does not solve for friction torque.

The outer pipe turns around the two raised bands on the cannon. The dial support, white layer and black layer clear the flared end during installation. The hour hand clears the projecting cannon and the minute hand clears the sweep staff. The external teeth, blade outlines, timing ratios and inner friction surface stay unchanged.

## Validation

Run `node scripts/moonwatch/build.mjs` and `node scripts/moonwatch/verify.mjs`. The latter measures both proportions in the GLB and checks 180 directions at each of six insertion radii. The existing checks measure the friction fit at three heights. Use the solids, assembly, all-pair, gear, winding and opening checks in the evidence folder as additional tests. The insertion rays test the pass-through envelopes. They cannot prove a press fit or establish assembly forces. Preserve the previous center sections and check the actual vertices through a full turn.
