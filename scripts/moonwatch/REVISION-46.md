# The bridge above the barrel and seven dial screws

## Which photograph matches the exposed train?

[DTK’s 3861 service](https://ameblo.jp/t-watch-blog/entry-12959707282.html) shows the [exposed movement in 23](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/7f/30/j/o1080086415760513412.jpg). The balance, seconds runner and upper controls are off. The five-spoke drive, lower bridges and friction spring remain. Shots 25 and 28 progressively uncover the train bridge. In 29 the watchmaker has set it on the bench with three screws and a cylinder. Photograph numbers follow the zero-based source manifest in evidence/verified-sources.json.

The upper edge of the old model left a strip of teeth visible. I checked the owner of the exposed triangles in the GLB. They belong to the barrel. The bridge now continues around the top of the blank while retaining the stem notch. The diameter, cut depths and stem recess remain reconstructed.

## Different cameras give different answers

A five-point affine camera fitted near the centre compressed the perimeter. The revised fit assumes a planar circular rim centred on the bushing. It samples the outer silhouette at one-degree intervals and omits angles 237° through 279° above the barrel. It fits an ellipse to the remaining edge, rejects outliers such as the stem, and maps the ellipse to a circle while returning the bushing to its centre. Five train axes set the orientation and scale. The radius of the model is never supplied to the camera fit.

The median absolute errors across the 43 omitted rays fell from 1.201 to 0.184 in 23, 1.080 to 0.067 in 25, 1.072 to 0.056 in 28 and 1.266 to 0.259 in 29. These are model units. All 60 combinations of photo, brightness threshold and bushing offset improved. These are sensitivity trials on four photographs of one movement. The detached edge shares the same design evidence. It cannot provide an independent manufacturing tolerance.

With the rim camera, overlap of the filled outlines rose from 91.95% to 94.66% mounted and from 89.84% to 94.62% detached with removable hardware excluded. Under the original affine camera the mounted score fell from 97.62% to 92.99%. Both results remain in the review. Interior cuts and screw sizes need separate checks.

At the upper rim the full tooth tip circle reaches a radius of at least 12.4 along 348 sampled directions. The previous edge fell short along all 348. The new edge extends at least 0.279 model units beyond the teeth and covers the outer 0.45 at each sample. The clearance is a radial projection. Physical running height needs the separate contact and assembly checks.

On DTK 23 the intermediate bridge screw misses by 31.24 pixels in the rim camera. Fitting to the other sixteen points gives 6.47 pixels. The centre bushing has zero residual by construction. The three visible jewels along the lower curve, slot lips, centre bearing panel and finish are still under review. A plane cannot resolve the height of a raised post or the shape of a concealed shoulder.

## What the loose parts establish

The three fasteners removed with the dial support in 1, the two beside the hour bridge in 38 and the two beside the setting spring in 41 all have threaded stems. The previous export represented five with caps alone and two with short pilots. Their front surfaces now have cut slots. Recessed seats connect to hollow fixed supports and the plate has blind screw holes. The shafts leave with their respective plates. The adjacent raised rim at the outer hour bridge foot is relieved where it crossed the new thread.

All seven shanks, seats and sockets use the same solids in the assembled, separated and detail views. The assembled height, pitch, bore, runout and counterbore depths are estimates. No internal thread contact or screw tightening simulation is claimed. The model leaves clearance for the exploded view.

The width comparison uses a hand-picked axis from the head to the tip, connected foreground pixels at three thresholds and one scale for both axes. The graph plots the transverse width at each station along the shaft. It compares each candidate stack with the photograph at inclinations from 0° to 60° in 5° steps. Both the side-on and the best overlap are saved. Tilt can make a short head look longer. Slots, surface finish, absolute diameter and the assignment of a screw to a particular hole are outside this score.

For the seven dial screws there are 51 comparisons across the three thresholds and all candidate holes within each set. The median best overlap rose from 57.65% to 90.65%. The three loose bridge screws in 29 have plausible candidates. The hammer spring and engraved bridge in 10 and 16 still show a substantial length deficit. The small cock screw is still in place in 20, so the loose shoulder screw is tested against the yoke retainer.

The right-side blade and large screw in 1 disappear between 0 and 2. The left-side lock spring is still present in 2 and removed in 3. Treating both blades as the same part was incorrect. The fastening in 1, the two loose fittings in 30, the blade, the cylinder in 29 and the jewel in 44 still lack a secure model pairing. Of 87 loose records, 57 have earlier profile comparisons and 24 have new candidate comparisons. These counts track how many parts were compared. Individual identities remain open.

## Replay

From the repository root use the matching Node and Yarn versions. Run the following with DTK pointing to the directory of verified source photographs and KIT pointing to the review directory. The Python environment needs the packages used by the existing geometry checks. The two review scripts use the saved trace coordinates in the kit.

```sh
yarn moonwatch:build
node scripts/moonwatch/verify.mjs
python3 scripts/moonwatch/evidence/barrel_edge.py "$DTK" rays.csv > edge.csv
python3 scripts/moonwatch/evidence/loose_screws.py "$DTK" public/assets/moonwatch/movement.glb profiles.json > screws.csv
python3 "$KIT/tools/bridge-audit.py" --perspective "$DTK"
python3 "$KIT/tools/bridge-audit.py" --perspective "$DTK" --detached wide --service
python3 "$KIT/tools/register-rim.py" "$DTK" > points.csv
node "$KIT/tools/visible-dial.mjs" > visible.csv
```

Nine of the legacy nearest vertices on the three plates now fall behind a surface of their own group. The visible-dial check separately searches for vertices exposed on all five local rays. It cannot prove that the photographed point was visible through the rest of the assembly. Keep the source pick and both measurements. The 39-view replay tests the repeatability of the export. The comparison to revision 45 changed 11 images and nine of 288 marks. No sampled pose changed.
