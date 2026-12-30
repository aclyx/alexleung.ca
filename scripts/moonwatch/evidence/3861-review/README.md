# Calibre 3861 comparisons

[Latest crown and seconds-stop comparisons](#from-458-to-the-loaded-crown-stroke) · [Minute pickup registration](#what-the-runner-opening-reveals)

The first plates compare `74bd398` with the review export at `8dbcec6`. Each before-and-after pair shares a camera, scale and assembly state. Colored projections use the exported triangles. The two viewer captures use the same paused production viewer and the two packed assets. Measurements refer to the reconstruction.

The reference crops come from [dtK’s 3861 service](https://ameblo.jp/t-watch-blog/entry-12959707282.html) and [Xiubiao Guai Shushu’s disassembly video](https://www.bilibili.com/video/BV1dUZ4B2EYr/) as reproduced in the geometry audit. The [matching reverse-panda photographs](../../DIAL-FIT.md) supplied the dial comparison. See [the review and reproduction commands](../../GEOMETRY-REVIEW.md) for the limits of each fit.

## Stop, groove and return

| Before                                                        | Revised                                                                |
| ------------------------------------------------------------- | ---------------------------------------------------------------------- |
| ![Earlier stop and balance in the viewer](11-hack-before.png) | ![Revised stop and balance at the same 179% camera](12-hack-after.png) |

![Installed stop and folded terminal compared with dtK 34](01-stop-comparison-arm.png)

![Stop blade and tab compared with the detached part](02-stop-loose-arm.png)

![Three video frame transfers with the post and neck held out](03-stop-transfer.png)

## Centre stack

![Cannon profile calibrated on the tooth span](04-comparison.png)

![Half sections through the original and revised axial stack](05-section.png)

## Minute indexing and reset

The pickup comparison shows a test of the existing joint. Seating the driving flats opens a gap. The model still prescribes withdrawal and return.

![Displayed and seated drive poses compared from below](06-pickup-comparison.png)

![Two adjacent reset positions before and after refining the rear heart](07-reset-comparison.png)

![Hour hammer and high flank at the same reset progress](08-hour-comparison.png)

## Spacer and hands

![Balance retainers visible through the full depth of the spacer](09-window.png)

![Minute hand and luminous point against the track in two dial photographs](10-minute.png)

## Follow-up checks

The additional sections compare the initial review (`8dbcec6`) with subsequent corrections. The minute shoe and third wheel stayed unchanged in the initial review.

![Two-flank stability at each minute mark before and after recentering the shoe](13-jumper.png)

![Photographic registration, old and revised outlines for the third wheel](14-third.png)

![Identical crown pull before and after allowing the released minute jumper to finish](15-hack-carry.png)

![Ratchet travel and reserve on either side of click capture](16-click.png)

## After the merge of #453

These comparisons use the merged export at `deaa038`. Its files are identical to the reviewed head at `13e827f`. The earlier plates above record the intermediate reconstructions.

### Winding and setting

The left graph shows the same seated axial travel for both clocks. The colored markers show when phase first changes. The right graph shows the extra tooth pitch selected in the original accelerated pull. [Selector replay and limits](../../KEYLESS-REVIEW.md#when-can-the-stem-change-phase)

![Seated slider clearance and measured stem angles for two speeds](17-selector.png)

### Cannon and hand stack

Keep the same opening centre, camera and tooth diameter in the three upper panels. The sections below share the Z scale and show what must move to preserve the sockets. The independent runner fit is adverse. [Measurements, other watches and camera sensitivity](../../CENTER-REVIEW.md)

![Photograph of the loose cannon with matched GLB views and assembled centre sections](18-stack.png)

These two production viewer captures use the minute-hand trace at the cannon step. Both are paused at 256% with the same camera, clock state, lighting and viewport. Only the packed GLB changes. The wheel stays fixed while the socket and hand extend toward the dial.

| Merged #453                                                  | Revised                                                  |
| ------------------------------------------------------------ | -------------------------------------------------------- |
| ![Short pipe in the production viewer](21-cannon-before.png) | ![Lengthened pipe at the same zoom](22-cannon-after.png) |

### Minute handoff

The top two sections have the same scale. The lower plots enlarge each crest separately to show the old second climb. The pickup restraint is still undetermined. [Transfer, rocker and spring checks](../../PICKUP-REVIEW.md#one-crest-under-the-jumper)

![Flat and rounded teeth at the same half-step with their jumper lift curves](19-crown.png)

### Hour recorder

The mounting fits the observed screw more closely. The lower locating mark moves farther from its observation. [Independent plate and installed fits](../../HOUR-SWITCH.md)

![Relocation of the spring fixing on the dial side with three held-out landmarks](20-spring.png)

## After the merge of #454

Each pair uses its own production build, the same camera, reduced motion, a 1440 × 1000 viewport at device scale 1 and a full crown pull. The old build matches [#454](https://github.com/aclyx/alexleung.ca/pull/454) at `0c3d120`. The images show the prescribed position. The view alone cannot confirm a reaction against the balance.

| #454                                                                               | Revised                                                                          |
| ---------------------------------------------------------------------------------- | -------------------------------------------------------------------------------- |
| ![Seconds stop at the rim before the fold and tongue corrections](stop-before.png) | ![Seconds stop with a joined root and wider contact face](stop-after.png)        |
| ![Setting finger rotating about its heel](spring-before.png)                       | ![Setting finger deflecting between its clamped heel and stud](spring-after.png) |

### Stop lever and keyless springs

[Registration and force limits](../../KEYLESS-REVIEW.md). The section compares the old and joined folds. The tongue comparison isolates the width change after joining the fold. The triangle and section tests resolve detail too small to see in the assembled views.

![Matched sections along the folded blank](stop-fold.png)

![High edge compared with the installed and loose service outlines](stop-tongue.png)

![Strain and displacement at the same setting and yoke spring stations](keyless-flex.png)

### Minute advance and reset

[Contact and timing checks](../../PICKUP-REVIEW.md). The first comparison holds the finger at the same angle with the train locked. The second shows the exported profiles as the minute heart turns and the sweep waits. The horizontal clearance guard is an allowance in the reconstruction.

![Running lock 75 ms after a fractional pickup](minute-dwell.png)

![Contact section and clearances on five reset trajectories](pickup-reset.png)

## After the merge of #456

These comparisons use the [#456](https://github.com/aclyx/alexleung.ca/pull/456) model and clock as their starting point. Dimensions are in model units. The two frame tests isolate opposite sides of the same release threshold.

### Stopping at the crest and after release

At 359 transmitted beats, an exact stop on the crest should leave the shoe at half a pitch under the existing indexing rule. The same timestamps used to give two different results depending on frame cadence. The close-ups use the same orthographic projection of the two packed models. [Timing and remaining drive limitations](../../PICKUP-REVIEW.md)

![Counter and shoe after identical starts and stops at 24 frames per second](minute-crest.png)

After the crest, the jumper can complete its stroke even with a stationary balance. The dial crops isolate [the redraw correction](../../PICKUP-REVIEW.md#does-the-rendered-hand-follow-the-released-jumper) with the same clock, model, zoom and lighting. The images come from the WebGL canvas at 1,150 × 1,150. A pointer identifies the first subdivision.

![Chronograph minute hand at 60.080 seconds with the crown pulled](minute-hand-hack.png)

### The two spring mountings

The [blade of the minute jumper](../../PICKUP-REVIEW.md#minute-spring-at-the-clamp) moves only about 11 model µm. The plot separates the axes to make the displacement visible. The right panel projects the seated strip against the five stored DTK 17 landmarks. Those landmarks informed the earlier fit and cannot validate the shape under load.

![Minute spring displacement at the tooth crest and comparison with the service landmarks](minute-spring.png)

The [hour lock spring](../../HOUR-SWITCH.md#clamp-the-spring-during-both-lifts) follows the same hook trajectory. Matching sections show how much of the former blade motion occurred inside the mounting.

![Hour return at full lift with the resting profile superimposed](hour-spring.png)

### The moving finger of the setting bridge

Only the moving finger needs a different normal buffer within this assembly. Both views use the isolated mesh and the same diagnostic lighting halfway through crown travel. [Deformed vertex comparison](../../KEYLESS-REVIEW.md#does-the-compressed-finger-shade-correctly-under-load)

![Dark band on the flexing detent before and after correcting its normal buffer](setting-normals.png)

## After #457

### Brake release on a restart

![The original corner of a rim tooth moves under the brake in #457 and stays put on the revised restart](runner-resume.png)

Stop at beat 359, wait one second plus four beats, then resume. At 1× the upper button takes up travel for 24 ms before the cam, brake or coupling arm moves. The views use the same isolated GLB meshes and orthographic projection at the end of that interval. The dashed line goes through the tooth corner at rest. Its motion of 0.22017° is about 0.01139 model mm at the 2.96477 tip radius.

The earlier clock spread the fine rim correction over the whole approach to the coupling. Use the remaining cam rotation up to tooth entry instead. The rim waits through the dwell. The offset still belongs to the rim alone. The staff, sweep hand and pickup do not take an extra step. The largest 2 ms rim motion before tooth entry in the nine 1× trials rises from 0.281° to 0.296°. The model still prescribes the alignment and the brake lift. This does not establish the driving force at the runner flats or resolve the [pickup restraint](../../PICKUP-REVIEW.md).

The [restart test](../resume_rim.py) covers beats 353–359, nine drive phases, all five speeds and both running and hacked balances. Restarts with motion under the stationary brake fall from 560/630 to zero. All 8,190 parked samples hold the rim. Single-frame and stepped trials agree at engagement. At the crest, an additional 909 triangle measurements over nine 1× restarts give 0.001196 model mm of gap at the parked brake. The minimum shoe gap when the tooth circles overlap is 0.07628. The closest gear gap is 0.000837. These are model clearances.

Run from the repository root. Passing the earlier clock to the same test reproduces the hold failure.

```sh
python scripts/moonwatch/evidence/resume_rim.py
git show 0b91e7f:src/features/moonwatch/mechanism.ts > /tmp/moonwatch-457.ts
python scripts/moonwatch/evidence/resume_rim.py /tmp/moonwatch-457.ts
```

### Pickup nose under load

![Model and reference circle below the transfer tooth at beat 357](pickup-nose.png)

The dashed arc is the inferred radius in the [contact calculation](../../PICKUP-REVIEW.md#contact-at-the-rounded-nose). Both views use the same transfer angle. Refining only the working nose brings the mesh gap within 1% of the intended 0.0003 model mm through 1,729 advancing probes. The all-seated trial is separate. The finger falls short in every one of its 63 poses.

### Reversing the crown between meshes

![Stem end view and angle histories at the same reversal](selector-phase.png)

The [reversal replay](../selector_phase.mjs) compares single steps and long frames. The square is isolated to expose the turn directly. The pinion stays keyed to the stem with either clock. Run the replay with the earlier clock from the restart test above to reproduce the failure.

### Two spring roots at the shared mounting

![Clamped overlap of the hammer spring and cam jumper](rear-blades.png)

These views use the [loaded paths](../../HAMMER-PAD.md#hold-the-shared-clamp-through-start-stop-and-reset) of the packed meshes. Their tip centres are constrained by the earlier cam and pad geometry. Clamping the root changes the intervening shape. The old cap triangles can fold over even with a better path, so the [blade check](../rear_blades.py) tests orientation as well as drift.

### Axial retention of the seconds stop

![Loose stop and two scale checks on the apparent end of the post](stop-retention.png)

Both [measurements](../../KEYLESS-REVIEW.md#what-keeps-the-stop-post-in-its-bore) depend on which surface is visible behind the blade in dtK 35. The collision-free path out of the bore is a separate result from the installed model. The stop and its seat are unchanged pending a side view.

## From #458 to the loaded crown stroke

The [new stop study](../../KEYLESS-REVIEW.md#seconds-stop-after-458) compares the raw export from `4256c0c` and the regenerated meshes. Each pair shares its camera and scale. Distances are model mm. The two additional photographs are existing audit extracts.

![Matched sections of the journal and two service views](stop-bearing.png)

The next intact plate layer is the inferred seat floor. The image widths favor extending the boss. Neither image establishes the bearing depth.

![Winding shoulder and rim at full pull, with separate seated replay](stop-full.png)

![Identical insertion times after full pull showing reversal play](stop-reverse.png)

The post stays vertical in playback. The loaded replay seats the contacting meshes independently. The [bearing experiment](../../KEYLESS-REVIEW.md#can-a-seated-lever-brake-in-either-direction) also allows the post to lean and tests the reaction directions.

![Blade projections and the cost to the raised face in dtK 34](stop-photo.png)

The changed bend fits the raised edge less well. The blade root and pivot stay at the earlier registration. A calibrated side view could separate height from plan position.

## What the runner opening reveals

![Two independently predicted tooth tips in the service frame at 07:01](pickup-port.png)

[Register the transfer](../pickup_port.py) before interpreting the diagonal strip. [Test the competing pickup paths](../../PICKUP-LAP.md) with the original visible geometry. The photograph does not resolve the approximately one-pixel slide.

## After #458

These paired views use the same camera and pose within each comparison. Each pair isolates the change at that stage of the branch. The dimensions refer to the exported model. The service frames constrain visible edges, while the hidden fits and spring loads remain inferred.

### Dial and crown

![Skipped reset on a stationary train before and after refreshing the final frame](contact-redraw.png)

![Counter after reserve depletion and stem angle during a reversal](contact-travel.png)

![Crown travel partway through pull and insertion](contact-crown.png)

[Skip the entire reset](../held_frame.mjs), [queue winding at depletion](../empty_wind.mjs) or [reverse at half pitch](../stem_seats.mjs). The idealized clock can complete the step independently of the [physical drive test](../../PICKUP-CYCLE.md).

### Runner and transfer

![Underside of the runner spring with the level bearing highlighted](contact-fork.png)

![Comparison with the exposed spring after the runner was removed](contact-runner-spring.png)

[Sectioning the bend](../../PICKUP-BEND.md) removes the diagonal trough across the U. The assembled model retains a 0.003 mm axial gap. The photograph still reveals a bright arc covered by both projected contours.

![Matched views of the runner backing and opening](contact-runner-screens.png)

![Transfer bearing and upper thrust face](contact-transfer.png)

![Photographic registration and independent shoulder samples](contact-arbor.png)

The [transfer bearing test](../transfer_retention.py) checks the permitted travel. The [drive test](../pickup_chain.py) still finds a gap to the selected tooth in all 63 loaded poses at the displayed input angle.

### Setting and seconds stop

![Setting spring neck compared in two service views](contact-detent.png)

![Selector return spring and yoke follower at 80 ms into insertion](contact-yoke.png)

[Re-seating the round contacts](../../KEYLESS-REVIEW.md) reduces the peak spring gap over 360 positions from 3.365 to 0.146 µm. A separate [bearing test](../stop_azimuth.py) finds interference in five directions of journal shift. The lever can reach the rim with tilt. The force that would keep it there through a reversal remains uncertain.
