# Revision 42 · What can be seen through the mainplate?

The [DTK 3861 service](https://ameblo.jp/t-watch-blog/entry-12959707282.html) shows the barrel from the dial side at several stages. In [4](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/c1/de/j/o1080086415760513229.jpg), gold shows through a wide opening near the centre and a narrower arc toward the crown. In [42](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/14/16/j/o1080086415760513646.jpg) the movement has no barrel. Both openings remain visible in the bare [front](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/6f/47/j/o1080086415760513649.jpg) and [back](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/7e/e7/j/o1080086415760513650.jpg). The two arcs pass through the floor of the barrel recess. The drum is a separate part and carries the friction spring.

## Openings in the barrel recess

The earlier plate covered both arcs. The revised floor has a wide curved window and a tapering slot along the rim. The visible gold comes from the same cover that rotates with the barrel. Removing the barrel exposes both openings. The clearance above the two spring screw heads and the contact faces of the hour drive are unchanged.

Fit a projected ellipse to the pocket rim and use the line between the centre shaft and fourth wheel to set rotation. For the local fit, map the ellipse to the radius of the window ends, 5.39. For a second fit, use the upper lip, 5.84. The scale choice tests the effect of projecting a recessed feature through a wider mouth. Slice the exported mainplate triangles at z = −1.96. Test each pixel for even or odd crossings, excluding the centre hole. Compare the opening with a connected bright area in each original photograph. Use grey thresholds 215, 225 and 232. This measurement evaluates a section of the floor. It does not recover the wall slope.

| Source                                                                                                                 | Wide opening                      | Narrow opening  |
| ---------------------------------------------------------------------------------------------------------------------- | --------------------------------- | --------------- |
| 46, window scale at 225                                                                                                | 89.1% overlap, centre off 2.10 px | 83.9%, 3.81 px  |
| [36](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/41/6f/j/o1080086415760513635.jpg), window scale at 225 | 78.7%, 3.49 px                    | 63.8%, 8.68 px  |
| 46, mouth scale at 225                                                                                                 | 42.0%, 13.74 px                   | 15.5%, 13.55 px |
| 36, mouth scale at 225                                                                                                 | 59.4%, 7.89 px                    | 9.0%, 17.39 px  |

Overlap means shared area divided by combined area. The view of the narrow opening in 36 includes a dark upper end. Keep the full difference in the results. The registered views are from one service. The source resolution and the geometry of the wall limit precision.

Seven more round openings can be paired across 45 and 46. Two pass through the recess floor. Each shares the same bore through the appropriate plate layers. The model uses straight walls and small bevels. The two sides give different projected centres for the floor openings. A single transform fitted on seven staff centres and six screw positions misses them by 23.79 and 43.02 px in 46. Local depth, perspective and the inferred positions remain unresolved. The drill list does not establish thread type or fastener identity.

## Is the lower opening on the hour hammer axis?

In [4](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/c1/de/j/o1080086415760513229.jpg) the round post appears through the hour bridge. In [39](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/4a/0d/j/o1080086415760513641.jpg) the bridge has come off. In [40](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/7b/a5/j/o1080060715760513642.jpg) the hammer carries its post and a smaller pin. The [video at 4:31](https://www.youtube.com/watch?v=gJDGvSYPijA&t=271s) uses this same service. In 42 and 45 a hole remains beside the large round window. In 36 a dark circular end is visible from the other side. There is no directly measured section through that end.

Leave the post out of the camera fit. With eleven common landmarks, the post in 39 projects 6.15 px from the centre in 42 and 5.36 px from the centre in 45. The corresponding affine errors are 6.74 and 5.38 px. Both projections fall inside the observed opening. The 428 registrations include repeated omissions and use a single service. The association is likely. Coaxiality and the exact step dimensions remain inferred.

The first trial drilled the floor 0.71 model mm from the hammer axis. The bare plate passed but the fitted shoulder obstructed six of 24 samples at 90% of the radius. Moving the whole mechanism to the mean estimate from five aperture views gave (−7.78, −6.15). That version passed 3,819 reset samples. It matched the hammer outline less closely in 39 and 40. Retain (−8.45, −5.97) and use the same axis for both plate skins, the 0.294-radius bore, the journal and the bridge. The retained position misses the marked bore in the wide plate fit by 23.24 px in 45 and 43.02 px in 46. The first bore was closer in these two images. Keep these contrary results.

| Held-out feature              |  Retained axis | Alternative axis |
| ----------------------------- | -------------: | ---------------: |
| Pivot, 18 camera fits         |       12.38 px |         16.60 px |
| Pivot, four rim fits          | 0.204 model mm |   0.665 model mm |
| Installed hammer, eight masks |         70.72% |           53.65% |
| Detached hammer, 27 masks     |         76.75% |           62.18% |
| Slide, eight masks            |         59.85% |           61.42% |

The previous 5.39-radius pocket would cut through the post opening at the rim. Register 19 rim points in 46 and 21 in 36 using the thirteen fixed controls. The mean radii around the barrel axis are 5.866 and 5.809. Use their mean rounded to 5.84. Remove the unsupported raised ring. Keep the lower window ends on the original 5.39 arc where gold shows in 4. A single fit to both levels remains unresolved. The lower post is visible on the axis from the empty barrel well. The model does not imply that the watchmaker inserts or releases the post from that side.

## The striped support and drive wheel

Use [21](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/41/94/j/o1080086415760513406.jpg) and [23](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/7f/30/j/o1080086415760513412.jpg) to estimate the screw centre. Check against the supplied uncased reference and [a second service](https://www.bilibili.com/video/BV1dUZ4B2EYr/?t=346) at 346, 348 and 354 seconds. Use [25](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/ff/39/j/o1080086415760513421.jpg) for the drive rim only. The bridge is already off. Each video frame is a view of the same watch.

Sample 3,600 directions from a seed near the rim. Use the first sustained end of the gold band, since a second wheel can appear behind the rim. One trial used the outermost gold and overestimated the uncased radius by about five pixels. Fit an ellipse to the 93rd percentile within each usable nine-degree sector. Register the fitted drive centre and the fixed coupling pivot using their modeled distance of 4.565. Use both a uniform scale and a correction from the rim ellipse. The drive, adjacent bearing and screw head are near the same plane in the model. Their real heights and the eccentric pivot setting remain unknown.

With the uniform fit and red minus blue threshold 30 the estimated screw X is 10.1975 in 21 and 10.1839 in 23. Use 10.19. The vertical coordinate disagrees across planes, so retain 6.59918. The head, shaft, shoulder, support opening and receiver remain coaxial. In all 48 installed trials the new head is closer on this registration. These trials reuse photographs, thresholds and controls.

There are contrary observations. In 31 the six-axis error increases from 3.04 to 8.67 px. On the opposite face in 45 the twelve-point error increases from 6.24 to 11.33 px. The reverse-panda caseback fit changes from 18.73 to 24.99 per thousand. The corresponding twelve-point errors in 34, 36 and 46 improve. The screw remains provisional.

The signed drive radius errors at threshold 30 under uniform scaling are −0.66%, +1.45% and +0.19% in 21, 23 and 25. In frame 348 the ellipse correction gives +7.16%. That wheel is cropped. The earlier bridge-wide fit reached −8.29%. The sign depends on the registration, so retain the current tooth geometry.

## Reproduce

Run in the checkout with the assembly dependencies, SciPy and Pillow. Use numbered DTK JPEGs, the 898 × 505 second-service player frames and the supplied 880-pixel uncased photograph. The measurement scripts verify their source hashes.

```sh
node scripts/moonwatch/build.mjs
node scripts/moonwatch/verify.mjs
python scripts/moonwatch/evidence/plate_registration.py DTK results
python scripts/moonwatch/evidence/upper_support.py DTK playback reference.png > results/upper-support.csv
python scripts/moonwatch/evidence/well_registration.py > results/well-42.csv
python scripts/moonwatch/evidence/well_supports.py
```

Check the seven passages from both faces and sample the metal around them. Test that a dial-side ray through each barrel window reaches brass and that the web remains between them. Test the intermediate screw against both shoulders and compare the head to the saved caseback view. These checks cover the rendered geometry. A measured section is still needed for the plate steps, pocket depth, preload and shoulder dimensions.
