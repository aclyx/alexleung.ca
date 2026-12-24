# Revision 38 · Coupling carrier, switching cam and balance layers

## What the 3861 images show

The [DTK 3861 service](https://ameblo.jp/t-watch-blog/entry-12959707282.html) is one teardown. Its [service film](https://www.youtube.com/watch?v=gJDGvSYPijA&t=144s) and photographs share the same parts. In the [installed view](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/47/47/j/o1080086415760513245.jpg) a curved end projects beyond the triangular cap. In the [detached view](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/57/1f/j/o1080060715760513403.jpg) it leaves with the carrier. In a second service the [reverse face](https://www.bilibili.com/video/BV1dUZ4B2EYr/?t=368) and [installed arm](https://www.bilibili.com/video/BV1dUZ4B2EYr/?t=372) both show the extension. The two sides do not establish the exact shoulder thickness. The three small marks beside the large hole on the underside need identification.

The slotted post stays in place when the carrier comes off in [DTK 23](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/7f/30/j/o1080086415760513412.jpg). It remains after the drive comes off in [DTK 28](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/69/80/j/o1080086415760513429.jpg) and on the [loose bridge](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/86/27/j/o1080060715760513821.jpg). The stop now lifts with the bridge. The earlier export left it with the fixed lever seats. The post changes from levers.seat.2 in the historical register to bridge.seat.7. The next four lever seats shift down by one ID. The post foot joins the deck and the offset cylinder rises alongside the carrier.

The [older 861 parts list](https://watchdoctor.biz/wp-content/uploads/2018/04/860-861-910-930.pdf#page=2) distinguishes banking and pivot adjustments. The [earlier Speedmaster mechanism](https://www.watchprosite.com/omega/the-right-stuff--inside-the-omega-speedmaster-professional--part-2/677.362702.2218312/) provides a functional analogy. The 3861 images show a slotted post. Its exact purpose on this caliber, eccentricity, spring pressure and operating clearance remain inferences.

## Geometry and measurements

Two narrow bars ended in a small round button. Three separate fixed meshes had no supporting contact at rest. The nearest neighboring surfaces to meshes 295, 296 and 330 in the revision 37 export were 0.02291, 0.16776 and 0.01500 model mm away. The revised arm has one curved extension attached at the heel. Its rounded end is centered at (1.855, −9.64) with a nominal radius of 0.375 model mm. The modeled lower cam flank follows the envelope of its motion. This construction preserves the prior pivot, arm travel, switch timing, gears and hand motion. It prescribes the motion. It does not solve for forces or demonstrate that the real cam has this profile.

The inspection kit includes source hashes and the original pixel picks. For the five installed views, use the cap screw, jewel and cam axis, adding the drive wherever visible. For three loose views use the split axis, open hole and wheel axis. Three noncollinear controls exactly determine a planar affine map. The fitted centers have no remaining degree of freedom in those cases. The control residuals with four points range from 3.89 to 4.45 source pixels. The tip estimates and edge picks were excluded from the camera fit. They informed the shape, so the comparison is a check against the working material. Repeated frames from the same service share sources of error.

| Source                    | Estimated tip error before, px | After, px | Median edge distance before and after, px |
| ------------------------- | -----------------------------: | --------: | ----------------------------------------: |
| DTK 12                    |                           47.3 |       1.1 |                                23.7 → 3.5 |
| DTK 14                    |                           44.9 |       5.1 |                                         — |
| DTK 18                    |                           47.6 |       4.5 |                                         — |
| DTK 20                    |                           15.0 |      60.6 |                               20.9 → 27.2 |
| Second service 6 min 04 s |                           68.3 |      11.0 |                                         — |
| Second service 6 min 08 s |                           60.0 |      11.1 |                                35.7 → 3.5 |
| Second service 6 min 10 s |                           60.7 |       6.1 |                                         — |
| Second service 6 min 12 s |                           52.9 |       8.4 |                                37.2 → 3.4 |

The measurement script fits each tip center to the outermost 0.15 model mm of the exported section. The 37 edge marks measure distance to the nearest projected section segment. Interior seams are retained on the earlier three-piece end, which can reduce its error. The source marks are hand estimates. Single-pixel precision is unsupported. The most important conflicting view is DTK 20. The flat fit projects the revised end near (939, 55), while the apparent center lies near (905, 105). A tilted orthographic fit adds the cap screw at (666, 97) and varies the assumed heights of the split and hole. Six combinations give 29.2–37.9 pixels of remaining error for the revised arm and 37.2–44.1 for the earlier arm. One combination still favors the earlier arm. An overhead image and a side view could distinguish errors in height and length. Keep this open.

## Exposed bridge and balance

The earlier screenshot omitted the long channels and spring. In the matching DTK 23 service state the spring has swung off the center shaft. The display keeps its working position. The head of the intermediate support screw is 15.0 pixels from the corresponding photo mark in the 880 pixel whole-movement alignment and 16.1 pixels away in a local four-axis fit. Both fits exclude that screw. The outer screw on the curved bridge changes from 21.4 to 3.5 pixels. The local fit uses the center, fourth, intermediate and balance bearings. Its balance residual is a control residual. Changes between fits cannot be attributed to machining errors alone. The circular graining, open holes, center bushing, local support shapes and depths need further work.

Three circular tracks through the model rim give 1,080 rays per group. In the ready pose the center wheel passes above the rim on 75 rays and the chronograph runner on 69. The intermediate wheel passes below on 54. The driving wheel misses those three tracks. The broad train bridge passes beneath the sampled rim. The engraved chronograph bridge, balance cock and intermediate support pass above. The local order agrees with the visible overlap in the supplied assembled photo where edges can be seen. A top view cannot settle the absolute heights or hidden surfaces.

## Verification

The carrier test checks that the contact pieces join their parent bodies. It replays 2,214 viewer poses across nine phases and three speeds, then 514 finer samples. These cover 375 distinct arm and cam angle pairs. The calculated gap to the post changes monotonically from 0.27220 to 0.00238 model mm on Start and reverses on Stop. The lower cam gap stays between 0.00100 and 0.00109. Forcing an extra 0.0005 radian against the fixed cam detects interference, and the seated arm also reaches the post. The figures describe the exported geometry.

All 22 moving gear groups, pose data and the gear sweep script match the revision 37 inputs by SHA-256. Its 17-pair sweep is retained. The assembled clearance, containment, support, fitting, hand, separation, camera and browser checks ran again. Relative to revision 37, 16 of 39 images changed, no poses changed and one of 288 marks moved closer. At 57 seconds the arm error at (151, 129) fell from 6.97 to 1.38 pixels. The other 287 remained unchanged. Replaying the new snapshot matched all 39 views. None of these checks certifies the remaining parts.

## Reproduction

Run from the project root with the Python dependencies used by the existing assembly tests. Extract the previous source separately and pass its movement.glb path to the photo comparison. Use a fresh output folder.

```sh
yarn moonwatch:build
node scripts/moonwatch/verify.mjs
python scripts/moonwatch/evidence/carrier.py
python scripts/moonwatch/evidence/balance_layers.py
python scripts/moonwatch/evidence/carrier_photos.py /path/to/v37/public/assets/moonwatch/movement.glb /path/to/new-results
python scripts/moonwatch/evidence/assembly.py
python scripts/moonwatch/evidence/all_pairs.py
python scripts/moonwatch/evidence/axial_stack.py
```

The companion kit includes the before and after geometry, two camera studies and two photo overlays. See [revision 37](REVISION-37.md) for the wheel counts and the separate drive and runner tests.
