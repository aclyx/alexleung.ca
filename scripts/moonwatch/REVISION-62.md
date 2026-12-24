# Revision 62 · Pawl, operating yoke and hour reset

## Why the wire looked wrong

Look above the centre of the [mounted 3861](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/86/2b/j/o1080086415760513243.jpg). A short yoke hides the ends of a curved spring. In the [next service stage](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/47/47/j/o1080086415760513245.jpg) its open end and eye become visible. The [tray](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/5b/a9/j/o1080060715760513248.jpg) separates the strip at far right, the yoke above the pawl and the flat pawl with its post. The narrow bent wire at the reset catch is a separate part. The old angular loop in the screenshot had the wrong profile and showed too much of the spring.

## Pin axis and yoke

The centre of the pin cap moves in projection with the camera. Registering on the pawl outline and fitting the line from base to cap across six views places the axis at (0.904, −0.637) in local coordinates. The model uses (0.91, −0.63). With the earlier loose-part comparison the projected post error drops from 9.39 to 2.01 pixels. A separate fit to the stationary movement axes in the mounted photograph gives a worse result, 7.03 to 9.39 pixels at the apparent base. The 10.59 pixel far-corner error is unchanged. Keep the two registrations separate.

The [2019 exploded illustration](https://professionalwatches.com/omega-caliber-3861/) and the tray both show a long straight bearing face. Fitting 42 and 67 edge samples gives perpendicular offsets of 1.213 and 1.224 model mm from the pivot. The old radial line forced that offset to zero. The model now solves the angle to the finite edge using an offset of 1.218 and a direction of 0.482 radians. It estimates the running radius and gap. The broadened tip initially cut into the brake. The plate now ends at 2.878 below the brake arm at 2.890. Those axial dimensions are model clearances. The film does not resolve thickness or contact pressure.

## Lower pusher

In the [dial-side teardown](https://ameblo.jp/t-watch-blog/entry-12959707282.html) the bridge covers the loaded heel. The loose strip and the folded slide do not establish how far the slide follows the rod outward. The previous animation made a one-sided contact pull. This version shows the minimum travel driven by the heel. The rod closes the free space, then pushes the slide. The opening hammer returns the slide. After the hammer reaches its limit the rod withdraws another 0.572 model mm on its own. The same solution drives the 3D pose, inset and release sequence. The actual rest position and the torque opening the last 0.09 radian remain unverified.

## Chronograph seconds

Three steel .004 dial views support a broader counterweight. The shared contour widens by one dial unit at the root and 0.9 across the shoulder. The measured long tips disagree across viewpoints. Both endpoints stay at their original design coordinates.

## Recheck

Generate the GLB before running the mechanical checks. Use the same export for the browser, exploded layers, sections and posed mesh tests. Run the mechanism tests, verify.mjs, evidence/rear_contacts.py with a new output CSV, evidence/hour_release.py, evidence/lower_drive.py and evidence/reset.py. Check the brake clearance through the first press and the return to rest. For the photo and camera checks, see the accompanying revision 62 validation package.
