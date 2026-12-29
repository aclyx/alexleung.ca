# Chronograph, pushers and recorders · calibre 3861

The two large jewels on the detached chronograph bridge had **reversed identities on both faces** in [the photo index](PHOTO-INDEX-31.csv). The minute jumper and its leaf spring are separate pieces. The lower pivot also presents a more serious support question. The center of its modeled post falls outside the bridge’s flat underside.

This comparison starts from `bedce62`. The group numbers follow the earlier movement audit. They identify model assemblies, features and teaching graphics. One manufactured part can occupy several groups. A group can depict many components. Published counts and this mapping cannot establish a complete bill of materials.

## What was checked against photographs

I examined the [upright 3861](https://github.com/nmkr321/watchwireco/blob/af83392462460f79659637b1e5cdc50e8784a26b/watch-wire-engine/library/img/speedmaster-310/06.png) and the [uncased view](https://github.com/nmkr321/watchwireco/blob/af83392462460f79659637b1e5cdc50e8784a26b/watch-wire-engine/library/img/speedmaster-310/04.jpg). The five spokes on the drive, exposed coupling teeth under a triangular cap, arched carrier, two large jewels and smaller jewel in the bridge, two-pronged hammer and long curved yoke are distinguishable. The uncased view also exposes the two pusher inputs. Neither shows the hidden interfaces under the deck.

I inspected the [DTK teardown](https://ameblo.jp/t-watch-blog/entry-12959707282.html) from the supplied offline article, including the installed assemblies, both faces of the engraved bridge and the exposed receiving plate. The DTK numbers follow the [photo index](PHOTO-INDEX-31.csv). Its images and montage represent one service. The two B frames refer to [a second service](https://www.bilibili.com/video/BV1dUZ4B2EYr/?t=442). A match to a view used for construction is a consistency check.

### Assembled positions

I fitted an affine map from model XY to native image pixels, top left origin. The controls in order are the fixed runner, counter and drive axes, the cam pivot and the balance cock screw. Upright controls were (800,978), (628,978), (972,978), (790,1203), (692,702). Uncased controls were (608,541), (489,541), (727,547), (600,684), (534,378). Control RMS was 5.0 and 5.3 px respectively. The following marks were held out. Exported group centers and local fitting coordinates use the unloaded asset pose.

| Feature                     | Upright pick | Miss, px | Uncased pick | Miss, px |
| --------------------------- | ------------ | -------: | ------------ | -------: |
| Brake pivot                 | 800,1111     |      3.1 | 607,628      |      4.5 |
| Transfer jewel              | 715,931      |      6.0 | 550,510      |      8.7 |
| Coupling jewel              | 891,1083     |      4.2 | 668,605      |      2.6 |
| Hammer pivot                | 704,1226     |      5.2 | 540,699      |      8.2 |
| Chronograph bridge screw    | 676,852      |      5.1 | 522,461      |      8.8 |
| Hour yoke screw             | 1042,1105    |      3.5 | 777,620      |      3.5 |
| Coupling cap screw          | 940,1156     |      9.9 | 700,652      |      2.5 |
| Short operating yoke screw  | 649,1192     |     12.3 | 500,679      |     14.4 |
| Outer operating guide       | 511,1006     |      5.7 | 406,564      |      3.0 |
| Coupling spring fixing      | 1092,1088    |      0.9 | 810,618      |      3.3 |
| Rear spring clamp           | 1012,1193    |     16.3 | 755,684      |     15.5 |
| Remote yoke retaining screw | 978,1090     |      4.0 | 730,615      |      3.1 |

The rear clamp and short yoke screw deserve closer comparison. The different heights, tilt, uncertain slot centers and operating states prevent converting these errors directly to offsets.

### Detached bridge and supports

[The bridge check](evidence/chrono_bridge.py) uses the two large jewels to set scale, orientation and translation. Reflect the underside relative to the upper view. Predict the **small transfer bearing** without using it for registration. The model’s runner, counter and transfer shafts overlap their respective jewel surfaces axially by 0.178 each, with nearest gaps 0.017948, 0.017948 and 0.017962 model mm. The test resolves the actual tips and rings separately.

| Source, native width 1080 px                                                                          | Runner, minute counter | Transfer error before |    After |
| ----------------------------------------------------------------------------------------------------- | ---------------------- | --------------------: | -------: |
| [DTK 16](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/fc/37/j/o1080060715760513391.jpg) | marks 2 and 4          |             219.45 px | 12.59 px |
| [DTK 17](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/f5/92/j/o1080060715760513394.jpg) | marks 1 and 3          |             212.35 px |  5.88 px |

The [800 px measurements](evidence/recorder.py) agree on the ordering. The modeled screw projects about 6 px from DTK 16 mark 1. Installed, that location holds the slotted head. Detached, the opening is stepped and shows light through it. Mark 5 is on a loose threaded screw. DTK 17 shows **two round projections on separate raised lands**. Neither is coincident with the jumper pivot or the leaf attachment. Their locating function is inferred.

**Cross-check on removal.** I registered the DTK underside (17), exposed recorder (18) and train bridge after recorder removal (21) to the runner, counter and transfer axes. I repeated the affine fit with the main screw opening added, and with the inspection port when present. The two marks below were held out. For the detached underside I used the projection centers. For the receiving face I used the centers of a round opening and an elongated opening, measured afresh on both images. All picks are in the [script](evidence/chrono_bridge.py). Its model points come from the actual train bridge holes, before any new upper geometry. Forced reflection is unnecessary for the affine fit.

| DTK, 800 px wide     | Held-out pixels      | Three controls, error in px | Expanded fit, error in px |
| -------------------- | -------------------- | --------------------------- | ------------------------- |
| 17, underside        | (231,132), (499,59)  | 17.83 / 22.93               | 5.41 / 8.24               |
| 18, recorder exposed | (516,331), (662,291) | 4.10 / 12.03                | 6.04 / 4.23               |
| 21, recorder removed | (506,343), (654,309) | 1.83 / 6.00                 | 2.70 / 4.38               |

**Model change.** Previously the head covered a solid plate with 2.2825 model mm to the nearest flat-face edge. A new through bore and smooth shank at (−4.914, 5.103) continue through a raised underside land and enter the existing receiver. The shank spans Z 1.660–3.800. Its clearances to the deck, land, train face and train bridge body are 0.142576, 0.136867, 0.039677 and 0.030677 respectively. Its smooth surface stands in for threads. There is no simulated thread engagement, counterbore profile or preload.

The new land approximates the step around the screw. In DTK 17 its broad end follows roughly (165,180), (183,120), (315,46). The concave edge below the projection passes near (190,195), (247,169), (304,185), (342,239). Its other end stops short of the moving leaf. The projection at (−2.27, 4.70) enters the round socket by 0.161, with 0.1396 nearest gap and 0.100 clearance above the balance rim. The land projects 92.4% onto the train face and sits 0.004 above the train bridge, a modeled display clearance. It does not transmit clamping force.

**Omissions and uncertainty.** The first socket center lies 1.4414 inside the upper deck. The slot midpoint at (−8.245, 7.365) falls 0.0493 outside it, before allowing any post radius. The five-control fit on DTK 16 uses runner (605,109), counter (416,331), transfer (449,164), port (518,134), fixing (298,130). It predicts the slot center at (130.7,175.4), inside the photographed end near the edge at Y ≈ 195. On DTK 17 the corresponding fit sends the outer edge of the end land around (537,82) to about (−9.02, 6.92), roughly 0.94 outside the existing flat underside. The measured underside projection center maps back to (−8.07, 7.30), close to one end of the slot. Even the nominal end center (−8.07, 7.19) has just 0.0333 of deck margin. Tilt, relief and the unknown position in the slot matter. The second land and projection remain missing pending a joint fit of both contours, the receiving slot and the moving leaf.

Two existing posts on `jumperSeat` stop 0.004 below the flat underside at Z 3.370. Projecting their flat ends onto the exported underside gives 100% coverage for the leaf clamp and **11.0% for the jumper post**. The latter’s center misses the edge by 0.0667. Extending it straight up would leave most of its face unsupported. I removed the diagonal steel tie joining these posts. DTK 17 shows only the separate narrow spring crossing this area. The real clamp is an oblong split block, approximated in the model by a round post and collar.

As a separate test, fit three jewels, then repeat with two openings from [the service measurements](evidence/wire_crosscheck.py). Hold out the jumper and leaf attachment. The table compares the possible jumper mark to the lower pivot and the round fitting above it.

| View             | Lower pivot miss, 3 / 5 controls | Upper fitting miss, 3 / 5 controls |
| ---------------- | -------------------------------: | ---------------------------------: |
| B442             |                 17.47 / 25.17 px |                     5.72 / 6.43 px |
| B451             |                 27.32 / 20.48 px |                     9.27 / 3.92 px |
| DTK 14           |                 21.66 / 18.52 px |                     5.51 / 1.10 px |
| DTK 17 underside |              19.85 / unavailable |                33.45 / unavailable |

The rankings reverse on the underside. The upper and lower marks may represent different features. Extending the visible west fitting down to Z 2.60 in memory intersects the moving jumper at **144 of 144** sampled angles. Before and after the changes the jumper clears the deck by 0.530. The leaf’s minimum clearance to the bridge changes from 0.532 to 0.165485 over 1,052 poses. Preserve the working pivot until the detached faces and receiving sockets can be matched. Refit the pivot, heel, leaf, tooth contact and deck together.

## Real features and model representations

The shape descriptions refer to visible or previously recorded features. The two secondary circles on the installed rear hearts are visible. The photos do not resolve through holes versus plugs or pins. DTK 13 shows several components after they came away as a batch. The model assigns their roles using the earlier installed views and the surfaces they can reach. Neither removal order nor still photos establish those contacts. Working roles and buried joints are mechanical interpretations. The links point to 3861 evidence or its archived measurements. The word “estimated” applies to hidden dimensions throughout.

### Wheels and supports

| Group              | Visible shape and role                                                                                         | Model limits                                                                                                                                             |
| ------------------ | -------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 022 `drive`        | Five straight spokes, open hub and toothed rim on the fourth axis, [DTK 26](REVISION-37.md).                   | The hub is stepped. A radial split is visible on one face. 80 repeats have strong image support. Tube fit and depth remain uncertain.                    |
| 023 `coupling`     | Smaller spoked wheel, pointed rim below cap, DTK 14 and 20.                                                    | Single 60-tooth level. Only partial arcs support the count.                                                                                              |
| 024 `arm`          | Arched carrier, split eye, through hole, triangular cap, jewel, screw and rounded [extension](REVISION-38.md). | Split fitting stays with the loose yoke in DTK. Fixed during modeled operation. Banking function, rotation, attachment and eccentricity remain inferred. |
| 025 `clutchSpring` | Curved leaf with a pierced foot and broad angled tip, DTK 7–9.                                                 | Model simplifies the real two-dot root and broad tip to a ring and round toe. Hidden bends and load inferred.                                            |
| 026 `runner`       | Fine central rim, open crescent, round port, rib and long staff, DTK 18–19.                                    | 160 points and engagement in alternate gaps are a reconstruction. Rim indexing relative to the staff is prescribed.                                      |
| 027 `counter`      | Coarser rim, two sector windows, smaller hole and tall hand post, DTK 18–19.                                   | 30 positions. The oblique loose view shows the long stepped shaft. Window depth and attachment to the gray cam remain uncertain.                         |
| 028 `minuteJumper` | [Hooked rocker](REVISION-11.md) with pointed end.                                                              | Nose and heel contacts approximated with round features. Support conflict above.                                                                         |
| 029 `minuteLeaf`   | Separate long thin strip pressing on the rocker.                                                               | Modeled with a straight span and a moving angle. Loaded bend unresolved.                                                                                 |
| 030 `jumperSeat`   | Separate pivot and oblong spring clamp, DTK 17.                                                                | Former connecting strip removed. Both seats need review above.                                                                                           |
| 031 `heart`        | Rounder cam on seconds staff, second round mark.                                                               | Working flat reconstructed. Dark line and white dot are teaching marks.                                                                                  |
| 032 `minuteHeart`  | Minute cam with long flat and a second round mark.                                                             | Model cuts a second port through each rear cam. Same marker convention. Flat heights unresolved.                                                         |
| 033 `works`        | Engraved lobed bridge, three stone seats, inspection port, slotted head and two round fittings.                | Through fixing, one raised land and one projection modeled. Second land and projection omitted. See registration above.                                  |
| 034 `transfer`     | Small solid wheel with central stepped arbor, DTK 19.                                                          | 20 teeth in model. Jewel establishes in-plane position more clearly than thrust support.                                                                 |
| 035 `finger`       | DTK 18 records only a candidate edge below the runner.                                                         | Rounded bar and collar illustrate minute pickup. Actual shape, fastening and recoil unresolved.                                                          |

### Other pivot supports in the export

These are measurements in model mm from the assembled asset. Each row uses the full shaft and seat solids at the named end. The annulus in group 001 around the counter leaves much more space than its bushing. This is a reason to review the annulus assignment and the real journal shoulder. It does not establish a second working bearing.

| Journal                        | Surrounding group and finish | Z overlap | Nearest gap |
| ------------------------------ | ---------------------------- | --------: | ----------: |
| Coupling lower                 | 024 steel                    |     0.102 |    0.025147 |
| Coupling upper                 | 024 ruby                     |     0.163 |    0.017937 |
| Transfer lower                 | 005 ruby                     |     0.065 |    0.017962 |
| Minute counter, hand end       | 001 brass                    |     1.489 |    0.024821 |
| Minute counter, second annulus | 001 ruby                     |     0.160 |    0.070126 |
| Hour recorder, short end       | 007 brass                    |     0.248 |    0.015597 |
| Hour recorder, hand end        | 068 steel                    |     0.088 |    0.017006 |

### Switching and reset

| Group              | Visible shape and role                                                                                                | Model limits                                                                                                                        |
| ------------------ | --------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------- |
| 036 `cam`          | Stacked lobed plates, recessed teeth and pins, [DTK 13](REVISION-61.md).                                              | Flanks and lift timing reconstructed. Red tracking mark is illustrative.                                                            |
| 037 `camPivot`     | Broad slotted head over cam.                                                                                          | Hidden stepped shoulder estimated.                                                                                                  |
| 038 `hammerFeet`   | Working ends of the rear fork.                                                                                        | Two rectangular surfaces model the faces. No evidence of separate loose blocks.                                                     |
| 039 `hammer`       | Open fork, tapered branches, hook and collared pivot, DTK 9–11.                                                       | Heel ramp, contact depths and spring loading unresolved.                                                                            |
| 040 `brake`        | [One-hole upper lever and two-hole lower yoke](REVISION-45.md), connected by stud.                                    | Two physical plates move as one in the model. Shoe depth and rigid connection inferred.                                             |
| 041 `upperLever`   | [Slotted blade](REVISION-72.md) and prongs flanking pawl.                                                             | Cup under fork is a model addition. Stud joins shoe and blade. Shoe follows during use and stays at bridge level during separation. |
| 042 `resetTrip`    | Short rocking yoke with cheek, eye and nose.                                                                          | Historical name. Returns upper input. No demonstrated second reset rocker here.                                                     |
| 043 `tripSpring`   | [Open loop](REVISION-60.md), pierced base and notched end.                                                            | Anchored bend simulated. Notched tip visible after the small rocker comes away in DTK 12. Contact load unknown.                     |
| 044 `hammerBolt`   | Shouldered sliding catch pin with narrow ends, DTK 14–15.                                                             | Captures raised hammer. Axial seating and travel inferred.                                                                          |
| 045 `boltSpring`   | U-shaped wire ending in a short right-angle bend, DTK 15.                                                             | Moving leg and fixed bend in `boltGuide` represent one wire. Section estimated.                                                     |
| 046 `boltGuide`    | Elongated opening left in plate, DTK 18.                                                                              | Rails stand in for slot edges. DTK 15 shows only pin and wire loose. No separate guide confirmed.                                   |
| 047 `brakePivot`   | Large fixed slotted screw through brake eye.                                                                          | Pilot diameter and hidden shoulder inferred.                                                                                        |
| 048 `startPivot`   | Two slotted guide heads above long slots.                                                                             | Separate guides. Hidden pilots and relative heights estimated.                                                                      |
| 049 `buttonScrews` | One broad operating-yoke screw.                                                                                       | Stepped seat stays on bridge. Thread depth unknown.                                                                                 |
| 050 `levers`       | Multiple posts and screws, remote carrier retainer, spring seats and forked [runner friction spring](REVISION-15.md). | A grouping of fittings. The split-eye fitting and bridge eccentric are separate.                                                    |
| 051 `camJumper`    | Short curved leaf and pierced fixing foot.                                                                            | Holds cam index. Small contact end inferred.                                                                                        |
| 052 `hammerSpring` | Long curved return leaf with three-hole root and a widened tip, DTK 10.                                               | Distinct from cam jumper. Root location needs review above.                                                                         |
| 053 `switchTail`   | Long curved yoke with end cap and large eye.                                                                          | DTK 8 shows a projecting pin on the loose yoke. Its link through the plate to the hour switch is inferred.                          |
| 054 `supports`     | Slotted shoulder screw for long yoke.                                                                                 | Hidden pilot estimated.                                                                                                             |
| 055 `pawl`         | Short pointed plate and raised pin, [DTK 13](REVISION-72.md).                                                         | Pin distinct from pusher stud. Bearing under fork unresolved.                                                                       |
| 056 `lowerLever`   | Lower pusher end near bolt.                                                                                           | Translating pierced shoe illustrates transfer. No separate lever identified.                                                        |
| 057 `resetScale`   | No physical equivalent.                                                                                               | Teaching overlay including rings, ticks and triangles. Exclude from parts counts.                                                   |

The raised pin on the pointed pawl in DTK 12–13 is separate from the pusher-end stud. The short rounded triangular piece appears with a large eye and a much smaller pin in the loose batch. Its role as the return yoke is inferred. The specific rounded wedge near the cam follower mentioned in the supplied report cannot be assigned as a separate block from the installed view. The cup below the prongs, simplified slot rails, moving pusher shoe and hidden connections remain physical approximations in the asset. Their appearance in the viewer does not establish the existence of additional Omega parts.

### Dial-side recorder and inputs

DTK 2–4 exposes the hook, long spring and short rocker before and after removal. DTK 37–40 shows the broad lower cover, two loose screws, then a gray disc, bent lever and short folded strip. These support the shape assignments. The recorder, brake, reset and transmission roles below are interpretations. The hidden face of the hour cam and the return driver remain unresolved.

| Group                                      | Visible shape and role                                                                         | Model limits                                                                          |
| ------------------------------------------ | ---------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------- |
| 061 `hourClutch`                           | Barrel pinion beside a four-window, two-screw friction spring, DTK 32.                         | Pinion and spring belong to different groups. Slip is prescribed. 43 teeth uncertain. |
| 062 `hourRecorder`                         | Gray fine rim, off-axis port, rivet and stepped post, DTK 39–40.                               | 72 teeth modeled. Underlying reset heart profile obscured.                            |
| 063 `hourLock`                             | [Offset arm with large eye and smaller hole](REVISION-7.md), hook and raised tail pin.         | Concave shoe and direct tooth braking inferred.                                       |
| 064 `hourSwitch`                           | Short rocker, wide eye, smaller screw at tip.                                                  | Through-plate drive face hidden.                                                      |
| 065 `lockSpring`                           | Long curved leaf, hooked end and broad pierced fixing, DTK 2–4.                                | Return force and final release path unresolved.                                       |
| 066 `hourHammer`                           | Long bent hammer with broad head, raised tab, stud and hooked heel, DTK 39–40.                 | Working plane and last return interval prescribed.                                    |
| 067 `hourSlide`                            | Short folded strip alongside heel, DTK 40.                                                     | Take-up, underside and return driver unresolved.                                      |
| 068 `hourBridge`                           | Broad curved bridge, scalloped inner edge, two screw seats, jewel and smaller seat, DTK 37–39. | Post assignment and depth uncertain.                                                  |
| 097 `lowerSleeve`, 098 `upperSleeve`       | Stationary collars around pusher rods.                                                         | Internal travel stops and sealing arrangement unresolved.                             |
| 099 `lowerPusher`, 101 `upperPusher`       | Cylindrical button caps on either side of the signed crown.                                    | External profile visible. Interior retention and return springs unresolved.           |
| 100 `lowerPusherRod`, 102 `upperPusherRod` | Lower input widens near folded slide. Upper input approaches blade.                            | Continuous hidden linkage, tip depth and cap sockets estimated.                       |

## Engagement and handoff checks

[The motion test](evidence/chrono_states.py) identifies each rim by both rows of exported tooth corners. It holds the driver still and rotates the other rim through 31 intermediate phases within one tooth pitch. Every in-mesh pair clashes in all 31 forced phases. The withdrawn coupling clears the runner in all 31. Actual production poses retain positive gaps on these teeth. The model deliberately allows contact at the hammer faces. In separate in-memory trials, reverting either face’s bearing labels triggered the registration check. Applying the held brake angle during the Start stroke at sample 15 triggered the handoff check even though the shoe still cleared the rim by 0.001183 model mm.

| Pair                       | Tip overlap in Z | Radial overlap at resume | Resume gap | Held gap |
| -------------------------- | ---------------: | -----------------------: | ---------: | -------: |
| Drive to coupling          |            0.096 |                   0.1517 |   0.001279 | 0.001290 |
| Coupling to runner         |            0.092 |                   0.0767 |   0.000849 | 0.117384 |
| Transfer to minute counter |            0.180 |                   0.2619 |   0.003476 | 0.003476 |
| Hour clutch to recorder    |            0.107 |                   0.0894 |   0.001144 | 0.001144 |

Over 391 samples covering Start, Stop, restart, minute pickup and two resets, the brake shoe gap ranges from 0.001131 to 0.226669, the hour lock from 0.011980 to 0.267943 and the minute jumper from 0.006011 to 0.007012. The test requires brake and hammer release before possible mesh, continuous drive to the coupling, a withdrawn coupling during reset, the rear faces staying down at zero, and the hour lock returning after its hammer rises. These are sampled clearances in model mm. Neither the motion nor the static photographs establish actual load transfer, timing or freedom from interference between samples.

Run at the repository root with Python, NumPy, trimesh, python-fcl, Shapely and the project’s Node version.

I also tested five in-memory defects against the bridge check. Restoring the former tie failed the mounting check. Substituting the unpierced deck made the shank gap zero. Raising the projection by 0.175 or the land by 0.010 broke the axial joins. Moving the shank sideways by 0.060 failed its receiver alignment.

The default bridge check limits further regression while reporting unresolved supports. Add `--require-post-seats` to test the hypothesis that the two post caps seat fully against the flat underside. **Both fail on the current export.** The hypothesis is a model construction check. It does not establish how Omega attaches the rocker and spring.

```sh
python scripts/moonwatch/evidence/chrono_bridge.py
python scripts/moonwatch/evidence/chrono_states.py
```
