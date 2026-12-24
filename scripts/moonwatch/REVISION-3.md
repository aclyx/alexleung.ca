# Calibre 3861 · third reconstruction

## What changed

The stand-alone player and Next.js build share the same movement. Earlier timing equations, assumptions and replay commands are in [revision 2](REVISION-2.md). This revision changes the supported geometry and how the mainspring is constructed. No center was moved to fit a single shot. Measurements below are in model millimeters unless marked as image pixels.

### The coupling carrier and operating lever

[The loose carrier](https://www.youtube.com/watch?v=gJDGvSYPijA&t=144s) identifies the split end. The [upright caseback](https://github.com/nmkr321/watchwireco/blob/af83392462460f79659637b1e5cdc50e8784a26b/watch-wire-engine/library/img/speedmaster-310/06.png) shows a narrow dark surround and recessed slot. In the model a cylindrical shoulder now extends through the working height of the split eye. The stationary cap stays below the moving face. The head has no modeled threads. Neither its depth nor its eccentricity can be measured from that photograph.

The previous head had 0.00595 to 0.12899 radial clearance through the working band. The revised surfaces give a lower bound of 0.01099 in 183 sections between z = 2.175 and 2.357. Measure the closest chord of the bore against the outermost point of the collar. This bound applies at any relative angle at those heights. Separately rotate the complete carrier from rest through 1.15267 degrees in 400 equal intervals and measure against the whole bridge. The minimum sampled clearance is 0.01099. The 2.1 degree reading in the [operating sequence](https://www.youtube.com/watch?v=j0BzS9nggaw&t=238s) uses the driver as its angle origin.

The operating blade and lower web share a stud. The first close fit scraped during separation. A wider collar then hit the minute jumper in the stop sequence. The final eye has radius 0.242, the pilot 0.225 and the thrust face 0.265. The web follows the bridge down while the narrower pilot clears the hole. Replay all 14 separating poses including stop15. The shoulder is an inferred construction. The pawl restraint behind the post remains unresolved.

### What the spring test covers

The GLB export, viewer and numerical check use the same 1,472-segment ribbon. Mint follows its inner end and orange its outer end. The colored arcs sit on the terminal turns. The old cylindrical markers could extend across neighboring turns. The drum wall now reaches the underside of the lid and the dark bed seats inside the wall.

Check triangle order against the exported 36-hour strip and then sample 201 wind levels. Intersect the rays at corners on both strip edges with segments one winding away. The minimum radial separation is 0.010115. This measures the gap along rays. The nearest edges clear the wall and arbor by at least 0.001322 and 0.001747. The floor and lid clear by 0.014 and 0.017. The assembly test uses both moving spring ribbons at 841 poses, with 459 distinct wind levels. The additional section and containment screens use the nominal exported mainspring shape.

Winding, reserve, the ratchet, drum and hands follow one clock. The strip illustrates the computed reserve. This is a kinematic reconstruction with estimated work and prescribed beat frequency. Hook profiles, local stress, flexure, preload, efficiency, friction and delivered impulse still need physical measurements.

### Checking each join

Follow the shortest available joints back to the largest bounding box within each GLB group. The supports table records each construction span and the widest gap along that path. The bridge finishes, cam register and red index, balance cap, dial-side seats, twin plots, hands and heart marks have been seated. The fixed crown bearing allows 0.004 clearance. A threshold of 0.00001 elsewhere catches detached finishes. The test cannot establish fastening, contact load or the absence of internal overlaps.

Separate items grouped for display require a different check. Exclude the nonphysical scale. Split the two guide assemblies, two rear hammer feet and 23 fixed clusters in the levers group. The mounts table compares every cluster against the listed fixed bodies and the other nearby groups over five poses. Read the XYZ columns as centers of the root pieces at export. The two spring ribbons are excluded from the neighbor search. The nearest surface need not be a mounting. Retain the open gaps to the underside of the support until disassembly evidence identifies their seats. Do not fill the space to whichever part is closest.

### Why the jewel stayed put

Register the 730 px crop at (435, 608) using runner (365.5, 371) and 343 px between recorder and driver. The upper screw is about (616, 218), the split pivot (602, 286) and the train jewel (540, 290). Model projections are approximately (615, 218), (606, 289) and (550, 273). The illustrated upright projection disagrees with [the reverse-panda footage](https://www.youtube.com/watch?v=aXo58ITFG7c&t=222s). The two sources cannot define a unique 3D position.

The 880 × 495 study adds five manual jewel observations to the earlier 67. The last five comparison rows for the hypothetical alternate center reuse those same marks. Count 72 observations and 77 comparisons. The right-hand insert at 217 seconds may repeat other imagery. At 222, 227, 232 and 237 seconds, fitting the extra controls and withholding both fork heads gives 6.32, 14.18, 8.08 and 7.10 px errors for the current jewel against 19.13, 22.57, 21.55 and 34.85 for the upright alternative. With fewer controls the 227-second shot favors the alternative. Its affine fit is unstable. Retain the uncertainty in depth and shaft identity.

## Repeat after edits

From the project root, run the [existing checks](REVISION-2.md) and the additional commands below with NumPy, trimesh and python-fcl. Redirect each output separately and retain the GLB digest. Use the optional --compare argument on shoulder.py with the older GLB to measure it without applying the new thresholds.

```sh
python3 scripts/moonwatch/evidence/shoulder.py > shoulder.csv
python3 scripts/moonwatch/evidence/ribbon.py > ribbon.csv
python3 scripts/moonwatch/evidence/supports.py > supports.csv
python3 scripts/moonwatch/evidence/mounts.py > mounts.csv
python3 scripts/moonwatch/evidence/reverse_panda.py > reverse-panda.csv
python3 scripts/moonwatch/evidence/all_pairs.py > all_pairs.log
```

Review the independent film comparisons before accepting changed camera images. A repeatable render establishes a software baseline. Direct proof of fit still requires registered macro views at matching assembly stages. The dial-off reset stroke, the contact on the hour recorder, and hidden spring and lever restraints remain priorities.
