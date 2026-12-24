# Revision 63 · The post beneath the operating yoke

The [loose 3861 parts](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/5b/a9/j/o1080060715760513248.jpg) and the [2019 exploded illustration](https://professionalwatches.com/omega-caliber-3861/) give apparent post radii of 0.246 and 0.207 model mm. Revision 62 moved the post to the fitted axis but kept the older 0.174 radius. On the [assembled watch](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/86/2b/j/o1080086415760513243.jpg), the short yoke then stood too far around its screw.

## Change and evidence

The shared model now uses a single 0.226 radius. The axis stays at (0.91, −0.63). The two loose views still set the angle and offset of the bearing edge. Neither the outline of the yoke nor the mounting holes have moved in local coordinates. At rest the model rotates the yoke to 1.56° instead of 2.95°. The spring bends to the new stud position in the same pose.

Projecting the current outline at the two rest angles reduces the RMS error from 3.92 to 2.74 pixels in the mounted DTK view. In the [second service](https://www.bilibili.com/video/BV1dUZ4B2EYr/?t=118) the same check gives 5.37 to 4.43 pixels at 118 s and 5.62 to 4.68 pixels at 119 s. The rivet centre fits more closely in all three. This comparison uses a local projection and estimates the change in apparent position with height. The two seconds come from the same watch.

## Limits and replay

The cap hides the working edge of the pin. The constant radius is a reconstruction. Matching the observed bearing angles exactly at the current pivot spacing would require a radius outside the apparent rim sizes. The remaining discrepancy may involve the connector, the supported pivot, foreshortening or a combination of these. Do not enlarge the post solely to eliminate it.

The geometry check probes the top of the pin at radius 0.208 and the web outside it at 0.234 all the way around. The analytical check covers both ends of the finite bearing edge. Repeat rear_contacts.py, the full spring lift sweep, the dynamic brake check and the three axial stacks after any change. Compare the ready, engaged, lifted and removed stages separately.
