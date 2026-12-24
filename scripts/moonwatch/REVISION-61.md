# Revision 61 · The two teeth under the operating lever

## Identifying the parts

On the [mounted 3861](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/86/2b/j/o1080086415760513243.jpg), follow the two screws on the upper right along the blade to its V-shaped socket. At the very top a separate short yoke covers both ends of a curved strip. The [next photograph](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/47/47/j/o1080086415760513245.jpg) exposes the eye and notch of that strip. Its return contact is estimated. The raised pin just below it belongs to the connector, also called the pawl here.

The [tray](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/5b/a9/j/o1080060715760513248.jpg) separates the pawl at bottom right from the lower cam at centre. Look for the straight edge of the pawl and the deep recess between two teeth on the right of the cam. The [second service](https://www.bilibili.com/video/BV1dUZ4B2EYr/?t=370) exposes that recess on the movement. Compare the [mounted state](https://www.bilibili.com/video/BV1dUZ4B2EYr/?t=119) and [operating film](https://www.youtube.com/watch?v=j0BzS9nggaw&t=239s). The film shows the blade and cam. Their contact is covered.

## Why the old pawl failed

The earlier model kept a round foot close to the cam throughout the stroke. On Start the shortest line from the foot to the cam gave the wrong sign for the turning moment in all 32 moving samples. The loose piece provides no clear evidence for that foot. Cutting the recess alone also left the foot crossing the cam on release.

The lever now turns about 1.03° while its shoe follows the button. The socket carries the pawl. One straight edge reaches the inner tooth for Start and the other tooth for Stop. The raised pin bears on the separate yoke. Once the cam passes the crest of the detent spring, the pawl can move clear and leave the switch indexed. The model delays centring until the return stroke clears both teeth.

## What is inferred

The model prescribes a 21.5° cam turn. It fits the hidden tilt of the pawl and solves for the lever position from each tooth and the face normal. The plate thickness, bevels, moving contact, preload and relative timing remain estimates. This is a geometric reconstruction. It cannot predict the button force or prove that the real parts follow the same path.

Measure the exported surfaces with evidence/cam_flanks.py, supplying two new CSV paths. The first file records the nearest points in part coordinates and signed moment arms. The second includes the spring, brake and hammer. A gap under 0.013 model mm is the tracking allowance. The test checks the flat, the active tooth, direction during pickup, the spring direction after separation and clearance on return. Run evidence/rear_contacts.py with a separate CSV path to cross-check by perturbing the cam angle. The nearest surface after separation can lie on the opposite tooth.

## Remaining discrepancies

The cam recess, mounted flat and loose shoulders agree more closely with the measurements. The far corner misses by 10.59 pixels in the mounted running view. Registering the loose part by the reshaped shoulders increases the projected pin error from 3.24 to 9.39 pixels. The blade bore improves while the stud alone fares worse in the seven switching frames. The model retains the pin position pending an oblique view that shows both its base and the yoke. The slide beneath the dial still has an unresolved return path.

The wider crown Ω follows three end views of the steel .004. Its raised height is unchanged. These photographs cannot determine relief depth.
