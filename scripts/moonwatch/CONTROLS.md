# Reverse panda case and movement checks

This is a photographic reconstruction of reference **310.30.42.50.01.004**. Its visible geometry, display ratios and simulated motions have different levels of support. See [the tooth-count audit](TOOTH-COUNTS.md) for the revised gearing, the correction to stem rotation and the limits of the two audio samples. The [original calibration](README.md) includes the source photos, timing captures and the limits of comparisons with related movements.

| Operation                | What constrains it                                                                                                       | What is still inferred                                                                                                                      |
| ------------------------ | ------------------------------------------------------------------------------------------------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------- |
| Wind                     | Manual winding, 50-hour nominal reserve and a single crown                                                               | Click, stem, winding train, visible spring shape and 107.5 minutes per simulated turn                                                       |
| Set and stop the balance | Stopping the time display when setting, the oscillator position and the going train’s phase                              | Stop lever actuation, exact contact, yoke, pinions and stem travel                                                                          |
| Keep time                | Two 3861 timing samples support six beats per second. The balance makes three full cycles per second.                    | Eight-tooth star, division of the wheel ratios, pallet shapes, lift and impulse timing                                                      |
| Start, stop and resume   | Photographs show the driving wheel, runner, lateral coupling, lever silhouettes, two cam pin positions and fixed screws. | Registration between views, phase between plates, brake and clutch linkage, actuator profiles and travel                                    |
| Record minutes           | The hand takes 30 steps per revolution. A visible bearing constrains the proposed intermediate wheel.                    | Transfer tooth count, tip geometry, jumper and precise advancement interval. The lift begins before twelve. See [the model](REVISION-6.md). |
| Record hours             | A 12-hour register is visible at six. It holds while the going train continues.                                          | Friction spring geometry, brake and reset linkage under the dial                                                                            |
| Return to zero           | Two rear faces act on seconds and minutes. A deeper press drives a dial-side hammer against the hour heart.              | Hidden trip path, spring action, exact heart shapes, lift timing and the separate hour return. The reset lockout is in software.            |

The [service review](SERVICE-REVIEW.md) compares videos of the operating 3861 with stills from disassembly and an 861 service. The operating footage shows two sides of different watches. The relative timing of the brake and coupling remains unknown.

## What moves along the left edge?

Use **Chronograph → Pushers → Follow upper pusher**. Press **Start** and then **Stop**. Watch the teal operating lever slide and turn beneath two fixed heads. The two prongs flank the short gold pawl. The model adds a socket below them. Close the component to see the hammer in front of it. The two colors identify parts in this view only. Use **Movement → Macro** to see the same parts with the plates installed. On the assembled back you can also pick the exposed blade.

The [upright photograph](https://github.com/nmkr321/watchwireco/blob/af83392462460f79659637b1e5cdc50e8784a26b/watch-wire-engine/library/img/speedmaster-310/06.png) shows an opening, a slotted head, a lower pin and the edge of a forked piece crossing that region. The [steel reverse panda](https://github.com/nmkr321/watchwireco/blob/af83392462460f79659637b1e5cdc50e8784a26b/watch-wire-engine/library/img/omega-monochrome-watches-05.jpg) shows how the outer case hides part of this assembly. The long outline includes more than one visible surface. A still photograph does not establish the hidden joint or which piece transmits force.

The same lever appears in the assembled and exposed views. The shoe moves with the lever during a press. In **Exploded → Operating lever**, the shoe stays under the train bridge while the pusher stud, blade and socket lift together. The socket follows a slightly different path from the shoe as the lever turns. The straight face of the pawl approaches one tooth for Start and the other for Stop. The raised pin on the [loose pawl](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/5b/a9/j/o1080060715760513248.jpg?caw=800) bears on the separate blue yoke in the model. The [pusher stud](https://qna.smzdm.com/202212/30/63aec54f001687171.png_e1080.jpg) belongs to the other end of the lever. The yoke covers the notched end of the return spring. The model estimates the hidden angles and contact heights. The cam follows a prescribed turn. The mechanism uses geometry to solve for travel and does not calculate force, friction or preload.

In [the operating 3861](https://www.youtube.com/watch?v=j0BzS9nggaw&t=239s), the bright pin on the blade moves about 16 pixels along its guide. The local scale is approximately 17.5 pixels per model millimetre. We use 0.90 for the full upper stroke. At 239.25–239.33 the blade is already about halfway in while the cam pin barely moves. At 243.48–243.60 the corresponding fraction on Stop is closer to a quarter. The model fits the position of the blade to the cam separately in each direction. The animation stretches the motion for inspection. The exact pickup instant, clearances under the heads and first movement of the cap remain estimates.

The curved return spring follows the rim. [With the hammer installed](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/f9/fd/j/o1080086415760513238.jpg) the yoke overlaps both ends. [Removing the yoke](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/47/47/j/o1080086415760513245.jpg) exposes the eye and hook. The [loose part at lower right](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/5b/a9/j/o1080060715760513248.jpg) shows the two lips. The rendering estimates height and the contact under the yoke. The yoke pin moves inside the concave end. The span bends at fixed segment lengths while the mounting eye stays put. In the exploded view, lift the yoke past the top of the leaf to see the unloaded shape. The fixed root, contact clearance and bending stiffness distribution are modeling choices. The thinner U-shaped spring behind the outer guide operates the hammer catch separately.

The loose lever in the [SMZDM parts layout](https://post.smzdm.com/p/az667xpr/) has two rectangular slots and a continuous face around the bend. The [installed lever](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/47/47/j/o1080086415760513245.jpg) covers both guides. The model rounds the slot corners and sizes each opening for the full stroke. The thickness and depth of the socket underneath the notch are estimates. The separate lower stroke is 1.19. Both guide screws stay fixed as the blade moves past them. The visual check uses the straight photograph at 730 pixels with its upper stud at (74,240), bore at (53,327), guide heads near (77,398) and (194,481) and lower pin near (108,473). Ray tests also check the exposed section above and below that head, the lower surface of the balance well, the right adjuster shoulder and the return edge of the cock. The fourth wheel hub fits within the collar because the taller default hub fouled a tooth on the intermediate wheel. The hidden collar dimensions are estimates.

**Does the pawl need a socket?** [The export test](evidence/operating_guides.py) removes only that underside surface in memory. Across 1,052 samples and 144 distinct relative poses, the remaining lever clears the pawl by 0.084 model mm. The raised pin stays at least 0.45690 away. With the socket present the web comes within 0.0088911–0.0088916. A virtual 0.012 displacement toward the saddle catches the web in every pose, while the reverse displacement releases it. The bare lever misses both times.

This rules out simply deleting the only modeled thrust face while keeping this stack. The loose parts in DTK 13 do not establish a separate cup. Treat this surface as an inferred part of the lever. A different blade underside or pawl height could provide the actual drive. An edge-on view of this interface is still needed.

The [861 service at 5:05](https://www.youtube.com/watch?v=PxaIw-LHwQw&t=305s) shows a check for free motion under two screws. The [3861 at 1:27](https://www.youtube.com/watch?v=gJDGvSYPijA&t=87s) shows the lever with the hammer removed. The model’s hidden joint, travel and spring action remain estimates.

## Case and sapphire

The steel side view below shows a narrow pusher stem, a broad flat cap with a polished rim and a recessed crown between the guards. The model now uses single caps and a scalloped crown with a raised Ω. About twelve scallops appear on the visible half, so the model uses 24 around the rim. The exact count, radii, stroke and guard clearance remain estimates. Choose **Explore → Crown side** to see the cap and crown profiles.

Use **Explore → Camera → Left side** or **Crown side**. Under **Display settings**, turn off **Case** to hide the bezel, case band and lugs, caseback ring, and fixed pusher sleeves. The crown and pushers still work. In **Exploded**, their layer becomes **Crown and pushers**. Choosing **Twisted lugs** or **Exhibition caseback** under **Inspect** shows the case again.

**Front crystal** and **Rear crystal** work independently of the case. The viewer remembers all three switches as you flip the watch or change tabs. The front sapphire has a dome. The rear window sits in the engraved ring. The viewer models reflections and omits optical refraction.

The [side profile](https://github.com/nmkr321/watchwireco/blob/af83392462460f79659637b1e5cdc50e8784a26b/watch-wire-engine/library/img/omega-monochrome-watches-03.jpg), [front](https://github.com/nmkr321/watchwireco/blob/af83392462460f79659637b1e5cdc50e8784a26b/watch-wire-engine/library/img/omega-monochrome-watches-04.jpg) and rear photo below guide the asymmetric guard, twisting polished bevels and brushed flanks. The [secondary reference notes](https://github.com/nmkr321/watchwireco/blob/af83392462460f79659637b1e5cdc50e8784a26b/watch-wire-engine/queue/posted/2026-11-27-1430-the-reverse-panda-moonwatch-10-400.json) give 42 mm and 13.54 mm. The 20 mm opening and 47.50 mm lug span are estimates from the front image and [the related .002 catalogue dimensions](https://github.com/VinayakMokashi/lug-to-lug/blob/76e547aca83a2454fda18ed5ca32f05cb758a28e/data/catalogue/published.csv). Exact chamfers, bore depths, sapphire thicknesses and the sectional dimensions of the .004 remain unverified.

The [straight caseback image](https://github.com/nmkr321/watchwireco/blob/af83392462460f79659637b1e5cdc50e8784a26b/watch-wire-engine/library/img/speedmaster-310/06.png) gives a second view of the button profile. Use the 1600 × 2000 image at native size. The bracelet spans about 504 pixels at the nominal 20 mm lug gap. Starting near (800,988), sample outward along the upper pusher axis at 0.431 radians above left. The cap reaches 594 px. Five pixels beyond each end of its flat face the neighboring shoulders reach 540 and 542 px. That leaves about 53 px of projection. At 25 px per model unit the earlier silhouette gave 32 px and the revised silhouette 51 px. The cap moved 0.75 units outward. Diameter first increased from 4.24 to 4.70. The [later two-view fit](SERVICE-FIT.md) brings it to 4.916, with clearance through the full press. The opening through the shoulder shows the collar. Both rods keep their original working ends. Camera angle, case variant and the scale from the bracelet limit precision.

The dial has an [applied Ω](https://www.timeandwatches.com/2026/07/omega-speedmaster-moonwatch-black-and-white-review.html). The crown shows a raised signature in the side photo. The model uses one beveled outline on both surfaces. The heights of 0.14 on the dial and 0.175 on the crown are estimates.

The exported envelope measures **42.00 × 47.50 × 13.54** in nominal millimetres, excluding the controls. Rays intersect all four inner faces at 10.00 from center and each blind socket at 11.36. The geometry test also checks for both metal finishes and separate transparent lenses.

## Follow the six hands

Choose **Hands** or select a hand on the assembled dial in **Explore**. The highlighted pipe represents its output axis.

| Display                    | Modeled path                                           | Rate                                       |
| -------------------------- | ------------------------------------------------------ | ------------------------------------------ |
| Center minute              | Center wheel → friction-fit cannon pinion              | One turn per hour                          |
| Center hour                | Cannon pinion → compound minute wheel → hour wheel     | One turn per 12 hours                      |
| Small seconds at nine      | Center → third → fourth wheel                          | One turn per minute                        |
| Center chronograph seconds | Fourth-wheel shaft → driving wheel → coupling → runner | One turn per minute when engaged           |
| Elapsed minutes at three   | Runner finger → transfer → minute counter              | One of 30 divisions per turn of the runner |
| Elapsed hours at six       | Barrel → friction pinion → hour recorder               | One turn per 12 hours of timing            |

The small-seconds hand takes motion from the fourth wheel. It does not drive the hour and minute hands. The sweep hand and the minute-indexing finger share the runner. The hour recorder has its own pinion. During reset it back-drives the pinion against the friction spring. The barrel continues normally.

## Tachymètre

Use the front photograph below. Take the 600 × 600 crop at (110,185), enlarge to 860 × 860 and use (429.5,430) for center. Label positions are manual picks in that frame. All 25 numbers are upright, with an arc for the title, a dot above 90, a stroke at 95 and an unnumbered dot at 450. Dots and ticks use the reciprocal scale. For one unit traveled in _t_ seconds the speed is 3600 / _t_ units per hour. The chronograph hand should point to **120 at 30 seconds**, **90 at 40** and **60 at 60**. The numerals sit to the side of their dots. The bezel is fixed.

## Seeing where power comes from

**Crown → Mainspring** opens the live barrel (`?view=page&detail=mainspring`). **Wind crown** turns the stem and ratchet. The mint mark follows the inner end on the arbor. **Run down** advances the same movement at five simulated hours per second. The orange mark follows the outer end on the drum. At zero reserve the train and chronograph runner stop. An already released minute finishes its step. Wind again to resume.

The initial preload represents 36 hours. The model uses a 14-tooth winding pinion, a 43-tooth crown wheel and a 56-tooth ratchet. The [projected tooth roots](REVISION-67.md) favour 43 over 42, with the count still provisional. One turn of the crown rotates that wheel by 14/43 of a turn. Its count cancels out of the overall 14/56 ratio because the same intermediate wheel receives and transmits the rotation. The square at the center of the ratchet fits the arbor. The arbor and screw turn with the ratchet while the bored cover follows the drum. Only completed travel adds wind. One crown revolution winds the arbor a quarter of a turn. Each half-swing releases half an escape tooth. Working back through the five meshes gives 154,800 releases per barrel revolution. The difference between wound arbor turns and released barrel turns sets the spring shape. The beat rate is prescribed. Running the chronograph increases the estimated load and reduces work available for the impulse. The clock keeps its prescribed rate within that torque margin.

The two packed regions have a pitch of 0.1225 model mm. A smooth bend spanning 2.25 turns transfers the strip between them. The model solves for the position of that bend to preserve strip length. Over the nominal reserve the drum makes 300/43 turns with the proposed 86 to 12 pair. At zero reserve the model starts with 14.5 turns. The [open barrel comparison](MAINSPRING.md) checks the outer twelve ridges on both sides. The state of wind in the footage, strip dimensions, hook positions and exact bend are uncertain. There is no spring torque or friction solver.

Choose **Follow the gears** from the open barrel or **Escapement → Gear train** (`?view=page&detail=train`). Expand **Gear ratios and rates** for the speed of each wheel. **Impulse** and **Balance spring** keep the labels steady during playback. Pause or choose a phase to see the impulse path or spring position. Choose **Lock** twice to compare the entry and exit jewels.

In **Hands**, **Rate · Escape wheel** traces the six beats per second back through the train to the branch that sets the hand’s speed. **Power · Mainspring** follows the drive from the barrel. The selection applies to all six hands and stays in place when you switch hands. Select a row in the table to highlight the part and read its rate and role. The mainspring has no fixed rotation period. Expand **Compare all six hand drives** to see where the paths branch.

Two hands can share an axis without one hand moving the other. The rear train carries small seconds and the front motion works divide the minute rate by twelve. The chrono minute counter takes one step per lap of the central runner. The hour recorder has a separate drive from the barrel. The model releases its brake on Start while the lateral clutch travels. The relative timing is an estimate.

In **Hands → Elapsed minutes**, choose **Pause on the next minute step** to stop playback with the tooth halfway past the jumper. **Finish the step** advances to the next mark. If the tooth has already passed halfway, only the finish is still ahead. The control waits for the clutch to engage and stays unavailable while a pusher command is queued.

**Pause** freezes the whole movement. **Stop** leaves the watch running. When the coupling separates, the finger holds a tooth that has reached at most half a step. Beyond halfway the jumper spring finishes the step while the sweep stays still. This also applies when the crown stops the balance or the reserve runs out. The model uses the remainder of one beat for this motion. The actual spring timing is unknown. On restart the finger catches up without advancing the minute hand twice.

During **Reset**, the **Brakes** view shows **Resetting** until the rear hammer seats on the seconds and minute hearts. The dial-side hour hammer reaches zero later.

## Sharing a view

Copy the URL to share a tab, an exploded layer or a step in a hand’s trace. The link also remembers which side is facing you, whether the setting spring is lifted, the runner view and the selected reset cams. It omits the clock, camera position and replay progress.

- `?detail=hands&hand=minute&from=mainspring` opens the minute hand’s power path. Use `from=escape` for the rate path. The other hand IDs are `hour`, `second`, `sweep`, `minutes` and `hours`.
- `?detail=hands&hand=hours&from=mainspring&wheel=hourClutch` goes straight to the slipping drive.
- `?detail=hearts&side=hours` shows the hour reset.
- `?detail=layers&layer=balance` separates the layers around the balance assembly. Use `layer=all` to see the whole stack without an extra gap.

Add `&view=page` to open the full page.

## Try the viewer

Select the crown in **Explore** to open **Crown**. The controls along the bottom of the viewer switch from winding to minute adjustments when you pull the crown. In **Chronograph**, the same space holds the live pushers. These controls stay visible in the enlarged view. The speed selector and play button control the simulation. **Start**, **Stop** and **Reset** operate the live chronograph. **Hammer lift** and **Reset cams** replace the pushers with replay controls. The examples run independently of the live chronograph. Select **Pushers → Linkage** to return to it.

Open `/experimental/moonwatch/` in a WebGL 2 browser. The downloaded HTML version has its own copy of the model. Open that file in a browser after downloading it. The GLB alone contains static solids, including the hidden teaching sections. Use the viewer for the dial lettering, cutaways and motion.

1. Choose **Explore → Dial → Separate dial**. Drag the separation slider. The hands, black upper plate and white lower plate move apart along the same axis. Choose **Join dial** to check the alignment.
2. Choose **Crown → Wind crown**. The crown and stem drive the winding pinion. The crown wheel transfers rotation to the ratchet on the barrel arbor. Watch the click and inner turns of the spring. **Wind fully** winds to the nominal 50-hour ceiling. On release the ratchet can return to the previous tooth until the [click catches](CLICK-CAPTURE.md) just before the next whole pitch. The held reserve can be up to 7.68 minutes below the ceiling before running losses.
3. Choose **Pull crown to set time**. The setting lever moves the yoke. The sliding pinion shifts away from the winding pinion and into the setting train. The oscillator and small seconds stop. Use the minute buttons to turn the hands in either direction. Choose **Show dial** to check the result and **Push crown in** to resume.
4. Choose **Chronograph → Pushers**. For a slow view select **0.1×**. You can press the caps, the labels beside them or the buttons. The upper pusher moves the lever and tips the pawl. The cam switches the brake and clutch, then stays indexed when the pusher springs back. Press again to stop. The lower pusher releases the hammer onto two heart cams. Reset is locked out while the chronograph runs. Press Reset at zero to move the bolt and hour hammer again. The two rear hearts stay seated. See [reset timing](REVISION-68.md).
5. **Chronograph → Clutch → Teeth** shows the engagement gap. **Show dial** lets you operate the same pushers from the front.

6. Choose **Explore → Inspect → Crown and stem → Exploded** to separate the crown, stem, pinions, yoke and setting lever. Choose **Inspect → Balance stop** to see the bent end of the stop lever beside the balance. Pull the crown, then push it back in. Stopping the stopwatch with the upper pusher leaves the balance free.
7. Choose **Chronograph → Pushers → Inspect switching cam**. On **Start**, follow the red index on the two plates around the fixed screw. The long lever rocks around its own pivot. Select **Follow the lever** to see the nose, cam and fixed screw. The return of the upper pusher leaves the cam indexed. **Stop** switches it back.
8. Choose **Chronograph → Reset cams → Play reset**. Drag the slider or jump between the four stages. This seven-second replay uses an independent example. Your stopwatch keeps its own state.

## Why the hands return to zero

Each heart is fixed to the same shaft as one elapsed-time hand. The replay highlights both in gold. A fixed red marker shows the zero angle. A white dot turns with each shaft.

| Stage   | What to watch                                                                                                                                                                                |
| ------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Held    | The clutch is open and the brake holds the central runner. The sample reading is 3 hours 8 minutes 18 seconds.                                                                               |
| Release | The lower stem slides the catch away from the hammer. The brake lifts so the seconds wheel can turn.                                                                                         |
| Turn    | Two flat hammer faces approach the hearts. Pressure on a curved flank acts off center, rotating the heart and its hand. The two shafts can move different distances and in either direction. |
| Zero    | Each face reaches the low seat on its heart. The two white dots align with the red markers. The pusher returns. The hammer stays down until the next Start.                                  |

The reset does not count backwards through the elapsed time. The shape of each heart determines where it stops. Choose **Elapsed hours** and select **Trip**. At this point both rear faces are seated and the hour hand at six still reads just over three hours. Switch between the two sides without moving the slider. **Press** moves a second hammer against a third heart, and **Zero** shows the seat. Move the slider to the end to see that hammer withdraw. The replay shows one limiting case, with the minimum slide travel needed to turn the hour hammer. The rod reaches the folded slide at 48% of the estimated stroke. The slide presses against the curved heel, leaving the hammer pin to lift the lock before the hammer turns the heart. On release, the heel pushes the slide back until the hammer stops. The rod continues outward, leaving room for the slide to move farther. The bridge hides where the real slide rests and what finishes lifting the hammer.

### Which way does each hand turn?

The replay and live Reset use the same contact calculation. While there is a gap, the hand stays at its stopped reading. The two rear pads pivot together. A separate hammer turns the hour heart. The angle of each face when it can first touch the highest point of a heart decides which flank brings that hand home.

On the minute counter the dividing line is about 184.09°. At 15 minutes the hand sits at 180°. Choosing the return direction at 180° used to leave the transfer wheel half a turn out of step. Now the hand and transfer wheel use the same dividing line. The hour drive also keeps track of the turns its pinion has made, including after another Start.

![At Reset the hour drive keeps its mark, and reversing a partial crown pull keeps the same tooth.](evidence/reset-crown.png)

In **Chronograph → Brakes → Hours**, choose 900×, start at 0 s, stop at 28 s and press Reset at 28.7 s. Watch the marks at the instant of the press, before the hammer reaches the heart. The relative angle stays at 9.0°. The lower row shows a separate check on the crown. At 60×, start with 36 hours of reserve, pull at 2.45 s and push back at 2.53 s. The stem now keeps the same tooth when you reverse direction partway through a shift.

### Why 6 hours 10 minutes matters

The hour hammer is still tilted by 6.42° at the first possible contact. The hand can therefore be past six and still return toward six. The dividing line lies near 6 h 12 min 50 s. At 6 h 10 min, the old calculation jumped nearly 27° across the top of the heart.

![Hour hand near the start of its return. The revised path follows the near flank at 6 hours 10 minutes.](evidence/hour-contact.png)

Near the top, successive corners of the 144-point outline can each give a local maximum. The solver now follows the tangent to the curve that defines those vertices. At the 120° vertex it rejoins the polygon and follows the original facets down to the flat seat. Over 18,107 poses, the largest gap between the moving heart and the exported hammer was 0.000336 model mm. The ideal return is still very steep near the high point. The model omits impact, inertia and spring force.

Run the optional [continuity sweep](evidence/continuity.mjs) locally with Node 24. It reads the clock from the current directory. For a comparison with the original clock, set `$BASE` to a checkout of [f6748c1](https://github.com/aclyx/alexleung.ca/commit/f6748c1bb16e3897840b291a5e9e8ede497dce9e) and run these commands from the revised repository root.

```sh
probe="$PWD/scripts/moonwatch/evidence/continuity.mjs"
(cd "$BASE" && node "$probe")
node "$probe"
```

The two runs cover 196 direct and queued hour resets, all 30 minute readings, 54 stops near minute changes and 162,000 crown reversals. The number of jumps fell from 174 to zero for the hour pinion, from 1 to zero for the minute readings, from 18 to zero near minute changes and from 674 to zero for the crown. The cases deliberately include difficult positions. Their frequency says little about how often someone using the controls might see a jump.

## Steel reverse panda caseback

The [rear photograph](https://monochrome-watches.com/app/uploads/2026/01/Omega-Speedmaster-Moonwatch-Black-and-White-Steel-Reversed-Panda-Dial-2026-Review-5.jpg) is image 5 in [MONOCHROME’s January 2026 reverse panda review](https://monochrome-watches.com/2026-omega-speedmaster-moonwatch-black-and-white-reverse-pand-dials-steel-or-moonshine-gold-price-review). I examined the [2100 × 2100 copy](https://github.com/nmkr321/watchwireco/blob/af83392462460f79659637b1e5cdc50e8784a26b/watch-wire-engine/library/img/omega-monochrome-watches-05.jpg) and checked its [source metadata](https://github.com/nmkr321/watchwireco/blob/af83392462460f79659637b1e5cdc50e8784a26b/watch-wire-engine/library/index.json). The photo shows the steel model with the crown at the top. The app puts the crown on the left. The original A and B references below still guide the underlying bridge shapes.

Reading clockwise from the upper left, the six groups are **THE FIRST WATCH** / **WORN ON** / **THE MOON** / **CO - AXIAL** / **MASTER** / **CHRONOMETER**. All face outward. The six recesses and type share one angular offset. Type size, spacing, steel and recess depth are approximations. The review sample’s lug markings, including its sample designation, are outside the modeled ring.

To repeat the fit, scale the full image to 1100 × 1100 without a crop. The centers of the recesses starting near twelve are (519,248), (794,352), (823,617), (593,778), (330,679), (274,420). Fit their affine projection to six points spaced 60° apart. Unproject the line between the minute and drive pivots into that coordinate system. Its angle gives approximately −7.3° of caseback rotation relative to the stem axis. A joint perspective fit of the six recesses and seventeen movement landmarks gives approximately −5.5° and a recess radius of 16.84 model units at a nominal height of 5.5. The current cuts use −5.6° and a midpoint radius of 16.8. Another screwed-down back may stop at a different angle.

For the movement, `verify.mjs` uses a **separate** least-squares affine fit on the minute pivot (555.5,415.5), drive (557,624), balance cock screw (750,437) and switching cam (403,518). The other 13 landmarks have an RMS error of **22.85 per 1000** across the aperture. The largest is **33.28** at the lower left screw. The upper right screw differs by 20.32, the coupling by 6.94, hammer pivot by 25.40 and brake screw by 20.07. The oblique view introduces parallax, particularly between the bridge tops and lower screws. These differences include both registration and model error. They preclude a claim of exact agreement.

### Two distinct positions of the switching cam

There is a small circular pin below and to the left of the slotted pivot screw. It is useful because its position relative to the screw reveals the orientation of the top plate. Different watches have different screw slot angles. Comparing those slots across watches would give a misleading travel estimate.

- In the [straight assembled 3861 view](https://github.com/nmkr321/watchwireco/blob/af83392462460f79659637b1e5cdc50e8784a26b/watch-wire-engine/library/img/speedmaster-310/06.png), crop 730 × 730 at (435,608). The screw center is at approximately (354,595), the pin at (338,633). Measured clockwise from the right, the bearing is 112.8°. The reverse panda photo, rotated to put its stem at the left, shows a similar pin position.
- In the [uncased 3861 view](https://github.com/nmkr321/watchwireco/blob/af83392462460f79659637b1e5cdc50e8784a26b/watch-wire-engine/library/img/speedmaster-310/04.jpg), crop 520 × 450 at (345,335) and view at 2×. The screw center is at (510,698), the pin at (470,734). The raw bearing is 138.0°. Correcting the vertical foreshortening by approximately 1.1 to 1.2, based on the apparent screw aspect, gives about 133° to 135°. The [oblique view](https://github.com/nmkr321/watchwireco/blob/af83392462460f79659637b1e5cdc50e8784a26b/watch-wire-engine/library/img/speedmaster-310/02.png) also shows the stepped plates and the lever beside the pin.

The model uses a **21.5°** change. `verify.mjs` measures the exported pin in both states and on return. The red index is a visual aid. The estimated pin positions are independent of its color and length.

The two photographs alone leave the assignment provisional. The first view has the coupling jewel at x ≈ 455, a little to the drive side of the runner–drive midpoint (365 + 536) / 2. The second has it near x ≈ 646, close to (527 + 764) / 2. The model puts the first pose at rest and the second in run. These are separate static views, with different perspective and layer heights. They cannot demonstrate meshing, prove the direction of a cycle, establish relative motion between the plates, or measure elapsed switching time. The model moves both plates together. The cam swing and the much smaller clutch-arm swing are different quantities.

### Measuring the cam pin in three photographs

The second measurement uses the dark circular rims around the screw and the smaller pin, independent of the 3D mesh. Download the [upright PNG](https://github.com/nmkr321/watchwireco/blob/af83392462460f79659637b1e5cdc50e8784a26b/watch-wire-engine/library/img/speedmaster-310/06.png), [uncased JPEG](https://github.com/nmkr321/watchwireco/blob/af83392462460f79659637b1e5cdc50e8784a26b/watch-wire-engine/library/img/speedmaster-310/04.jpg) and [steel reverse panda JPEG](https://github.com/nmkr321/watchwireco/blob/af83392462460f79659637b1e5cdc50e8784a26b/watch-wire-engine/library/img/omega-monochrome-watches-05.jpg). Run `python scripts/moonwatch/evidence/cam_pin.py speed06.png speed04.jpg mono05.jpg` with the three originals in that order. The script requires NumPy, SciPy and Pillow and checks the input hashes.

The method fits an ellipse at each rim from local minima on 96 rays. It maps the larger ellipse to a circle, applying the same local transformation to the pin vector and to the approximate line from minute counter to driving wheel. The angle increases clockwise from this line. The script takes the median of nine combinations of smoothing and radial search width. These estimates supersede the rough pin picks above.

| View                | Raw bearing | Local correction applied | Opposing one-pixel shifts |
| ------------------- | ----------: | -----------------------: | ------------------------: |
| Upright assembled   |      114.1° |                   114.7° |              111.9–117.5° |
| Steel reverse panda |      109.9° |                   112.3° |              110.0–114.6° |
| Uncased             |      138.9° |                   135.7° |              131.6–140.0° |

Shifting the two centers one native pixel each in opposite directions tests sensitivity to picking the centers. The intervals omit distortion, parallax, tilt between the pin and screw, and errors in the reference direction. They are sensitivity ranges, not confidence intervals. The three photographs show two distinguishable orientations even under this perturbation. The differences of about **21°** and **23°** support the scale of the **21.5°** modeled cam rotation. The photographs do not establish the order of the states. A separate lever and pivot carry the coupling wheel. The new estimate below comes from the displacement of its jewel.

### Comparing the coupling at rest and in motion

Run `node scripts/moonwatch/evidence/clutch.mjs`. The resting reference is the 730 px upright crop above. The running view comes from the [3861 caseback sequence](https://www.youtube.com/watch?v=HC_RMsbyOpQ&t=12s), near 0:13, at 1026 × 577. The script records manual center picks in each image. In the moving view the pin lies about 134° clockwise from the runner–drive line. That puts the running movement near the high-angle cam position.

Register the running frame to the upright crop using the runner, drive and one fixed screw. Measure the change in the drive-to-coupling bearing in that plane. The cam screw gives **2.15°**, the brake screw **1.86°** and the hammer screw **2.44°**. The model uses **2.1°** of bearing change from the driving wheel. This gives **1.112°** of yoke rotation about the separate split pivot. It preserves its engaged gear spacing. The cam indexes as the operating lever presses in. The carrier swings after a short take-up and settles before the pusher returns. Stop reverses the carrier motion. The phase offsets and 0.2 s display interval are illustrative.

Moving each coupling pick by one pixel independently gives **1.28–3.03°** for the cam registration, which includes the earlier 1.6°. The other centers, parallax, viewing angle, height differences and possible differences between watches introduce further uncertainty. This compares two endpoints in different images. A fixed macro view of one movement through a press is still needed to measure the stroke and its timing.

### Contact and caseback comparison

The straight view shows an aperture beside the runner where the previous model had a screw. The oblique uncased view confirms the opening. The revised bridge has a through-hole at (434,458) in the 1000-unit window plane. A ray through its center checks that no cap remains. The hammer has a gold collar, the runner has an asymmetric pierced web, and the left blade and short reset piece pivot separately. The assembled rear view includes the two hammer faces beneath the bridge and excludes the teaching rods and red index. Use **Pushers** for the proposed concealed path.

For the straight photo use the 730 px crop above. Put the two register axes at (194,371) and (537,371), map the midpoint to (500,500) and scale by 502/343. The eight control landmarks in `verify.mjs` give RMS **9.78 per 1000**. The upper pivot changed from (98,517) to (78,540) and its residual fell from 30.27 to 0.54. This is a fit to an input, not independent validation. The largest remaining difference on this view is the lower left pivot at **16.69 per 1000**. The independent reverse panda comparison above remains the more conservative check.

In the previous reconstruction, a second fork used the same component name as the long visible lever. The old animation also left a varying gap between the lever nose and cam. I removed that fork and fit the remaining nose against the two-plate contour. The word _follower_ describes this modeled contact. The exact function and preload of the real lever need a service diagram or footage. The upper operating pawl and the visible follower are different parts.

The simulation uses the shared lower cam outline to find the first contact of the modeled operating stud. For the opposite lever, regenerate 41 contact angles with `python scripts/moonwatch/evidence/assembly.py --follower`. A 401-position sweep measures a visual gap from 0.00066 to 0.00465 model units. The pawl clearance across 360 control poses ranges from 0.00985 to 0.01211. A positive clearance keeps the rendered surfaces distinct. The mechanism prescribes the cam angle and actuator timing. It does not solve torque, backlash, impact or elasticity.

## Front reference

The [product photograph](https://github.com/AVisiION/SEENET_GroupC/blob/0f89e75d9da68b7c9c78f9737a1e46c91cf1f9e6/MEDIA/Watch/l2.png) appears in a [retailer-style listing](https://github.com/AVisiION/SEENET_GroupC/blob/0f89e75d9da68b7c9c78f9737a1e46c91cf1f9e6/HTML/luxury.html) as reference **310.30.42.50.01.004**. A [second catalogue](https://github.com/andy922200/watch-index/blob/2624536d1a2a902ac1a6ecad9396224d64072025/data/catalog/omega-catalog.json) also identifies this reference. The earlier measurements of the sapphire **310.30.42.50.01.002** used for the bridge profiles are in [README.md](README.md).

For the 820 × 1100 source, use a 650 × 590 crop starting at (150, 185). Set the hand stack at (259.5, 300.5). One distance of 93.7 pixels corresponds to 6.777 model units. Mirror the X coordinate when looking at the dial. The model uses the original fourth wheel, minute counter and hour recorder as the three register axes.

| Position                 | Photo center in crop | Projected model center | Difference in pixels |
| ------------------------ | -------------------- | ---------------------- | -------------------: |
| Small seconds, 9 o’clock | 165.8, 300.4         | 165.8, 300.5           |                 0.10 |
| 30 minutes, 3 o’clock    | 353.1, 300.5         | 353.2, 300.5           |                 0.10 |
| 12 hours, 6 o’clock      | 259.5, 394.6         | 259.5, 394.2           |                 0.40 |

On the 30-minute register, the marks beside **10** and **20** have the width of the five-minute divisions and the length of an ordinary division. Compare the strokes on either side of each number. The model uses 1.54 and 1.02 artwork units for the wide and narrow strokes. Both are 13.65 units long at these positions and their neighbors.

The white register radius measures about 62.3 pixels. The model cuts openings of radius 62.65 and adds a fine metal rim. The step and minute track radii are 171 and 205 pixels. These are fits to the image used to construct the dial. The differences describe projection agreement only. Perspective, reflections and the crystal affect the measurements. The cutout construction, plate depths, type, finishes, crown, case band and button dimensions are estimates. No factory drawing or disassembly of the reference establishes these dimensions.

## Motion and evidence

The model starts with 36 hours left for the winding demonstration. Each simulated full turn adds 107.5 minutes of nominal reserve up to 50 hours. This is a [teaching ratio](REVISION-9.md). Pulling the crown preserves the beat phase. Setting changes the displayed time without changing the reserve or the stored chronograph reading. Changing tabs pushes the crown back in.

The [watchmaker's diagnosis guide](https://github.com/peterhudson/timegrapher/blob/360c9b98f4d379ce58be3d1af7578ddff5bc4510/skills/watchmaker/references/diagnosis.md) describes brake, hammer and heart checks. A [separate chronograph demonstration](https://github.com/SMMousaviSP/horologylab/blob/f7200146d327b1f4170113e7e111b9285d722e47/09chrono.js) illustrates the general hammer and heart principle. Its column wheel is a different switching design. The [Lemania 1873 record](https://github.com/MikeDM16/m_watch_collection/blob/244d3b26e5975e2dd37b7716aa7811150fd0892e/src/app/data/movements/Lemania/Lemania_1873_17_Jewels.tsx) gives related cam chronograph context. These are secondary references.

The [3861 service sequence](https://ameblo.jp/t-watch-blog/entry-12959707282.html) shows a bent seconds-stop lever, its pivot and two horns beside the pinions. In the [model](KEYLESS-AUDIT.md), pulling the crown rotates the setting lever. The yoke shifts the sliding pinion and the groove guides the narrow horn of the stop lever. Its upturned end swings toward the balance rim. At full pull the balance and going train stop with a small display gap. The horn fit, bend height, exact contact and 0.32-second pull are inferred. The photos do not show a continuous crown stroke or the spring flexing.

The photos do not establish the hidden perpendicular gear interfaces, the precise contact profiles or the complete path from each pusher. The cutaways expose the proposed connections. A press and release take 0.58 seconds at 1×. The motion takes ten times as long at 0.1×. The original [clutch audit](AUDIT.md) explains the estimated clutch travel.

## Repeat the checks

From the repository root, use the project's Node and Yarn versions.

- Run `yarn moonwatch:build` to regenerate the GLB. Run `node scripts/moonwatch/verify.mjs` to read back the plate edges and shaft pivots, project the three registers, count gear teeth and check the existing caseback landmarks.
- Run `yarn jest --runInBand --watchman=false src/features/moonwatch` for the time, gearing, crown and pusher tests. Run `yarn test:e2e:moonwatch` for the [detailed browser interactions](../../playwright/tests/moonwatch/mechanics.spec.ts).
- Run `python scripts/moonwatch/evidence/assembly.py` with NumPy, SciPy, trimesh and python-fcl. The [mechanical review](MECHANICAL-AUDIT.md) maps all 103 exported groups. Group 057 is the teaching scale.

Run `python scripts/moonwatch/evidence/train_clearance.py` to sweep both meshes at the intermediate bearing. The [power-path check](evidence/power_path.py) isolates each driving rim and driven pinion, measures their common height and brackets both tooth flanks under imposed motion.

The assembly sweep checks 3,570 main pairs in 481 poses. A second sweep checks the controls and their neighbors in 360 poses. [All pairs](evidence/all_pairs.py) covers all 5,151 pairs of the 102 groups with physical content, including the proposed cutaway hardware. Triangle surface checks can miss containment, interference between samples or shader deformation. See the section contact list in the log, especially the stem, yoke, ratchet, pusher rods and hammer.

With the engraved bridge installed, the test sweeps 60 additional pairs in 177 start, stop and reset poses. The minimum clearances at the hammer faces and brake bearing are 0.010 and 0.005 model mm respectively. The operating yoke clears its guides by 0.012. At zero the lower pusher rod comes within 0.00711 of the slide. The rod separates as it returns. See the [chronograph review](CHRONOGRAPH-AUDIT.md) for the other contacts, bridge seating and limits of these poses.

The previous model had intersections at four interfaces. I adjusted the two pallet positions, impulse stone height, roller pin, fork direction and the transfer finger’s reach and phase. Each of these interfaces also has a 721-position sweep, over one balance cycle or one revolution of the runner.

| Model surfaces             | Closest approach in the sweep |
| -------------------------- | ----------------------------: |
| Escape wheel and fork      |                       0.01016 |
| Escape wheel and roller    |                       0.00617 |
| Fork and roller            |                       0.00700 |
| Finger and minute transfer |                       0.00212 |

The stop tip to rim gap measures 0.90344 before the pull, 0.00219 with the crown out and 0.90383 after release. The two hammer faces reach zero distance to their hearts and stay there after the pusher returns. At 0.1 seconds into Start at 1×, their gaps measure 0.866 and 0.926 model units. These are geometric measurements of the exported solids, not production tolerances. The small positive gaps do not establish actual mechanical engagement.

## Assembled chronograph

Open **Chronograph → Clutch → Full movement → Display settings** and turn off **Rear crystal**. Three steps on **Zoom in** fill the short side of the viewport with the mechanism. The same view is available in **Explore → Movement**. Turn off **Case** in either view to hide the rear ring while keeping the bridge in place. Press **Labels** to restore the callouts, or use **Explore → Inspect → Under the bridge** to lift the engraved upper plate. Selecting a component directly on the assembled watch leaves that plate in place.

Use the [straight view](https://github.com/nmkr321/watchwireco/blob/af83392462460f79659637b1e5cdc50e8784a26b/watch-wire-engine/library/img/speedmaster-310/06.png), the [uncased angle](https://github.com/nmkr321/watchwireco/blob/af83392462460f79659637b1e5cdc50e8784a26b/watch-wire-engine/library/img/speedmaster-310/04.jpg) and the reverse panda review photo above. They show the following features.

| Region             | What changed                                                                                                                                                                                                         | Remaining uncertainty                                                                                                                                                         |
| ------------------ | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Central runner     | A broad web, round hole, curved opening and thin rib replace six equal spokes. A lower seat and small bright pins are visible through the openings. The extra screw on the web is gone.                              | The hidden extent of the web and the lower stack are inferred. The [short gold arc](TOOTH-COUNTS.md#the-partially-covered-rim) is treated as the edge of the center wheel.    |
| Reset              | The upper wing has an opening over the recessed screw. The curved heel clears the short reset piece. Both faces stay under the bridge when assembled and follow the hammer during a live reset.                      | The reference does not resolve the entire underside. The heart contact calculation still prescribes the return.                                                               |
| Switching          | The operating blade has an open bore and raised stud. The brake pivots under a stationary head. The long lever has an upper shoulder and end stud. Separate curved supports, a lower leaf and the stop sit below it. | These silhouettes do not establish spring force, concealed connections or the switching sequence. The fixed leaf profiles do not simulate flexure.                            |
| Coupling and train | The cap, jewel seats, exposed plate edges, balance well, fittings and fasteners follow the visible layers.                                                                                                           | The shafts retain the existing clutch travel. The upper bridge position differs between the references. The reading A429143 on the balance cock belongs to the review sample. |

The checks place the hammer, both feet and the brake in the viewer’s zero pose before casting 37 rays from the rear through the exported solids. A separate ray from inside the brake shoe checks that it reaches the arm. The measured gap between the brake assembly and runner is 0.0700 model units while clear and 0.0016 at the sampled stop. They check which surfaces are actually visible, including the open holes, the absence of brass across the runner openings, the brake pin and the lower leaf. These are regression samples. They cannot prove a complete silhouette match. The relative pose of the unmounted camera and image retouching can affect the fit.

| Registration                         | Earlier RMS per 1000 | Current RMS per 1000 |
| ------------------------------------ | -------------------: | -------------------: |
| A, original construction             |                 2.41 |                 3.30 |
| B, second view                       |                21.60 |                15.57 |
| Straight control hardware            |                11.64 |                 9.68 |
| Steel reverse panda, thirteen checks |                26.86 |                22.85 |

The lower reset screw moved from (294,790) to (288,795). This worsens the original construction fit but reduces the residual in all three other views. The formerly exposed intermediate screw moved down to (249,661) behind the hammer. In B its position error fell from 38.95 to 4.60 per 1000. The four reverse panda registration points and thirteen comparison points are unchanged. That comparison covers positions only. A stripped movement, section drawing and synchronized close-ups through a full switching cycle would be needed to verify hidden shapes and travel.

### Camera sensitivity

Run `python scripts/moonwatch/evidence/perspective.py` with NumPy, SciPy and the project Node version. This second check uses the same 1100 × 1100 steel reverse panda photograph. For each visible landmark, `verify.mjs --landmarks` takes the depth of the first surface hit along that axis. The projection assumes square pixels, no distortion and an optical center at the middle of the photograph. It varies only the camera pose and scale.

Fitting the four original controls gives 7.841 pixels RMS over the thirteen remaining positions. The camera distance hits the search limit, so four anchors cannot reliably determine the viewing distance. With each of the seventeen points separately withheld and the other sixteen used to fit the camera, the omitted points have 7.342 pixels RMS error. The largest offset in this test is 13.172 pixels at the lower right screw. The upper right screw differs by 4.916 pixels. These two tests have different units and controls from the earlier affine fit. All use the same picture. Neither establishes manufacturing dimensions.

### Macro view

Choose **Explore → Camera → Macro** or **Chronograph → Clutch → Full movement → Camera → Macro**. Both use the same perspective lens. Turning the watch, zooming, picking components and operating the pushers still act on the live model. A transparent crystal changes reflections. The calculation omits refraction and depth of field.

For the comparison crop, scale the review image to 1100 square, rotate counterclockwise and take 624 × 624 pixels at (208,240). The optical center then lands at (342,310). The code in `evidence/perspective.py` fits one camera to all 23 observations. The six slot centers use a common radius and angle. The 17 movement centers use the heights read from the GLB. The script returns the viewing axis, roll, two offsets, distance and zoom used by `viewer.ts`. A square crop at the short dimension of the canvas matches the reference framing.

The fitted RMS is **7.01 pixels** over the movement and **9.84 pixels** at the recesses. The largest individual offset is **17.08 pixels**. Holding out one point at a time gives 9.70 pixels RMS over all 23, with a maximum of 22.01. These figures describe how closely the camera aligns the selected centers in this particular image. Several features were traced from this watch. The estimates of the radius, rotation and component shapes remain fixed during the leave-one-out check. This is a sensitivity check on the camera fit.

The assembled and uncased views show the change in height between the coupling carrier and cap. The new solid has a continuous shoulder under the fixing screw, two open journals in the carrier and a smaller pivot under the cap. The hidden shoulder and bore sizes are estimates. The assembly test now rejects any triangle intersections between the arm and either wheel. Over 177 control poses, the minimum gaps to the drive, coupling and fixed lever support are approximately 0.0333, 0.0060 and 0.0060 model units. The 20 earlier rear sight lines are retained, with additional checks through both axes, the shoulder, the screw slot and all six recesses.

The opposed spring tongues over the balance jewel, stepped settings, two adjustment heads, bridge edges, lower leaf, hammer window, and cuts in the rim follow visible details. The individual screw orientations and apparent engraving A429143 were taken from the review sample where legible. Orientation of a slotted head varies with assembly. The model uses calculated metal finishes and drawn lettering. It contains no photograph of a movement.

### Recheck the photograph at full resolution

Run `python scripts/moonwatch/evidence/photo_centers.py mono05.jpg` on the 2100 square JPEG linked above. This requires NumPy, Pillow, SciPy and the project Node version. The input checksum guards against using a different crop. The check reads the exported positions and keeps the Macro camera fixed.

The first rough picks are retained in `verify.mjs` for the older fits. They should not be read as precise measurements. In particular, in the upright 624 px crop the earlier lower right screw pick (452,450) falls close to the edge of the screw. The center of its visible contour lies near (441.3,442.6). Using this observation, the projected offset for that screw is 3.1 px. The model geometry stayed fixed during this remeasurement.

For each feature, an initial estimate of the center and radii comes from the image. The script searches for the steepest brightness change on 96 rays in a narrow band around the estimated ellipse. It fits an ellipse to those points with a robust loss. The hammer and left screw retain the manual picks because the former had too few usable edges and the latter moved too far from its initial estimate. The model coordinates do not enter the edge fit.

The revised coordinates give 6.26 px RMS across 17 centers. The largest remaining offset is 9.21 px at the screw on the chronograph bridge. This is a remeasurement on the same photograph. It cannot resolve another specimen, distinguish all concealed parts, or verify travel through the operating cycle.

## Recording

Earlier MP4 recordings show the offline application. Some movements are slowed to make them easier to follow. The tachymètre demonstration jumps forward 40 simulated seconds. The reset lesson uses a separate example of 3 hours, 8 minutes and 18 seconds. No frame of the recording represents physical watch footage.

## Hands, braking and the oscillator

**Chronograph → Pushers → Hammer lift** slows down the first start after reset. With reduced motion enabled, press **Play start**. The replay pauses with the hammer raised. **Play stop** shows the hammer settle on the catch. **Play reset** releases it. The slider scrubs across all three strokes. The operating yoke slides under two guide screws. Its pawl turns the switching cam. The high part of the upper cam lifts the two hammer faces clear of the hearts. A catch keeps the hammer up on Stop. Reset moves the catch aside, letting the spring press the faces down again. The side view enlarges the lift and shows one heart. The mesh uses its own eccentric and flat to set the lift. The enlarged catch follows the hook and lower trip. Spring forces remain schematic. The [1861 mechanism study](https://www.watchprosite.com/digest/omega-speedmaster-professional-1861-review/) and [watchmaker’s account](https://omegaforums.net/threads/omega-speedmaster-chronograph-function-help.81768/) describe this sequence in related movements. The exact 3861 contact surfaces remain unmeasured.

**Chronograph → Brakes → Hours** shows the effect of the dial-side lock. Its pad moves from about 0.012 to 0.250 model units away from the teeth. The [two-tipped spring](REVISION-19.md) travels with the drum. The diagram colors it gold and the flange pale green. Find the two silver screw heads on the 3D model. The two tips point across the line between those screws. At **900×** in the speed selector, four seconds represent an hour. The spring slides over the stationary pinion until Start releases the lock. The marks then keep a constant angular separation. Stop holds the hour wheel again. During the reset stroke the hammer pin lifts the lock and turns the heart while the meshed pinion slips. Releasing the button lets the lock hold zero. Compare [the hour recorder explanation](https://omegaforums.net/threads/the-mysterious-speedmaster-hour-counter.125632/) with the [3861 barrel at 3:48](https://www.youtube.com/watch?v=gJDGvSYPijA&t=228s). The hammer pin takes up clearance before pushing the sloping end of the lock. Its location and the 2.6° lock travel are estimates. The simulator prescribes the grip and slip states without modeling friction coefficients.

The [exposed train at 3:36](https://www.youtube.com/watch?v=gJDGvSYPijA&t=216s) constrains the barrel location relative to the center, the fourth wheel and the stem. The exported minute staff now passes through bored plates. Its minimum radial clearance from the full barrel tooth envelope is 1.427 model units. The barrel and counter centers remain photographic estimates.

The [front reference](#front-reference) shows the stopwatch near 37 seconds. The [oblique dial photo](https://thecalibratedwrist.com/2026/01/13/omega-speedmaster-2026-reverse-panda-dial-moonwatch-in-steel-moonshine-gold/) resolves the central hand’s short solid tail. Its luminous diamond lies on the pointer. The needle continues to the outer track. In reference-image pixels, the targets from the arbor are 205 for the sweep, [196 for the minute hand](MINUTE-REACH.md), 133 for the hour hand and about 56 for each register. The sweep counterweight broadens to 4.8 pixels on either side at radius 50 and tapers to a point at 55. At radii 50–55 the exposed catalogue edge fits this shorter taper better than the old 59-pixel outline. Four of five [Xbiao observations](https://www.youtube.com/watch?v=aXo58ITFG7c&t=85s) on another watch also favour the shorter tail. The 91-second observation still favours 59. The geometry check reads those dimensions from the exported asset. The unit test checks the six rates and the jump on the completed lap.

Selecting a phase in **Escapement → Impulse** pauses the simulated watch at either impulse or a lock. Compare the [exposed 3861 star and lever at 3:11](https://www.youtube.com/watch?v=gJDGvSYPijA&t=191s) with [Omega’s general inspection diagram](https://www.cousinsuk.com/PDF/categories/8649_WI_54_E.CHECKING%20THE%20CO-AXIAL%20ESCAPEMENT%20FUNCTIONSpdf.pdf#page=8). The long teeth give the roller a direct impulse. The smaller star drives the lever on the alternate beat. The model prescribes the motion and leaves a small gap at each impulse jewel. At the two paused impulse positions the gaps measure about 0.010 and 0.014 model mm respectively. The 4% release interval, pallet positions and lift are illustrative. **Balance spring** moves the inner end through the balance angle and holds the outer end at a fixed stud. A radial bow and a numerical solve preserve the length of each centerline segment. The assembly audit samples the same dynamic ribbon. The 13 turns, dimensions and amplitude are modeling choices. This model does not calculate elastic stresses or free oscillation from torque.

For direct access append `&detail=start`, `&detail=brakes`, `&detail=hours`, `&detail=escapement` or `&detail=spring` to the page URL ending in `?view=page`.

## Start, stop and reset on the same movement

The [webChronosTV back view](https://www.youtube.com/watch?v=j0BzS9nggaw&t=238s) shows the carrier moving inward, returning and staying out when the hammer drops. The dial sequence at 4:08 is a separate take. In the comparison, the three caseback clips share one timeline. The control times approximate the transition between the last unchanged and first changed frame. They do not measure forces or contact duration.

Run `node scripts/moonwatch/evidence/clutch.mjs` for the manual centers. Use the 536 × 373 crop at (220,95) in an 844 × 475 player. Subtract the runner-to-drive bearing in each frame to compensate for roll. The arm bearing uses the driving wheel as its origin. The pin bearing uses the cam screw. The hammer distance runs from the runner to the near prong, divided by the runner-to-drive separation.

| Time in seconds | State   |     Arm |     Pin | Hammer distance |
| --------------- | ------- | ------: | ------: | --------------: |
| 238.55          | Ready   | 122.93° | 108.83° |            0.25 |
| 241.00          | Running | 125.32° | 129.47° |            0.50 |
| 244.80          | Stopped | 122.62° | 105.49° |            0.47 |
| 246.60          | Reset   | 122.98° | 108.19° |            0.29 |

The resulting travels are about 2.4° and 2.7° in the drive-to-coupling bearing, 21° and 24° at the pin. Moving just the two carrier picks one pixel can change either swing by 1.5°. The model retains 2.1° in that bearing and 21.5° at the cam. The observed prong remains up after Stop. The catch and the underside of the hammer remain obscured.

## Train bridge beside the driving wheel

On the same [upright 730 pixel crop](https://github.com/nmkr321/watchwireco/blob/af83392462460f79659637b1e5cdc50e8784a26b/watch-wire-engine/library/img/speedmaster-310/06.png), the split collar surrounds the slotted fitting near (602, 286). The striped face follows the edge of the balance well from the circular pivot seat toward the side port. The exact bevel and depth of the seat are estimates.

The jewel poses a registration problem. Its center in the upright photo is near (540, 290), close to the wheel teeth. The oblique lower-plane registration in C puts it farther toward the balance. The model locates the pivot at (770, 356) per 1000, about (550, 273) in the upright crop. The two images leave a visible discrepancy. The bearing and its shaft stay concentric in every view. The verification script samples the lip, jewel, collar, slot, channel and outer rail independently.

## Reading the screws and contacts

Select a screw in Explore to see its job. A head can clamp two pieces together, retain a moving piece on a shoulder, or provide a point of adjustment. The four timing screws on the balance set the distribution of mass. The two screws on the barrel carry the clutch spring around with the cover. The crown wheel turns on a hollow, fixed bearing around the separate minute recorder arbor. The ratchet screw turns with the arbor.

The GLB stores 47 local picking regions across 24 groups. These include the four timing masses, two low escapement bridge heads, two barrel spring screws, seven dial-side cover screws and the lock, switch and spring fixings. Geometry and roles belong to the same generated groups in the assembled and separated views. Use the layers to reach a buried head. A seat reconstructed from a partly visible head is labeled as such. The count describes the illustration. Threads, movements inside the jewels and the complete factory bill of materials are outside the available evidence.

The slotted screw seats in the engraved bridge and reaches into the train bridge. Turn the movement over to see the [hooked minute jumper and its long spring](JUMPER-FIT.md). The model lines up the two small fittings on the engraved face with the jumper pivot and split spring clamp underneath. Two wider projections on separate raised surfaces fit the round and elongated openings below. The photographs show the projections and openings after disassembly. Their depth and locating function are estimates.

### What moves around the split head

The [installed yoke](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/47/47/j/o1080086415760513245.jpg?caw=800), [detached yoke](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/57/1f/j/o1080060715760513403.jpg?caw=800) and [open seat](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/41/94/j/o1080086415760513406.jpg?caw=800) show one DTK service. The slotted fitting remains in the split end as the yoke comes off, leaving a round bore near the balance. Choose **Cam and clutch** in the exploded view to see it lift. The model holds the fitting still while the yoke turns. The photographs leave its operating rotation, exact attachment and axial height uncertain.

The broad retaining screw passes through a separate opening beside the triangular cap. The small screw on the cap travels with the coupling wheel and its upper jewel. At full engagement the nose approaches the [banking eccentric on the bridge](REVISION-38.md). The narrow gap there is separate from the clearance around the split eye.

Measure the endpoints from the driving wheel, then place the split pivot on the perpendicular bisector of that chord. The [revised fit](REVISION-16.md) puts the fixed pivot near (611.54, 282.74) in the upright 730-pixel crop. The original slot pick at (606, 289) now lies on a polished flat. Inspect the slot, both jaws and the low channel floor together. The measured 2.1° change of bearing gives about 1.112° of actual yoke motion in the model. The difference between the two arcs slightly changes center distance between stops.

### Start, stop and reset

The [related 1861 guide, pages 11–16](https://mccawcompany.com/wp-content/uploads/2020/04/omega_1861_updated.pdf#page=11) identifies the stem bolt and spring, coupling yoke, two cams, runner friction spring, hour recorder yoke, switch and lock. The [watchmaker’s explanation of the hook](https://omegaforums.net/threads/3570-50-00-1861-chrono-resets.141421/) describes why a broken bolt allows an unintended reset on Stop. Use these references for function. The 3861 contact profiles and axial heights below are reconstructions.

1. The lever carries the pawl toward the lower cam. Both cam plates turn together. The upper eccentric lifts the rear hammer off the hearts. Its hook passes the sprung bolt, which returns behind the hook. The lower cam yields to the coupling spring. The wheel rolls into mesh with the central runner. A forked spring under the hub limits play.
2. Stop pushes the coupling away and lets the brake hold the runner. The upper cam retreats. The bolt still supports the hammer. The long hour yoke moves a pin through the plate against the solid nose of the dial-side switch. The slotted screw at the far end lets the hour lock return to the recorder teeth. The barrel keeps turning under the slipping pinion.
3. Reset first lifts the brake. A pin on the lower lever moves the bolt out of the hook’s path. The two rear hammer faces bring the seconds and minute hearts to zero. The separate slide follows the stem throughout the press. Further travel closes the gap to the curved heel and turns the hour hammer. Its pin lifts the lock independently of the switch before the third heart turns. Return leaves the rear hammer seated.

The cam index, brake release at reset, return springs and hand timing are prescribed. The profiles constrain the paths and endpoints. The solver does not calculate torque, friction, spring rates or pusher force. The assembly test measures minimum separation and maximum tracking gaps through the operating strokes. A small gap here represents intended contact with a positional allowance in the rendered mesh.
