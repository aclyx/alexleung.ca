# The centre bearing stays with the train bridge

[DTK 23](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/7f/30/j/o1080086415760513412.jpg) shows the movement with the balance removed and the five-spoke driving wheel still in place. This is the closest removal stage to the supplied screenshot. The [same service](https://ameblo.jp/t-watch-blog/entry-12959707282.html) shows the detached bridge [face up in 29](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/86/27/j/o1080060715760513821.jpg) and [turned over in 30](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/19/5f/j/o1080060715760513824.jpg). Both views show the rim, centre bushing and adjacent bearings on a single plate.

## What changed

The old exploded view lifted the bearing panel separately, leaving two reconstructed supports behind. Lifting that geometry together would have driven the lower floor through the centre wheel and balance. In a diagnostic sweep from 0.01 through 1.15 at intervals of 0.02 model units, the old floor intersected the centre wheel at 23 of 58 heights and the brass balance rim at 37. Those are simulated straight lifts. A watchmaker can remove the balance first.

The train bridge now moves as a unit. Its two exported mesh groups meet at a shared shoulder. The contact test checks all 66,058 touching triangle pairs at that plane. The exploded view puts the centre wheel between the balance and the bridge. The wheel clears the rim by 0.028 model units where the sampled tracks overlap. The central chronograph runner clears it by 0.818. This is a check on the export. No axial dimension here was taken from a service drawing.

## Measurements on the loose plate

I fitted an affine camera to the centre, third, fourth, barrel and transfer bearings in 30. When each point was omitted in turn the fit missed it by 1.44 to 7.39 pixels. The five points calibrate this photo. They cannot independently establish the five positions.

Nine points on the large recess gave radii from 4.30 to 4.41 model units. Eight on the third-wheel recess gave 1.46 to 1.66. The fitted radii are 4.37 and 1.54. The mean absolute differences between the mesh edge and these same picks are 0.028 and 0.050 respectively. The code checks the inside and outside of each cut, including the spring post interrupting one ray. The radii beyond the visible arcs, cut depths and relief at the balance remain estimates.

The [second service at 5:40](https://www.bilibili.com/video/BV1dUZ4B2EYr/?t=340) exposes the striped face and the short slot beneath the leaf. The dominant spacing of the curved grain is 3.01 to 3.09 model units across three brightness masks. The bridge uses 3.04 throughout. The lighting, stripe phase and machining depth remain approximate.

## Where the model still disagrees

The crown wheel is visible on the underside in 30. The two opposing pairs of holes give independent midpoint estimates of (330, 368.5) and (329, 368) pixels. The fitted bridge camera places the model axis at (342.15, 369.25). The 12.18 and 13.21 pixel discrepancies include unknown depth and perspective. A second view of the same face should show whether the axle or camera needs adjustment. Moving this shaft affects the input pinion, ratchet and minute recorder.

In 27 sensitivity trials on the visible arc, 15 favor 44 teeth, eight favor 42 and four favor 40 or 41. All eight votes for 42 come from a local ellipse fitted to the inner disc. The trial counts depend on the camera and are correlated. The ring remains provisional at 44. The underside lacks the full stepped seat around the barrel jewel and detail on the right shoulder. Both toothed rim contrast and the four-port sleeve need a closer reference.

The five-spoke drive in 23 measures 195 to 202 pixels across three color thresholds. The model projects to 198 pixels at the median angle. Its centre is 9.56 pixels away in the rim camera. The intermediate support screw is 31.24 pixels away with this projection and 6.47 in the other sixteen-point fit. Moving either part to erase a single projection error would also move its bearing and gear mesh.

## Validation and replay

From the project root, use the assembly dependencies described in the evidence directory and the verified original images.

```sh
node scripts/moonwatch/build.mjs
node scripts/moonwatch/verify.mjs
python3 scripts/moonwatch/evidence/bridge_under.py "$DTK" "$SERVICE/frame-340.png" "$OUT"
python3 scripts/moonwatch/evidence/balance_layers.py
python3 scripts/moonwatch/evidence/axial_stack.py
python3 scripts/moonwatch/evidence/assembly.py
python3 "$KIT/tools/train-projection.py" public/assets/moonwatch/movement.glb
```

In the [first service at 2:56](https://www.youtube.com/watch?v=gJDGvSYPijA&t=176s) the legacy measurement at (308, 240) looked only for vertices of the lower mesh. Removing the floor changed this score from 3.74 to 54.35 pixels. The projected boundary of the entire bridge moved from 1.86 to 3.75 pixels from the mark. At (360, 266), the corresponding boundary distances are 4.70 and 4.55. Both versions of the measurement remain in the review. The first point got worse. Interior marks cannot all be treated as outline points.

The 46-layer back view has 5,152 moving pairs per state. Three pairs now stay together because the two post seats and the broad plate travel with the bearing surface. The full set of 101 physical groups remains represented. Compare the motion and depth exports across all 22 sampled states. The 319 standard configurations and eight additional studies give 7,194 projections. A reproducible render is a regression reference. Visible identity, exact shape, hidden dimensions and mechanical operation require separate evidence.
