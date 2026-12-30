# Winding, setting and seconds stop · 069–083

The [stop joint review](KEYLESS-REVIEW.md) supersedes the post, horn and terminal fit below. It compares the relocated seat with both installed views and measures lost motion at the loaded shoulder.

## Registering the groove and both riders

The [3861 service](https://ameblo.jp/t-watch-blog/entry-12959707282.html)
shows the stem from both faces. DTK 44 shows a loose pinion with a
bright, narrow cylinder. Taking the upper end as the clutch dogs, the
lit strip is centred 39.6–40.8% along the projected length. The narrowest
outline is at 45.5–46.5%. These differ with viewing angle and which inner
wall catches the light. The two thrust planes in 073 previously put the
groove at 69.2% from the dogs. Moving it 0.600 model mm toward the crown
put it at 40.4%. The [later pinion fit](PINION-STACK.md) extends the
dog end while keeping those planes fixed, bringing the fraction to
44.4%. The square socket, tooth phases, pivot centres and total stem
and slider travel stay in place. The length deficit remains.

**Installed check.** Use the projection along the stem from the candidate
078 bearing to the outer tooth band of 072. Register those endpoints
without the groove. In the GLB the corresponding X coordinates are
−6.777 and −11.269, taking the midpoint of the winding teeth outside
radius 1.0. In the photos, the first two dark lines across the bright
sleeve bracket the groove. In 42, use the yoke crossing as a proxy with
about 4 px uncertainty. Each residual is in native pixels, toward the crown.

| View   | Inferred pose         | Photo fraction | Earlier GLB | Revised GLB | Earlier miss | Revised miss |
| ------ | --------------------- | -------------: | ----------: | ----------: | -----------: | -----------: |
| DTK 31 | Winding               |          0.711 |       0.483 |       0.617 |         22.1 |          9.2 |
| DTK 34 | Winding               |          0.707 |       0.483 |       0.617 |         21.9 |          8.9 |
| DTK 36 | Setting, stop removed |          0.559 |       0.363 |       0.496 |         19.7 |          6.3 |
| DTK 42 | Setting, dial side    |          0.541 |       0.363 |       0.496 |         19.8 |          4.9 |

In order, the stem lines run from (596,135), (606,148), (626,173)
and (630,433) through (698,55), (714,69), (756,101) and (786,518).
Measured along each line from its first point, the bearing / groove /
outer tooth centre picks are −97.28 / −28.23 / −0.15, −96.76 / −27.50 /
1.20, −101.53 / −45.43 / −1.25 and −111.17 / −51 / 0.15 px. The stem
steps and the groove separate by about 27 px between 34 and 36. That
supports keeping the model's opposite 0.666 and 0.540 travel at about
23 px per model mm. The states, scale and bearing identity are inferred.
All views come from one uncalibrated service. The photos do not resolve
the hidden pin section, exact contact timing or loaded spring shape.

**Attachment and stroke.** Rotate the loose 081 blank 0.060 rad toward
the crown about its eye. This keeps the full toe under the blade with
0.048 axial overlap and 0.183 edge margin. Leaving the blade at its
previous angle would give −0.164 edge margin. In 42 the visible blade
crossing itself misses by 4.6 px instead of 13.9. The stop post still
misses its local position in 34 by about 16 px. The apparent post to
groove separation there is only 1.7 px, versus 3.8 before and 9.3 now.
The new fit improves the groove at the expense of that local spacing.

The narrow 083 horn follows the same groove. Moving its near end by
0.063 away from the stem in the plate plane preserves the terminal sweep to five decimal
places. Its changed arc brings the nearest edge to 0.50358 from the
nominal balance circle at half pull, previously 0.51022. Measured on
the faceted rim the gaps are 0.50509 on pull and 0.50368 on return.
The same 0.008 regression interval now follows this midpoint. The
endpoints and stop timing are unchanged to the precision tested.

Over 360 control poses the two toe gaps are 0.00800–0.00867. The two
horn gaps are 0.00724–0.01049. Both riders reach both intended shoulders
under forced axial displacement. Pull and return retain neutral samples
9–22 counted from winding. The checks exercise a reconstructed mechanism
with running clearance. They do not establish real contact force.

To repeat the loose checks, pass the original PDF JPEGs as `--photo` to
[clutch_profile.py](evidence/clutch_profile.py) (DTK 44),
[selector_outline.py](evidence/selector_outline.py) (43) and
[stop_horn.py](evidence/stop_horn.py) (35). Use
[keyless_contact.py](evidence/keyless_contact.py) for the roots of both
studs and the stop journal, the shoulders, the floor and the complete
control sweep. The following sections retain earlier measurements for
comparison.

## Clutch and selector follow-up

The earlier tables below record the baseline of that study. This section
updates the 072/073 profiles, the 081/082 shapes and the resulting 083
clearances. See [Dial side journals](DIAL-JOURNALS.md) for the through
bearing shared by the yoke and its cap.

### Winding end and groove

The table and clearances below describe the earlier backing and groove
iteration. See [Pinion profiles](PINION-STACK.md) for the later dog
seam, revised 073 aspect and stop clearances.

The 3861 service shows a toothed silhouette around a round hole in DTK 44.
The teeth in the previous winding pinion were present on the face but
hidden in axial projection behind a circular flange. The revised backing
has 14 scallops. Each face tooth tapers toward its outer tip within the
crown wheel's working envelope. The outer lands still address 074,
independently of the 12 modeled clutch dogs at the other end.

| Measurement                        |       DTK 44 | Before | Revised |
| ---------------------------------- | -----------: | -----: | ------: |
| 072 radial relief                  | 24.92–28.85% |  0.42% |  26.08% |
| 073 end diameter ratio             |  0.991–0.994 |  0.589 |   0.986 |
| 073 length / greatest width        |  1.655–1.666 |  0.603 |   1.054 |
| 073 upper bound on projected ratio |            — |  1.021 |   1.444 |

Measure 072 from (529,191) in the native 800 × 450 JPEG. The relief is
one minus the ratio of 5th to 95th percentile outer radii. The 45
variants vary the centre by one pixel along either axis, vertical
compression from 0.908 to 0.948 and grayscale cutoff from 154 to 212.
Count teeth and check angular width at two radii on the **whole** GLB
projection. A count on the forward lands alone misses a filled web.
The verifier separates the outer working teeth from the brass collar
by radius before counting lands on the leading face.

The 073 comparison uses the axis from (418,282) to (361,407) and the
same cutoffs. Use the first and last 40% of the projection for the end
diameters. The interpretation of the upper end as the clutch side is
provisional. Allowing ±4° line uncertainty gives an aspect range of
1.539–1.666. Dividing the longest 3D chord (2.836) by the minimum
transverse caliper width (1.9645) bounds the model aspect at any
orthographic tilt. **The pinion still looks too short.** The camera,
perspective and the assignment of the visible ends remain uncertain.

The installed parts in DTK 42 constrain the seam better than a free
rescaling of either pinion. Transferring the stem direction from 13
plate landmarks gives approximately 23.1 px per model mm. Registering
locally at the winding leaf centre (629,429) puts the former seam near
(594,409) and the revised seam near (612,419), against a tentative
(609,421) pick. Plate registration alone has 10.95 px RMS error. The
seam lies beside a shadow, so treat this as a bracket. The joint moves
0.890 toward the winding leaves. The extended cylindrical bore clears
the round shank and leaves the original square socket, groove, stem
travel, roller axes and wheel pitches unchanged.

The first broad-flange trial clipped the seconds-stop neck at full pull.
A chamfer leaves the original thrust land in the groove and clears the
neck. Across the 360 control poses the horn-to-winding-shoulder gap is
0.00739–0.01155 and the setting side is 0.00712–0.00951. The ten
forced yoke thrust probes still reach their intended sides. Pull and
return remain neutral at samples 9–22 when counted from winding.
The three affected pairs 073/072, 072/074 and 073/078 passed 11,168
gear poses and 22,336 forced flank probes. Their gap ranges are
0.00628, 0.00798–0.00983 and 0.00176–0.00746 respectively.

### Selector outline and spring

DTK 43 shows a broad shoulder, an opposite waist and a rounded end on 081. Align the loose eye at (570,113) and tongue at (422,358), using
vertical compression 0.90. Compare filled outside silhouettes, excluding
the eye from scoring. At grayscale 219 the overlap divided by union
improves from 0.562 to 0.937. The bidirectional nearest-edge 90th
percentile falls from 15.56 to 2.24 px and the maximum from 26.40 to
4.12 px. Compression 0.85–0.95 and cutoffs 206, 219 and 229 give
revised overlaps of 0.916–0.952 and 90th percentiles of 2–3 px.
The same view informed the fit. The projection cannot resolve the
section of the peg that drives the slider.

The shorter leg of 082 now banks higher on the same wall. Following
the loose centre lines from their loop tangents gives a short-to-long
ratio of about 0.680. The loaded model changes from about 0.995 to
0.698. The free spring spreads farther than the loaded strip. The wall
gap is 0.00966 over 33 distinct angles. The forced 0.012 wall probes,
post clearance and 0.28755 toe travel remain in range. The test checks
the stationary short leg including the bend. The shape when unloaded,
the preload and the exact wall contact remain unknown.

### Remaining stop discrepancy

The 083 blank and its motion are unchanged. The larger winding flange
reduces the absolute minimum reach from 2.549 to 2.158. Even a zero-width
tip at 22% of the arm length reaches only 1.608. The loose post (463,129),
bend (210,357) and horn (389,95) give a longer estimate of 23.9%. A
reflected similarity on the post and bend with 0.92 vertical compression
puts the model horn near (356,63), about 46 px from the loose pick.

An in-memory trial translated the horn tip toward its pivot, preserving
the flare and blending to the unchanged body over local Y −2.25 to
−1.03. The current horn keeps both gaps within 0.005–0.020 in all 33
pull samples. Shortening by 0.10 succeeds in 19 samples, by 0.20 in
none. At the loose 23.9% ratio neither shoulder is within 0.399.
The actual drive is unresolved. An alternate actuator, the groove
location, camera foreshortening and the fold all merit independent
3861 views of both detents.

There is also a registration conflict along the long arm. Moving the
arm's sampled edge by +0.25 in model Y toward the loose trace increases
the DTK 31 and 34 mean vertical errors from 7.82 and 6.40 to 17.35 and
12.70 px at threshold 150. Both installed views use 13 separate plate
landmarks. A common-plane shift would not reconcile these images.

### Reproduction

Use the same environment as the tests below with Shapely 2. Supplying
the optional native JPEGs also runs the photographic measurements.

```sh
python scripts/moonwatch/evidence/clutch_profile.py --photo /path/to/img-061.jpg
python scripts/moonwatch/evidence/selector_outline.py --photo /path/to/img-060.jpg
python scripts/moonwatch/evidence/stop_horn.py --photo /path/to/img-052.jpg
python scripts/moonwatch/evidence/keyless_registration.py --photos /path/to/images
python scripts/moonwatch/evidence/keyless_contact.py
python scripts/moonwatch/evidence/selector.py
python scripts/moonwatch/evidence/gears.py
```

## Earlier study

Baseline `bedce62`. All lengths below are in model millimetres unless labelled in pixels. The supplied PDF of [DTK’s 3861 teardown](https://ameblo.jp/t-watch-blog/entry-12959707282.html), the [stored locations](PHOTO-INDEX-31.csv) and the video crops used by [revision 23](REVISION-23.md) document a single service. Images 048, 051–053 and 059–063 in the PDF extraction correspond to DTK 31, 34–36 and 42–46 in the repository.

## What changed and why

In the two installed views the stop has its own round post, a fork at the stem, a narrow flat and a small rectangular tab. The loose part on page 12 carries the post, both unequal horns and a bent terminal. The caption identifies a seconds-stop lever absent from 1861 and 861. After removal the pinions remain beside the empty channel. On page 13 the opposite face shows the yoke crossing the sliding pinion and the spring loop held around a separate post. The loose yoke and spring on page 14 have distinct outlines.

The old stop translated with an extra spur and long vertical driver on the setting lever. Seven bars, a cylindrical riser and a round pad approximated the stop. These were modelling choices. The new export removes that spur and driver. A single forked blank rotates on its own post. A flat return represents the bent end of that same lever. It swings through a relief cut along its arc.

The narrow horn lines up with the sliding pinion in both installed photographs. The model seats it in the groove opposite the yoke, which provides a route for force in either direction. This is a **functional inference**. The pinion partly hides the contact in the photographs. The rocker angle follows the groove position. A prescribed hold at full pull stops the oscillator with a small graphical clearance. The video does not verify the actual contact sequence, lever deflection, friction, or the reaction at the other horn. No measured clearance is available for the watch.

## Parts and their limits

| Group                           | Recorded 3861 evidence                                                                                                            | Representation and open questions                                                                                                                                                                                                                |
| ------------------------------- | --------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| 069 setting bridge              | Installed plate in DTK 39, loose forked plate and two screws in 41, exposed works in 42                                           | Plate, posts, screws and two-seat finger. The split between a rigid cover and a rocking finger approximates local flexure. The lower screw position remains uncertain.                                                                           |
| 070 crown                       | The archived Monochrome 03 end view supports 24 flutes.                                                                           | Scalloped rim, signature, collar and socket. The previous audit found deeper flutes in projection. The thread and seal stack remain unverified.                                                                                                  |
| 071 stem                        | DTK 31, 34, 36 and loose 44 show steps, flats and a pilot.                                                                        | The model has a journal, groove, square and pilot. The page 10 caption identifies the loose cylinder as the stem release. A fixed insert on 002 is a [candidate](MECHANICAL-AUDIT.md#structure-and-journals). The model lacks a working release. |
| 072 winding pinion              | The [loose outer rim](REVISION-8.md) supports 14 teeth.                                                                           | Round bore, sleeve, flanges and opposing face coupling. The 12 dogs and symmetrical flanks are inferred.                                                                                                                                         |
| 073 sliding pinion              | Groove, toothed end and coupling in DTK 36 and 44                                                                                 | The square sleeve retains the shaft while sliding between two meshes. Both 12-tooth profiles and the unseen groove section are model fits.                                                                                                       |
| 074 winding wheel               | Pierced wheel in DTK 30 and [loose rim analysis](REVISION-69.md)                                                                  | 43-tooth ring about a fixed four-port centre. The offset sleeve is inferred. Port position and attachment remain uncertain.                                                                                                                      |
| 075 ratchet                     | Dark wheel in DTK 31 and 33                                                                                                       | A 56-tooth ring with square arbor drive. The retention and axial play are unresolved.                                                                                                                                                            |
| 076 click and 077 spring        | The underside on page 10 shows a slotted pivot, short pawl and narrow strip.                                                      | Rocking pawl, round nose and rigid return leaf. The exact tooth contact, leaf attachment, flexure and preload are unresolved.                                                                                                                    |
| 078 setting wheel and 079 idler | Two mounted wheels in DTK 42 and two loose candidates in 43                                                                       | Two 14-tooth wheels, one on the recorder pipe and one on a post. The respective 0.605 and 0.140 web thicknesses and which loose face is up remain uncertain.                                                                                     |
| 080 setting lever               | Broad paddle and pivot in DTK 42–43                                                                                               | A stud engages the stem groove. The paddle bears on the yoke and indexes the cover. The unsupported long stop driver was removed.                                                                                                                |
| 081 yoke                        | A narrow dark arm crosses the selector in DTK 42. A detached part in 43 has a round eye, scalloped flank and slender rounded tip. | The blade rocks around a post. Its groove end is a fitted contact envelope. The hidden section could be a folded toe, stud or prongs.                                                                                                            |
| 082 return spring               | A loop surrounds the next post in 42. Two diverging, differently bent legs are visible in 43.                                     | The 0.053 flat section bends around the post. One end follows the yoke stud and the other reacts against the plate. Its section, loaded curvature and the depth of the wall remain estimates.                                                    |
| 083 seconds stop                | Installed 31 and 34, detached 35, open channel 36                                                                                 | A forked blade, shoulder, journal and flat folded terminal. Horn contact, length of the lower journal, depth of the plate seat, height and bend radius remain inferred.                                                                          |

## Registration

The fixed screws of 069 use the local frame of the spring root. Applying its exported translation of (−7.42, 2.716) corrects the lower screw miss in DTK 0 from 199.931 to 14.275 px. The repeat crop gives 14.078 px and the upper screw misses by 22.061 px. These are changes to the measurement alone.

The [underside fit](evidence/underside.mjs) accepts the actual JPEGs from PDF pages 10 and 13. The setting lever and yoke pivots miss by 14.98 and 14.49 px on the 800-pixel image. The yoke miss varies from 6.84 to 30.00 px with pairs of controls. In a separate 1080-pixel coordinate replay using the centre, motion wheel and both setting wheels, the archived pointers to the blade and lever fall within their footprints. The return spring pointer misses by 14.20 px, or 9.85–18.41 px omitting one control at a time. A pointer beside a thin wire is insufficient evidence for moving the post.

For the stop, the [registration script](evidence/keyless_registration.py) uses seven staff locations and six fixing centres, transferred from DTK 46 to 31, and a separate fit to 34. The selectors and stop do not set the cameras. The RMS fit errors are 5.85 and 5.40 px on the 800-pixel PDF images. The old origin is the centre of the proposed setting-lever driver. The revised origin is the blade pivot. Only DTK 34 exposes the terminal. The comparison uses the winding position and assumes a common projection plane. The actual crown position and parallax are uncertain.

| Feature in PDF pixels        | Before | After |
| ---------------------------- | -----: | ----: |
| DTK 31 origin to post        |  95.33 | 10.88 |
| DTK 34 origin to post        |  96.22 |  9.90 |
| DTK 34 terminal centre       |  52.91 |  8.60 |
| DTK 31 mean upper-edge error |  14.32 |  7.82 |
| DTK 34 mean upper-edge error |  12.39 |  6.40 |

Each upper-edge score averages absolute vertical errors at four columns along the long arm, using a grayscale crossing of 150/255. Varying the threshold to 130 and 170 gives 14.00–14.70 before and 7.50–8.20 after for DTK 31, and 12.03–12.79 before and 6.13–6.80 after for DTK 34. At the fork the horn and the long arm can cross the same image column. Measure the connected section on the arm side. Leaving one registration control out gives 8.91–10.70 px for the revised post in DTK 34. Its archived blade pointer is now 0.77 px outside the projected material at original 1080-pixel scale, previously inside. DTK 34 informed the construction, so the scores are fit diagnostics only.

### The short horn · 083

The apparent reach of the narrow horn in DTK 35 is only about 0.20–0.22 of the long arm, depending on the picks at the raised post and bent end. At the winding position, even an infinitely thin contact must reach 2.549 from the model pivot to the near edge of the winding flange. At 22% of the exported arm length it would reach only 1.608, falling short by at least 0.941. The model retains its roughly 0.36 reach and the same motion. A side view or both crown detents on a second 3861 could distinguish foreshortening from a different actuation path.

A separate transverse comparison supports a change to the **neck** behind the flared tip. [The profile check](evidence/stop_horn.py) samples perpendiculars to a line from the post to (389, 95) on the 800 × 450 loose photo. Divide the median width at 20, 25, 30 and 35 pixels back by the maximum width near the flare. Three post picks and three grayscale cutoffs (150, 170, 190) give 0.797–0.824. The old exported neck tapered to a narrower section and scored 0.717. The revised nearly parallel neck gives 0.815, including bevels. The comparison constrains a local proportion. The photograph informed the shape and is not an independent validation of the assembly.

## Restoring thrust at 081

The original whole-pair check reported a small gap between the yoke and sliding pinion. Its witness was the **floor** of the groove, 0.00700–0.01370 away. This does not test axial drive. In `bedce62` the pinion moved 0.540 in lockstep with a 0.100-wide toe inside a groove 0.36388 wide. Direct distances to the two thrust shoulders were 0.06000–0.06019 and 0.20388–0.20407. Every one of ten forced 0.012 axial displacements missed.

The revised toe is centred between the existing shoulders at −0.329 and +0.03488 relative to the pinion axis. Its depth, the yoke pivot, the original angular travel and both crown positions are unchanged. The fit targets 0.008 play at each side, comparable to the stem-to-lever play. The 0.348 width is derived from the **model** groove. The round envelope is still a proxy. The photos cannot distinguish a pin from a folded tongue or prongs. The animation prescribes the motion and does not simulate backlash or torque.

| Exported gap          |        Original |         Revised |
| --------------------- | --------------: | --------------: |
| Winding shoulder      | 0.06000–0.06019 | 0.00800–0.00839 |
| Setting shoulder      | 0.20388–0.20407 | 0.00788–0.00883 |
| Groove floor          | 0.00700–0.01370 | 0.00700–0.01000 |
| Stem minimum          |         0.14744 |         0.14729 |
| Setting wheel minimum |         0.38660 |         0.19283 |

The mandatory thrust test imposes 0.012 displacement in each direction on the toe in five selector positions. All ten revised probes reach the intended shoulder and clear both the opposite side and the floor. The displacement is slightly larger than the target play to allow for the small arc of the yoke and the faceted round end. It is a regression bound only.

## The return spring and its seat · 082

In DTK 42 the short leg runs along the edge of the recess beside the setting idler. The loose hairpin in 43 has two unequal legs. A wall remains in the bare plate in 45, to the right of the idler post in the image. Registering the centre, motion wheel and both setting wheels in 42 puts the visible edge near X −7.6. The exact line of contact is inferred. The new wall is part of the dial plate. Its depth and the spring stock are model choices.

Previously both legs turned about the post as a rigid unit. The revised strip wraps around the existing post with its short leg stationary. The animation distributes the change of angle around the semicircle while the long leg follows the stud. This is a geometric approximation. The released shape, preload and stresses are unknown.

Over 33 distinct return angles the toe travels 0.28755 in X. The strip clears the post by 0.00973–0.00976 and the short leg clears the wall by 0.00817. Each forced 0.012 displacement toward the wall reaches it. The same displacement away clears it. The negative control restores rigid rotation on the new strip and fails the short-leg check. These probes isolate the wire from the fixed hub, whose 0.004 plate gap would mask a missing reaction. The assembled and exploded sweeps use the same vertex deformation as the viewer.

## Mechanical checks

The stem moves outward 0.666 and the sliding pinion moves inward 0.540. Their square engagement remains 0.76388 long with 0.006 across each flat. In the 33 samples each way, forcing the sliding pinion through 6% of a pitch in each direction reaches neither mate at positions 9–22 when counted from the winding end. At both endpoints it reaches only the intended mate. The ordinary sweep remains clear. During the 15-minute setting demonstration the cannon turns a quarter turn while the balance, fourth, centre and winding wheel stay still. The fourth resumes during insertion. These are animation states. They do not establish physical engagement timing.

The follower clears the lever by 0.00536–0.00782 and the return toe by 0.00901–0.01228. The rocker pivot is at (−9.12, 3.13). Its journal ends at Z −1.093 in a blind bore, clearing the plate by 0.007. The flat lies at −0.920 to −0.810. The folded end rises to 1.700. Across 360 poses the horn clears the two shoulders by 0.00739–0.01646 and 0.00712–0.00951. The rocker rotates 11.90°. The terminal clears the balance by 0.00497–1.10312. The minimum need not occur at full pull because the rim is faceted. The rest of the lever remains more than 2.24 away from the balance.

The tests force the horn 0.020 toward each shoulder, displace the journal 0.022 sideways in four directions and push it 0.012 into the bore floor. Every probe must hit the intended face. Forcing the stop 0.012 toward the balance at full pull must hit only the terminal. The assembly test projects the full width of the exported terminal against the 5.56 nominal rim radius. It includes the leading corner during the pull. A circular pad cannot substitute for the new flat end.

The existing `gears.py` found no intersections or missed flank probes over 17 pairs, 142,016 sampled configurations and 284,032 imposed displacements. It tests the sliding pinion against each engaged gear, independently of the axial selector. Pitch flank checks cannot determine who moved the pinion. The continuity replay found no jumps in 81,000 push-back and 81,000 re-pull samples.

Run from the repository root with the [assembly dependencies](evidence/assembly.py) and SciPy and Pillow for the photographic registration helpers.

```sh
node scripts/moonwatch/evidence/registration.mjs
node scripts/moonwatch/evidence/underside.mjs
node scripts/moonwatch/evidence/continuity.mjs
python scripts/moonwatch/evidence/keyless_registration.py
python scripts/moonwatch/evidence/stop_horn.py
python scripts/moonwatch/evidence/keyless_contact.py
python scripts/moonwatch/evidence/selector.py
python scripts/moonwatch/evidence/gears.py
# Negative control, expected to fail all ten thrust probes
python scripts/moonwatch/evidence/keyless_contact.py --old-toe
# Negative control, expected to fail at the short leg
python scripts/moonwatch/evidence/keyless_contact.py --rigid-return
```

For the horn profile add `--photo /path/to/img-052.jpg` to the stop horn check. For the paired image scores, extract the supplied teardown with `pdfimages -j` into an empty directory using the prefix `img`. Pass that directory as `--photos` to the registration script. Without the PDF, the stored landmark checks still run. To repeat the original projection, save the output of `git show bedce62:public/assets/moonwatch/movement.glb` to a separate file and pass its path as the positional argument.
