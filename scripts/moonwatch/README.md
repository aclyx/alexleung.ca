# Moonwatch movement study

The [explorer](../../src/app/experimental/moonwatch/page.tsx) includes the [post-#451 geometry review](GEOMETRY-REVIEW.md). See the [103-group disposition](GROUP-REVIEW.md) for measured changes and remaining questions. Open **Crown → Mainspring** to wind or run down the barrel. **Escapement → Gear train** shows how power reaches the escape wheel. **Hands** traces the drive and rate of each hand. See the [controls guide](CONTROLS.md) for direct links and the chronograph sequences. To check the geometry of the committed movement, run `yarn moonwatch:pack` and `yarn moonwatch:verify` from the repository root.

The model reconstructs the 3861 from photographs and video. In the historical revision 72 comparison, 22 of 288 reference points fell outside the 20-pixel tolerance. Multiple points can belong to the same part. A passing geometry test checks the reconstruction against its recorded targets. The references leave some depths, clearances and contact surfaces uncertain.

## Revision notes

The notes record the evidence available at each step. Later measurements supersede earlier estimates. See the [caseback geometry comparisons](CASEBACK-FIT.md), [dial marker measurements](DIAL-FIT.md) and [pierced plates and fourth pinion teeth](SURFACES.md) for surface checks. Recent changes include the [operating lever and coupling yoke](REVISION-72.md), [intermediate bridge](REVISION-71.md), and [reset timing](REVISION-70.md). Each numbered file in this directory describes one revision.

[Revision 44](REVISION-44.md) compares the two centre bushings and runner friction spring. The parked spring still conflicts with the brake post.

[Revision 43](REVISION-43.md) traces the two locating pins, aligns the cock screw with the mainplate and follows the lower balance bearing through both plate faces.

[Revision 42](REVISION-42.md) opens the two barrel windows and seven round bores, then checks the intermediate bridge screw from both sides.

[Revision 41](REVISION-41.md) moves the driven pinion above the escape stars, matches the intermediate rim to it and compares 12, 13 and 14 possible leaves.

[Revision 40](REVISION-40.md) compares the loose fork and bridge with two service sequences. It adds the banking pins and checks both limits on the exported lever.

[Revision 39](REVISION-39.md) traces six bridge screws to the opposite face, compares the pivot aperture in two services and identifies hidden vertices in the earlier photo checks.

[Revision 38](REVISION-38.md) compares the moving coupling arm with eight service views and measures the stack around the balance rim. The loose front view remains unresolved.

[Revision 37](REVISION-37.md) measures both sides of the drive, replaces the two coupling rims with one and tests both possible sets of runner gaps.

[Revision 36](REVISION-36.md) adds the three train bridge screws and checks the seven smaller openings against a second 3861 service.

[Revision 35](REVISION-35.md) rebuilds the broad train bridge and checks its outline, channels and mounting points against mounted and detached photographs.

[Revision 34](REVISION-34.md) relocates three screw seats to the mainplate and measures the remaining bridge and drive-wheel differences.

[Revision 33](REVISION-33.md) corrects the center wheel and balance overlap, separates the small support and records the camera disagreement.

[Revision 32](REVISION-32.md) follows the visible hammer edges onto the hearts, measures the bearing openings and records the six larger landmark errors.

[Revision 31](REVISION-31.md) records the earlier fork outline and spring study.

[Revision 30](REVISION-30.md) compares the three hammer positions, checks the brake and six screw seats and tests what can return the hour slide.

[Review 29](REVISION-29.md) checks the 17 marked comparisons against the teardown and tests a small shift of the raised hammer at Stop.

[Revision 28](REVISION-28.md) opens the barrel, checks moving clearances and follows the speed of each hand.

[Revision 27](REVISION-27.md) traces the spring anchors, hand sockets, pushers and five rear supports. It records two strokes that still need direct evidence.

[Revision 26](REVISION-26.md) fits the pierced support to the service photographs, restores the screw seats and follows the shank into the crown socket.

[Revision 25](REVISION-25.md) matches the two visible upper pusher guide heads, checks the hammer opening and measures the clearance through the stroke.

[Revision 24](REVISION-24.md) puts the hour hammer on two bearings, follows its slide past the lower setting screw and checks the lock during removal. The original and revised camera fits disagree on part of the slide.

[Revision 23](REVISION-23.md) follows the crown pin across the two notches, the lever against the yoke, both setting wheel posts and the travel of the balance stop. Its measurements supersede the stem stroke and enclosed track in revision 4.

[Revision 22](REVISION-22.md) corrects the side of the stepped pawl, supports the cam contact and replaces the flat hour slide lip with a curved return.

[Revision 21](REVISION-21.md) connects the fourth staff to its split drive and fits the removable escapement bridge, its four openings and two screw seats.

[Revision 20](REVISION-20.md) fits the 78 and 13 pair and the roller, then checks the two impulse paths, horns, banks and guard.

[Revision 19](REVISION-19.md) puts the barrel spring in the stepped plate, checks its two tips and seats the pinion and recorder in their bearings.

[Revision 18](REVISION-18.md) resizes the two hand pipes, opens the dial stack for insertion and checks both shoulders.

[Revision 17](REVISION-17.md) sizes the two hour switch heads against the installed lever and checks their moving and stationary surfaces.

[Revision 16](REVISION-16.md) moves the train screw and split yoke pivot, reshapes the channel and checks both bearing seats and the coupling path.

[Revision 15](REVISION-15.md) bends the two long pointers toward the dial, verifies their rotating clearances and adds three live views of the minute indexing finger.

[Revision 14](REVISION-14.md) locates the inner pusher shoulder, cuts its seat in the plate and tests its contact with the operating lever.

[Revision 13](REVISION-13.md) identifies the two stacked spring feet, their common screw and the hour yoke above them. It adds working-face checks and two separation levels.

[Revision 12](REVISION-12.md) follows the inclined pin, the working faces of the hook and the lower shoe. Compare the four service photographs with the earlier two-anchor measurement. In Hammer lift, pause at Lift, Stop and Reset.

[Revision 11](REVISION-11.md) separates the upper return yoke, the hammer catch and the minute jumper. It supersedes earlier descriptions of the wire at 1:50 and documents the remaining registration errors.

Start with [the ratchet click and its two supports](REVISION-10.md), [the seven photographed rims and both hour drives](REVISION-9.md), [the winding pinion, transfer and hour slide](REVISION-8.md), [the hour lock and return spring](REVISION-7.md) and [the minute change and reset](REVISION-6.md). See [the loose wheels and winding seat](REVISION-5.md) for the current counts and phase checks. Then see [the stem, selector and hour slide](REVISION-4.md), [the spring and split pivots](REVISION-3.md) and [the earlier work and reset models](REVISION-2.md).

Use `/experimental/moonwatch/?view=page` to open the full page outside the site's desktop window.

## Explorer download

Keep `public/assets/moonwatch/movement.glb` as the checked-in Three.js export. The notes page, evidence scripts and browsers without WebAssembly use this file. The explorer normally requests only `movement.viewer.glb`. Next dev and build pack it from the checked-in bytes and supply both decoded sizes for download progress. Restart the dev server after changing the model to refresh these sizes.

- `yarn moonwatch:pack` replaces the ignored viewer file without rebuilding geometry. It preserves the separate views and index order. Static normals use normalized 16-bit components. The flexing spring meshes, including the moving finger of the setting bridge, keep Float32 normals so the viewer can recompute them after bending.
- `yarn moonwatch:verify` runs the mechanical checks on both files and compares their scenes through the viewer's Three.js decoder. Run `yarn moonwatch:pack --exact` and `node scripts/moonwatch/verify.mjs --exact` for the Float32 control in `.cache/`.
- `yarn build` ends with a freshness check and the deploy marker. Run `yarn moonwatch:check` to repeat the byte comparison against the static export.

See [the current tooth-count analysis](TOOTH-COUNTS.md) for the revised intermediate wheel and measured timing patterns. See [the dial and controls study](CONTROLS.md) for the front reference, crown, pushers and updated geometry checks. See the [original clutch and layer audit](AUDIT.md) for measured playback, photo comparisons, the list of unverified interfaces and the sampled surface tests.

## Rebuilding the model

Use the Node version in `.nvmrc` and the repository's Yarn setup. From the repository root run `yarn moonwatch:build` after editing the geometry or changing pivot positions. Check only the canonical GLB into the same revision as the source changes.

- `scripts/moonwatch/build.mjs` defines the illustrative parts and starting positions. `caseback.mjs` builds the window surround, bridge profiles, balance cock, and chronograph works. `internals.mjs` builds the proposed escapement, minute transfer and dial works. `geometry.mjs` builds the solids with Three.js and merges surfaces by part and finish.
- `src/features/moonwatch/mechanism.ts` supplies the pitch circles, timing, and clutch travel for the generator and viewer. Positive Z faces the caseback. Pivot coordinates are in model units. Each mesh turns with its named parent group. In the exploded view, the two-slot operating lever lifts with its socket and stud. The pusher shoe stays under the train bridge. The pivot at the split end of the coupling yoke stays still during operation and lifts with the yoke during separation. The GLB stores the exploded layer in `seat` independently of the rotation flag `fixed`.
- `dial.mjs` supplies the front plates, bezel and hands. `controls.mjs` builds the stem, pushers and cutaway linkages. `housing.mjs` uses Manifold in Node to loft the case band, trim the four lugs and cut the seats, blind spring bar holes and openings. It also revolves both sapphire profiles. The browser loads the GLB and has no Manifold dependency.
- `viewer.ts` attaches movement to these pivots, moves the layers, and maps picked meshes to entries in `parts.ts`. The dial print, engraving, and brushed finishes in `finishes.ts` are applied at runtime. The GLB is static. The layer list in `parts.ts` runs from the dial to the caseback. The dial and crown cutaways use the same order. Their spacing is illustrative.
- `Moonwatch.tsx` provides controls and guided steps. Reduced motion starts the model paused. Open `?view=page&detail=layers&layer=balance` to inspect the balance between the train bridges and its cock. Any physical GLB group name works as the layer parameter. Open `?view=page&detail=setting` to compare the center arbor and cannon pinion as the hands move.

## What has been modeled

The [Moonwatch Professional](https://www.omegawatches.com/watch-omega-speedmaster-moonwatch-professional-co-axial-master-chronometer-chronograph-42-mm-31030425001002) in the original sapphire configuration supplied the movement outlines. The dial and engraved ring now follow the steel reverse panda 310.30.42.50.01.004. See [the reverse panda comparison](CONTROLS.md#steel-reverse-panda-caseback) for the original 13-landmark check and the later 17-center remeasurement. The geometry is an original, simplified teaching model. The earlier 321-style Text-to-CAD study supplied no production meshes. No proprietary Omega CAD files, technical drawings, or photographs are bundled.

The 3 Hz oscillator and six steps per second drive a calculated time display. The two speed increases of 8 and 7.5 are illustrative. Together they connect one revolution per hour to one per minute. The driving wheel and central runner have equal pitch radii. The coupling wheel stays in mesh with the driver while swinging into engagement with the runner.

The tooth profiles, bridge shapes, spacing, and lever travel need measurements and watchmaker review before any engineering use. The model illustrates the escapement and reset motion. The simulation starts with 36 hours remaining and runs for 50 hours from full wind. **Crown → Wind fully** restores the nominal reserve while retaining the time and chronograph readings. The simulation does not solve spring torque, tooth contacts, friction, or load-dependent reserve.

## Photographic reconstruction

The original reference for the exposed mechanism is the steel sapphire version, 310.30.42.50.01.002. Positive Z faces the viewer, the stem points left, and the dial's twelve o'clock position stays at the top. The straight view uses an orthographic camera. [Macro](CONTROLS.md#macro-view) uses a perspective camera fitted to the steel reverse panda caseback. The rim models the exhibition opening and its inscriptions. Its clocking relative to the movement varies with the way the caseback is screwed down. The case band, pushers and crown have approximate dimensions. The case includes the lugs. The bracelet remains outside this study.

- [Caseback A](https://github.com/BankimKamila185/ecommerce-/blob/caa44c5917814287397aabaaba02b4f42ea834c4/media/image/Banner-Omega-Speedmaster-3861-Caseback_1100x.png) shows the bridge markings and the three chronograph wheels. The source is an uncredited retail banner. Rotate the 1100 × 550 image 180° and take the 660 × 550 crop at (130, 0). An ellipse fitted to 23 window edge points has its center at (379.86, 284.45). Transform that ellipse to a circle, rotate the line from the minute counter to the drive wheel to horizontal, and center the projection on the runner at (376.5, 286). The resulting affine transform is in `verify.mjs`. The aperture spans 1000 reference units. Model units are relative and do not certify millimeter measurements.
- [Caseback B](https://github.com/jheype/watchify/blob/98ce246cd10e6436cc06305bfea3277a13c24091/assets/speedmaster-back.webp) shows the [Luxehouze watch](https://luxehouze.com/sg/en/product/watch/omega-speedmaster-moonwatch-31030425001002-black-dial-bracelet-sg). A tag obscures the center. Take the 680 × 720 crop at (330, 240). The second transform uses a least-squares affine fit to six control points in the table. The verification script compares eight different landmarks.
- [Uncased 3861](https://github.com/sameersharmadev/speedmaster/blob/33e88d0cd36bc135623b5820683cb6634f520078/img/calibre3861.png) provides an oblique view of the assembled mechanism. It helps check which parts cover others. None of the three photographs shows a disassembly.

| Control            | B crop   | Rectified plane |
| ------------------ | -------- | --------------- |
| Balance            | 383, 207 | 593, 207        |
| Cam                | 330, 563 | 489, 821        |
| Upper right screw  | 530, 232 | 891, 236        |
| Balance cock screw | 265, 110 | 364, 48         |
| Left screw         | 115, 379 | 101, 522        |
| Lever screw        | 524, 487 | 855, 683        |

Run `node scripts/moonwatch/verify.mjs` to read the GLB transforms and screw meshes. In revision 33 the 13 fixed points in A have an RMS distance of 3.42 per 1000. The balance moved 17.90 from the original pick. Including it would put the original 14-point score above its old limit. The eight distances in B have an RMS value of 16.46, with the largest at 25.02 on the coupling. See [the measurement notes](REVISION-33.md) for the changed check and its limits. Both images contributed to the fit. Image registration, parallax between layers, blur, motion, and modeling error all contribute to the residual. These numbers describe projected centers only. Neither the surface finishes nor the depths and hidden parts have been validated to those tolerances.

## Specifications and evidence

The [reference record](https://github.com/luisroquette-labs/watch-authenticity/blob/199601b0587eeb94fab80b99b8ad62d0d4f1ca86/config/references/omega-speedmaster-31030425001002.json) cites the [Omega sheet](https://www.omegawatches.com/media/pdf/watches/product-sheet/world/en-gb/31030425001002-en-gb.pdf) for the transparent back and calibre. The [calibre data](https://github.com/peterhudson/timegrapher/blob/360c9b98f4d379ce58be3d1af7578ddff5bc4510/crates/timegrapher-core/data/train-wheels.json) quote Omega's specifications for the same 3861 in the white-dial variant. The [black-dial listing](https://github.com/bezeldeal/bezeldeal-site/blob/8bebefd4770fc32e7668f1bbea88c2c4a5feb13e/data/watches.json) also gives manual winding and a 50-hour reserve. The balance cock in A carries the 26-jewel marking. The model represents a subset of the jewel bearings.

An independent [dial-up timing sample](https://github.com/peterhudson/timegrapher-corpus/tree/e6297d2dd453dc98873500838eba1b845e23701b/takes/omega3861_coaxial_DU_10min_witschi) supports the 3 Hz balance rate. The recording matched the published file checksum. For seconds 10 to 610, apply a fourth-order 2.1–10.6 kHz Butterworth bandpass, calculate the RMS envelope in 1 ms blocks, take log(1 + envelope), center and Hann-window the result, and compute the spectrum. The strongest component between 1.1 and 25 Hz is 6 Hz, consistent with 21,600 beats per hour. The recording cannot establish wheel geometry or balance amplitude.

The [service review](SERVICE-REVIEW.md) compares an 861 service with photographs of a 3861 at successive stages of disassembly. Exposed layers help check outlines and pivot locations. Verifying engagement and clearance still requires measurements and an uninterrupted view of a working 3861.

## What is under the bridges?

Choose **Explore → Inspect**. The sections reveal different layers, including winding and setting, the balance stop and the train. The mainplate view shows the proposed pivot seats. The exploded groups separate assemblies for teaching and do not represent the service order.

| Assembly        | Evidence                                                                                                                               | Reconstruction                                                                                                                                                                                                                                                                   |
| --------------- | -------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Chronograph     | The exposed wheels in A, B and C and the two visible register pivots constrain the center distances. The hand must turn once a minute. | The 80-tooth drive turns one 60-tooth coupling. Each point advances the 160-point runner by two gaps in this reconstruction.                                                                                                                                                     |
| Minute transfer | The small jewel on the engraved bridge lies between the counter and runner. Thirty indexed steps produce a full turn.                  | The runner finger indexes a 20-tooth transfer once a minute. A 30-tooth counter advances 12°. The loose transfer shows 20 tips. The loaded profile and timing are inferred.                                                                                                      |
| Going train     | The register position fixes small seconds. The center and fourth wheels require a speed ratio of 60.                                   | The model uses a barrel turning once per 7 h 10 min, then speed increases of 8 and 7.5. Other ratios are possible.                                                                                                                                                               |
| Escapement      | The jewel above the driving wheel constrains a pivot. The recordings support six beats per second.                                     | A proposed 60 to 16 pair drives the intermediate at 3.75 rpm. A photographed 78 to 13 pair drives the eight-tooth star at 22.5 rpm. Releasing half a tooth per beat gives 360 beats per minute. The fourth count, full profiles, fork shape and roller heights remain estimates. |
| Motion works    | Minute and hour hands turn in the same direction at a speed ratio of 12.                                                               | A 12 to 36 pair and a 12 to 48 pair give two reversals and the required reduction.                                                                                                                                                                                               |
| Elapsed hours   | The recorder at six advances independently of the time display when timing.                                                            | A slipping pinion on the barrel drives the hour recorder in one mesh. The drive uses 43 inferred teeth and the steel register shows 72 tips. See the [exposed dial works](SERVICE-REVIEW.md#under-the-dial).                                                                     |

An assembled image can establish a jewel center even when it hides the wheel underneath. For the [uncased view C](https://github.com/sameersharmadev/speedmaster/blob/33e88d0cd36bc135623b5820683cb6634f520078/img/calibre3861.png), work at the original 357 × 311 resolution. Parallax requires different alignments for the upper bridge and the lower plane. The upper affine fit uses the minute counter, runner and bridge screw. It places the small jewel at (373.28, 426.33) versus (378, 428) in the model, an offset of 0.50% of the aperture diameter. The nearby circular opening differs by 0.19%. The lower fit uses the six landmarks listed for B, picked again on C. The train jewel projects to (790.95, 356.06) versus (770, 356), an offset of 2.10%. The former (780, 344) position was closer to C at 1.63%. The revised position moves the jewel toward the observed centers in the larger straight and reverse panda views while clearing the moving train. Both jewel positions are held out from their respective fits. The tiny source image and limited controls preclude dimensional tolerances.

### Reproduce the measurements

The optional photograph and timing scripts in `evidence/` run separately from the web app. Use Python 3.11 or later with NumPy, SciPy and Pillow, plus FFmpeg for audio. They check the input SHA-256 digests. No photo or recording is needed to build the site. Download the original files linked above without resizing them. Pass them to `python scripts/moonwatch/evidence/photographs.py banner.png back.webp 3861.png` in A, B, C order. The script records the manual picks and fits, unwraps visible sectors of the rims, removes broad illumination gradients and finds the strongest angular frequencies within the indicated bands.

| Rim            | A, four radial bands | B, four radial bands | C, three starting radii |
| -------------- | -------------------- | -------------------- | ----------------------- |
| Drive          | 80, 80, 80, 80       | Obscured             | 80, 80, 79              |
| Coupling       | 60, 60, 60, 60       | 62, 61, 62, 63       | Not measured            |
| Minute counter | 30, 30, 31, 31       | 29, 29, 29, 30       | Not measured            |

The C drive estimate uses a separate fit to the foreshortened rim. Occlusion, manual center choices and short arcs affect the peaks. Different radial bands in a single image are sensitivity checks on the same observation. A peak is an estimate of repeating edges per turn. It cannot identify the exact profile or establish a hidden count.

Run `python scripts/moonwatch/evidence/timing.py witschi.flac second.flac eta.flac 8500.flac`. Use the original `take_part01-001.flac` files from the following [timegrapher corpus](https://github.com/peterhudson/timegrapher-corpus) releases, in order. The two 3861 takes could be from the same watch.

| Take                                                                                                              | Beat spacing | 8 cycles | 18 cycles | 20 cycles |
| ----------------------------------------------------------------------------------------------------------------- | ------------ | -------- | --------- | --------- |
| [3861 Witschi](https://github.com/peterhudson/timegrapher-corpus/releases/tag/omega3861_coaxial_DU_10min_witschi) | 166.671 ms   | 1.57     | 1.27      | 1.02      |
| [3861 second take](https://github.com/peterhudson/timegrapher-corpus/releases/tag/omega3861_coaxial_DU_10min)     | 166.669 ms   | 1.46     | 1.53      | 1.01      |
| [ETA 2824 control](https://github.com/peterhudson/timegrapher-corpus/releases/tag/eta2824_bare_DU_10min_g4)       | 124.985 ms   | 1.12     | 1.01      | 16.46     |
| [Omega 8500 comparison](https://github.com/peterhudson/timegrapher-corpus/releases/tag/omega8500_coaxial_DU_3h)   | 142.865 ms   | 1.70     | 0.94      | 1.60      |

For seconds 60 through 540, locate the beats in the filtered envelope. Take a 40 ms Hann-windowed spectrum around each expected beat, normalize log magnitudes separately for tick and tock, and analyze repetition across pairs. Values compare spectral power at the coprime harmonics of a candidate period with six neighboring bins. A value near 1 means similar power. These exploratory scores are neither probabilities nor identification tests. The [ETA control](https://github.com/peterhudson/timegrapher/blob/360c9b98f4d379ce58be3d1af7578ddff5bc4510/docs/research/2824-train-wheel-counts.md) has a strong 20-cycle signal. The 3861 has much weaker signals at several periods, including 8 and 18. A different movement also gives an eight-cycle signal. The eight-tooth star is a working hypothesis. The strongest repeated component in both 3861 samples occurs once per minute. A ten-per-minute signal could be a harmonic.

### What would change this model?

The [1873 family images](https://github.com/MikeDM16/MWatchCollectionResources/tree/master/public/assets/Images/Movements/Lemania/Lemania_1873), [321 model](https://github.com/rtmandreyev/construct/tree/aee66adfdda7bf31b413a5854b1aa5d44852d6ee/examples/omega-speedmaster-321), [generic Co-Axial example](https://github.com/dwaynechristopher73/sjcad/blob/b03444a29b2cef2babe19f78e648b0e797d1e231/packages/horology/src/kinematics/escapements.ts) and [illustrated watch sequence](https://github.com/jvstin47/OmegaWatch-Frame-animation-/blob/ffa1bb7e5bafac7d1a7e241fe110fe6fea218339/dist/images2/ezgif-frame-150.png) supply no authenticated views of a dismantled 3861. None establishes the hidden topology. The setting, winding, and reset cutaways are hypotheses. The complete reset linkage, individual jewel inventory, plate recesses and endshake remain unverified.

For a new service sequence, confirm the calibre before removing bridges. Align each exposed level separately to fixed pivots and retain several unused landmarks to test alignment. Trace the complete rims and register each shaft to its two bearings. Verify the tooth counts and identify which gear is fixed to each pinion before replacing a candidate pair. A head-on view cannot determine thickness. Preserve side views, measured scale and the state of the pushers with the images.

## Verification

`node scripts/moonwatch/verify.mjs` also counts the tip vertices of the exported gears, recovers pitch radii from their profiles, and checks the axes, pitch and common gear plane of fifteen pairs in the GLB. The fine runner has a separate effective-radius check. The simulation uses kinematic ratios. The sampled assembly audit also checks the modeled tooth alignments and clearance. Neither test establishes the clearances, lubrication or dimensions of a production part.

Run `yarn typecheck` and `yarn jest --runInBand --watchman=false src/features/moonwatch`. Run `yarn test:e2e:moonwatch` for the [optional browser checks](../../docs/playwright-testing-design.md#optional-moonwatch-tests). Also inspect the dial flip, the separated layers, and the desktop window at narrow widths.

See [Hands, braking and the oscillator](CONTROLS.md#hands-braking-and-the-oscillator) for the current barrel position, six-hand audit, hour lock, upper cam and moving balance spring. Earlier audit notes describe prior geometry.
