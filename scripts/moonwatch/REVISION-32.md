# Which edges return the hands to zero?

[Open the reset close-up](http://127.0.0.1:3861/experimental/moonwatch/?view=page&detail=hearts) · [Previous reconstruction](REVISION-31.md) · [Inspection and replay](README.md)

## The problem visible at zero

The previous model moved two extra pads below the fork. Its contact check followed the pads, so the check passed even when the visible ends missed the two flat faces. The visible tips fell short of the modeled contact planes by about 0.27 and 0.33 model mm. Neither the [loose 3861 hammer](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/aa/10/j/o1080060715760513240.jpg) nor the [exposed hearts](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/36/bd/j/o1080086415760513397.jpg) establishes a pair of separate pads.

The two complete blade ends now form the working edges. The exported group retains the identifier `hammerFeet` so the measurement tools can find these surfaces. Both move with the same pivot and angle as the body. The straight end on the left faces the minute counter. The end on the right faces the seconds runner. The white dots and red index marks are teaching aids. The holes, contact edges and arbors turn with the geometry.

The fit uses six features away from the tips on the detached hammer. The control points have an RMS error of 4.07 pixels in a 730-pixel crop. Three brightness thresholds give projected stop angles of 34.20–34.50° on the seconds side and 22.99–23.40° on the minute side. The model uses 34.5° and 23°. The midpoint errors are still about 8 and 13 pixels. A good angle can coexist with an error in the length of the arm.

## Where the load acts

The two heart profiles have separate flats and openings. During reset the contact calculation limits the rotating contour to the finite width of the blade. A corner can touch first, then the point of contact moves along the face. The model allows both flats to touch at zero. The minute jumper keeps the counter indexed. [Omega’s older instructions for the 861 family, page 5](https://myretrowatches.co.uk/wp-content/uploads/2024/01/Omega-Calibre-860861910930.pdf#page=5) specify a slight gap at the minute heart. The observation does not supply a clearance for a 3861. The numerical zero clearance is an idealization.

At the rear, the first start lifts the hammer by the modeled cam pin. The catch retains it when the cam relaxes at Stop. Reset releases the brake and catch and the curved spring brings the fork down. The pin path, hidden underside, latch timing and contact forces still need direct evidence. [The running watch](https://www.youtube.com/watch?v=j0BzS9nggaw&t=241s) constrains visible movement. [The service montage](https://www.youtube.com/watch?v=gJDGvSYPijA) and [the teardown photographs](https://ameblo.jp/t-watch-blog/entry-12959707282.html) show the same service and count as one source.

At six, the lower pusher drives a different slide and hammer. The slip drive permits relative rotation when the hour wheel is restrained. It does not require two faces to separate at Stop. The release test still prescribes the last part of the slide travel. The long strip in photo 1 comes out before the lock spring in photo 3. Three plausible fits put its hidden end at different depths behind the projected edge of the hour bridge. No return force has been inferred from that overlap.

## Other changes visible in the exported watch

The runner, minute recorder and coupling have pierced bearings with the visible journals on the moving parts. The lower transfer and barrel arbor supports have bores. A spurious extra jewel and a slotted head on the arbor are gone. The mainplate uses a separate center liner. The alloy, hidden shoulders and fastening method remain unknown. The three subdial hand sockets use one estimated 0.129 model mm post radius. The choice represents a common fitting and needs a dimensional check.

## Checks and limits

Run the commands in the movement README, then run the checked-in `hammer_outline.py`, `cam_registration.py` and `jewel_rims.py` in the evidence folder with the numbered service photos. Keep the original checksums. The v32 review kit includes commands, images, photographed contours, the source register and the prior landmark residuals.

The finite-face sweep tests 1,440 starting angles per heart, including 1,185 seconds-side and 753 minute-side corner contacts. The mesh checks probe the actual blade at five heights and the corresponding cam wall. The independent triangle check found a maximum crossing of 0.000000286 model mm in 17,528 tested pairs. The seat check uses 5,280 rays at 22 shaft stations. These checks bound sampled model geometry only.

Keep v31 as the comparison baseline. Of 288 old observations, 280 residuals were unchanged, two decreased and six increased. Four increases concern the hammer and chronograph bridge. Two concern the old radius marks at 128 seconds. The old check compares a single radius against the farthest point of an eccentric shape. A direct, oblique scan in photo 18 gives 1.95–2.09 model mm on the seconds side and 1.81–1.92 on the minute side. Both modeled reaches are 1.82. The seconds side warrants another view. The gap, cam reach and tip locations remain open.

The illustrated review also tests the underside link against two possible orientations on the brake, and separates the jewel-bearing support in photo 23 from the train deck in photos 28–30. The current exported bridge still combines these surfaces. The projected outlines are candidates for a physical split. Any split must retain the measured support axes, compare the new contours with mounted and detached views, and pass the full exploded clearance sweep. A replay matching the current export is a reproducibility check only.
