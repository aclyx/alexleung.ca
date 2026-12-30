# Chronograph, pushers and recorders · calibre 3861

The [later service fit](SERVICE-FIT.md) revises the staffs, spring contours, cam journal and the screw by the hammer bolt. The numerical tables below record the earlier inspection.

The two large jewels on the detached chronograph bridge had **reversed identities on both faces** in [the photo index](PHOTO-INDEX-31.csv). The minute jumper and its leaf spring are separate pieces. The first model put the lower pivot outside the flat underside. The [refit](#detached-bridge-refit) checks the whole assembly on both sides, including the rocker and spring mountings.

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

[The bridge check](evidence/chrono_bridge.py) uses the two large jewels to set scale, orientation and translation. Reflect the underside relative to the upper view. Predict the **small transfer bearing** without using it for registration. The narrow journals now overlap their pivots axially by 0.187 each. The nearest shaft-to-ruby gap is 0.017986 model mm at all three. The test separates each journal from its broad lower recess.

| Source, native width 1080 px                                                                          | Runner, minute counter | Transfer error before |    After |
| ----------------------------------------------------------------------------------------------------- | ---------------------- | --------------------: | -------: |
| [DTK 16](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/fc/37/j/o1080060715760513391.jpg) | marks 2 and 4          |             219.45 px | 12.59 px |
| [DTK 17](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/f5/92/j/o1080060715760513394.jpg) | marks 1 and 3          |             212.35 px |  5.88 px |

The [800 px measurements](evidence/recorder.py) agree on the ordering. The modeled screw projects about 6 px from DTK 16 mark 1. Installed, that location holds the slotted head. Detached, the opening is stepped and shows light through it. Mark 5 is on a loose threaded screw. DTK 17 shows **two round projections on separate raised lands**. Neither is coincident with the jumper pivot or the leaf attachment. Their locating function is inferred.

## Detached bridge refit

The [previous bridge](https://github.com/aclyx/alexleung.ca/commit/2aa1c8c33879e1dfc50b97be3082ddb7712ae503) had the right number of underside lands. Its small opening almost hid the transfer jewel. The upper fitting and the pivot carrying the jumper were on different axes. A smooth shank represented the loose screw.

![Before and after views of the underside and engraved face](evidence/chrono-bridge.webp)

The left column uses the DTK 17 camera and the right column uses DTK 16. The crop stays fixed, so the previous bridge extends out of the top frame. These are renders of the exported solids in the ready pose with the fixing laid alongside. The top views include the corresponding viewer lettering. Compare with the two photographs linked above.

**Observations.** Page 7 of the [DTK 3861 service](https://ameblo.jp/t-watch-blog/entry-12959707282.html) shows the engraved face (16), underside (17) and exposed train (18). Both faces show three pierced rubies, a port and a loose screw. On 17 the projections sit on different lands. The broad land has two deep arcs. The narrow spring ends at a split oblong. The hooked arm has a gold-colored collar. The screw has a tall head, short plain neck and helical profile. The screw opening is wider on the engraved face. The [hook and split clamp](JUMPER-FIT.md) are distinct from the two locating projections.

**Registration.** These are two faces of one part from one service. The [orthographic fits](evidence/bridge_views.py) use the three jewel centers, port and main screw opening in the original 800 × 450 frames. On 16 the far exit of the screw bore also constrains tilt. The RMS residual across the five shared controls is 3.19 px on 16 and 1.73 px on 17. The model heights set parallax. Keep both cameras fixed between exports. The edges and spring do not set the cameras, but informed the shapes. All errors below are in native pixels.

| Surface              | Before | Refit | Measurement                                    |
| -------------------- | -----: | ----: | ---------------------------------------------- |
| 17 upper edge        |  22.90 |  2.83 | Mean absolute vertical miss across 229 columns |
| 16 upper edge        |  22.67 |  6.09 | Same over 536 columns                          |
| 17 broad land        |   7.15 |  1.76 | Mean nearest projected edge at 14 points       |
| 17 transfer arc      |   8.31 |  1.35 | 11 points                                      |
| 17 counter arc       |  16.36 |  0.68 | 14 points                                      |
| 17 end land          |   6.22 |  3.05 | 16 points                                      |
| 17 edge by clamp     |  38.35 |  8.28 | 6 points                                       |
| 16 end               |   4.04 |  4.90 | 10 points                                      |
| 17 rocker            |  12.63 |  1.52 | 20 points                                      |
| 17 spring centerline |  15.11 |  0.95 | 5 points                                       |
| 17 clamp             |  19.07 |  1.42 | 7 points                                       |

The [contour test](evidence/chrono_contour.py) covers 135 manual edge picks plus the two sets of columns. Moving the grayscale cutoff from 220 to 205 or 235 gives mean vertical errors of 2.69–2.98 px and 5.93–6.17 px. The end on 16 gets slightly worse. The extra metal backs the narrow land and clamp. Only 0.057 mm of flat remains beyond the clamp’s upper rim. The inspection port, diagonal between the large jewels, wheel axes and deck planes at Z 3.37 and 3.80 are unchanged.

**Bearings.** [Depth testing](evidence/bridge_bearings.py) projects every triangle of the exported bridge. Measure half the visible width and height of each ruby and average them. For the photograph, require both red and blue to exceed green by 8, 15 or 25 levels. The ranges reflect edge sensitivity. Light through a hole is a separate test.

| DTK 17 apparent radius | Photo range | Before | Refit |
| ---------------------- | ----------: | -----: | ----: |
| Runner                 | 24.75–26.50 |  14.50 | 26.00 |
| Minute counter         | 25.75–28.25 |  13.00 | 26.25 |
| Transfer               | 18.25–20.25 |   3.00 | 20.00 |

The three apertures now pass light from both camera angles. On 16 the projected radii remain 26.75, 26.75 and 20.75 px. Each station has one turned, pierced stone, an exposed upper surround and clearance for the arbor shoulder below. The narrow journals and oil recesses are reconstructions. The three broad shoulders clear the rubies by 0.04065, 0.08427 and 0.04000 model mm after the [transfer thrust correction](TRANSFER-FACE.md#keep-both-pivots-seated). Across a whole turn the runner, counter and transfer clear the broad land by at least 0.358, 0.508 and 0.190 model mm respectively, using the maximum radius of every overlapping wheel solid.

**Screw.** The [screw test](evidence/bridge_screw.py) compares silhouette widths along the shaft after normalizing by head diameter. At grayscale thresholds 125, 165 and 205 and inclinations of 3°, 6° and 9°, the width-profile intersection over union rises from 0.465–0.548 to 0.912–0.958. The visible repeat intervals of 11.17 and 10.69 px give pitch/head diameter of 0.148–0.153. The model uses 0.248/1.620, or 0.153. Its 7½ turns, runout and seat depth are estimates. The head bears at Z 3.398 and clears the glass by 0.270. Including the crests, the shank clears the deck, underside land, train face and train bridge body by 0.13603, 0.11272, 0.02961 and 0.01761 model mm. A smooth receiving bore allows axial separation. This test cannot establish thread engagement or preload.

**Location and support.** The round and elongated openings remain after the bridge comes off in DTK 18 and 21. The [mounting check](evidence/chrono_bridge.py) also fits an affine camera first with the three jewels and then with the screw and available port. The following errors use the expanded fit. The columns refer to the round and elongated openings in that order. The oblique faces lie at different heights, so a single plane cannot register all of them exactly.

| Frame               | Picks                |      Before |       Refit |
| ------------------- | -------------------- | ----------: | ----------: |
| 17 projections      | (231,132), (499,59)  | 5.41 / 8.24 | 0.94 / 4.72 |
| 18 recorder exposed | (516,331), (662,291) | 6.04 / 4.23 | 3.55 / 6.29 |
| 21 recorder removed | (506,343), (654,309) | 2.70 / 4.38 | 1.77 / 2.90 |

The corresponding flat ends in 17, excluding shaded sides, miss (231,128) and (499,56) by 2.65 and 3.89 px with the 3D camera. The second opening in 18 fits less closely. Both pilots have model radius 0.475. At (−2.16, 4.74) the first enters by 0.221 with 0.04461 side clearance and a 0.040 margin over the full balance sweep. At (−8.14, 7.375) the second enters by 0.311 with 0.03523 clearance. The land footprints have 100% and 98.5% backing on the deck and overlap 93.3% and 66.4% of their own areas on the receiver. The display gap is 0.004. Exact locating function, pin heights and contact pressure are unknown.

The jumper and spring post caps touch the underside at Z 3.370 with full coverage. A deliberately oversized extension of the west fitting hits the jumper at all 145 sampled angles. The stepped journal leaves the rocker free. Minimum clearances against the bridge over 1,052 operating poses are 0.419216 for the jumper and 0.381141 for the flexing leaf. The [mechanism comparison](JUMPER-FIT.md) details the shift to the adjacent tooth valley and the unchanged wheel and hand motion.

**Surface markings.** The engraved lettering is a viewer texture. A local trace follows the face in DTK 16 and the [installed views](BRIDGE-LETTERING.md). Across the same twelve registrations the mean normalized correlation of the curved line rose from 0.491 to 0.560. Two of four principal registrations show a small increase in radial error. The strokes are estimates. The export contains no separate lettering parts.

### Reproduce the comparison

The photo arguments are optional. For the supplied print, extract the original JPEGs with `pdfimages -j "$PDF" "$DTK/img"` into an existing directory. Use the raw export for the solid ranges. The following checks run locally.

```sh
git show 2aa1c8c33879e1dfc50b97be3082ddb7712ae503:public/assets/moonwatch/movement.glb > /tmp/before-bridge.glb
python3 scripts/moonwatch/evidence/chrono_bridge.py
python3 scripts/moonwatch/evidence/chrono_contour.py --before /tmp/before-bridge.glb --photos "$DTK"
python3 scripts/moonwatch/evidence/bridge_bearings.py --before /tmp/before-bridge.glb --photos "$DTK"
python3 scripts/moonwatch/evidence/bridge_screw.py --before /tmp/before-bridge.glb --photos "$DTK"
python3 scripts/moonwatch/evidence/minute_jumper.py --before /tmp/before-bridge.glb --photos "$DTK"
```

## Real features and model representations

The shape descriptions refer to visible or previously recorded features. The two secondary circles on the installed rear hearts are visible. The photos do not resolve through holes versus plugs or pins. DTK 13 shows several components after they came away as a batch. The model assigns their roles using the earlier installed views and the surfaces they can reach. Neither removal order nor still photos establish those contacts. Working roles and buried joints are mechanical interpretations. The links point to 3861 evidence or its archived measurements. The word “estimated” applies to hidden dimensions throughout.

### Wheels and supports

| Group              | Visible shape and role                                                                                         | Model limits                                                                                                                                             |
| ------------------ | -------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 022 `drive`        | Five straight spokes, open hub and toothed rim on the fourth axis, [DTK 26](REVISION-37.md).                   | The hub is stepped. A radial split is visible on one face. 80 repeats have strong image support. Tube fit and depth remain uncertain.                    |
| 023 `coupling`     | Smaller spoked wheel, pointed rim below cap, DTK 14 and 20.                                                    | Single 60-tooth level. Only partial arcs support the count.                                                                                              |
| 024 `arm`          | Arched carrier, split eye, through hole, triangular cap, jewel, screw and rounded [extension](REVISION-38.md). | Split fitting stays with the loose yoke in DTK. Fixed during modeled operation. Banking function, rotation, attachment and eccentricity remain inferred. |
| 025 `clutchSpring` | Curved leaf with a pierced foot and broad angled tip, DTK 7–9.                                                 | Model simplifies the real two-dot root and broad tip to a ring and round toe. Hidden bends and load inferred.                                            |
| 026 `runner`       | Fine central rim, open crescent, round port, rib and long staff, DTK 18–19.                                    | 160 points and alternate engagement are reconstructed. The [flatted seat and rim correction](PICKUP-SEAT.md) are inferred.                               |
| 027 `counter`      | Coarser rim, two dark arcs and an inset below the wheel, DTK 18–19.                                            | 30 positions. [Two deck cuts and a broad rim opening](RECORDER-FACES.md). Depth and attachment remain uncertain.                                         |
| 028 `minuteJumper` | [Hooked rocker](JUMPER-FIT.md) with a broad return.                                                            | Tapered shoe and rounded heel approximate the contacts. Exact tooth phase and retention are uncertain.                                                   |
| 029 `minuteLeaf`   | Separate long thin strip pressing on the rocker.                                                               | Modeled with a straight span and a moving angle. Loaded bend unresolved.                                                                                 |
| 030 `jumperSeat`   | Separate pivot and oblong spring clamp, DTK 17.                                                                | Both ends seat separately against the underside. See registration above.                                                                                 |
| 031 `heart`        | Rounder cam on seconds staff, second round mark.                                                               | Working flat reconstructed. Blind mark inferred. Dark line and white dot are teaching marks.                                                             |
| 032 `minuteHeart`  | Minute cam with long flat and a second round mark.                                                             | Fitted central bore and [blind second mark](RECORDER-FACES.md). Same teaching marks. Flat heights unresolved.                                            |
| 033 `works`        | Engraved lobed bridge, three stone seats, inspection port, slotted head and two round fittings.                | Threaded fixing, three pierced rubies and two locating projections. The hidden fits are estimates.                                                       |
| 034 `transfer`     | Small warm-colored wheel with a central stepped arbor, DTK 18–19.                                              | 20 teeth and a [plain pierced face](TRANSFER-FACE.md). Jewel location is clearer than thrust support or fastening.                                       |
| 035 `finger`       | DTK 19 shows an unidentified gray edge on the loose runner.                                                    | The [sliding collar](PICKUP-SEAT.md) needs outward restraint to drive. The hidden joint and return remain unresolved.                                    |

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
| 044 `hammerBolt`   | Shouldered sliding catch pin with narrow ends, DTK 14–15.                                                             | The shoulder catches the raised hammer. The lower end runs in the train bridge. Seat and stroke inferred.                           |
| 045 `boltSpring`   | U-shaped wire ending in a short right-angle bend, DTK 15.                                                             | Moving leg and fixed bend in `boltGuide` represent one wire. Section estimated.                                                     |
| 046 `boltGuide`    | Fixed return of the bent wire in DTK 14–15.                                                                           | The slot belongs to 002. No additional liner. The end of the short leg sits on the lip.                                             |
| 047 `brakePivot`   | Large fixed slotted screw through brake eye.                                                                          | Pilot diameter and hidden shoulder inferred.                                                                                        |
| 048 `startPivot`   | Two slotted guide heads above long slots.                                                                             | Separate guides. Hidden pilots and relative heights estimated.                                                                      |
| 049 `buttonScrews` | One broad operating-yoke screw.                                                                                       | Stepped seat stays on bridge. Thread depth unknown.                                                                                 |
| 050 `levers`       | Multiple posts and screws, remote carrier retainer, spring seats and forked [runner friction spring](REVISION-15.md). | A grouping of fittings. The split-eye fitting and bridge eccentric are separate.                                                    |
| 051 `camJumper`    | Short curved leaf and pierced fixing foot.                                                                            | Holds cam index. Small contact end inferred.                                                                                        |
| 052 `hammerSpring` | Long curved return leaf with three-hole root and a widened tip, DTK 10.                                               | Distinct from cam jumper. Root location needs review above.                                                                         |
| 053 `switchTail`   | Long curved yoke with end cap and large eye.                                                                          | DTK 8 shows a projecting pin on the loose yoke. Its link through the plate to the hour switch is inferred.                          |
| 054 `supports`     | Slotted shoulder screw for long yoke.                                                                                 | Hidden pilot estimated.                                                                                                             |
| 055 `pawl`         | Short pointed plate and raised pin, [DTK 13](REVISION-72.md).                                                         | Pin distinct from pusher stud. Bearing under fork unresolved.                                                                       |
| 056 `lowerLever`   | End of 100, under the bolt in the model.                                                                              | Hidden ramp inferred. DTK 12 and 14 show the screw and wire, with no evidence of a separate shoe.                                   |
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
| 100 `lowerPusherRod`, 102 `upperPusherRod` | Lower input widens near folded slide. Upper input approaches blade.                            | Hidden linkage, contact depth and fit to the cap shafts estimated.                    |

## Engagement and handoff checks

[The motion test](evidence/chrono_states.py) identifies each rim by both rows of exported tooth corners. It holds the driver still and rotates the other rim through 31 intermediate phases within one tooth pitch. Every in-mesh pair clashes in all 31 forced phases. The withdrawn coupling clears the runner in all 31. Actual production poses retain positive gaps on these teeth. The model deliberately allows contact at the hammer faces. In separate in-memory trials, reverting either face’s bearing labels triggered the registration check. Applying the held brake angle during the Start stroke at sample 15 triggered the handoff check even though the shoe still cleared the rim by 0.001183 model mm.

| Pair                       | Tip overlap in Z | Radial overlap at resume | Resume gap | Held gap |
| -------------------------- | ---------------: | -----------------------: | ---------: | -------: |
| Drive to coupling          |            0.096 |                   0.1517 |   0.001279 | 0.001290 |
| Coupling to runner         |            0.092 |                   0.0767 |   0.000849 | 0.117384 |
| Transfer to minute counter |            0.180 |                   0.2619 |   0.003476 | 0.003476 |
| Hour clutch to recorder    |            0.107 |                   0.0894 |   0.001144 | 0.001144 |

Over 391 samples covering Start, Stop, restart, minute pickup and two resets, the brake shoe gap ranges from 0.001131 to 0.226669, the hour lock from 0.011980 to 0.267943 and the minute jumper from 0.006001 to 0.006064. The test requires brake and hammer release before possible mesh, continuous drive to the coupling, a withdrawn coupling during reset, the rear faces staying down at zero, and the hour lock returning after its hammer rises. These are sampled clearances in model mm. Neither the motion nor the static photographs establish actual load transfer, timing or freedom from interference between samples.

Run at the repository root with Python, NumPy, trimesh, python-fcl, Shapely and the project’s Node version.

I also tested five in-memory defects against the bridge check. Restoring the former tie failed the mounting check. Substituting the unpierced deck made the shank gap zero. Raising the projection by 0.175 or the land by 0.010 broke the axial joins. Moving the shank sideways by 0.060 failed its receiver alignment.

The bridge check now requires both post caps to seat fully by default. The original `--require-post-seats` invocation still works. The assembly and axial checks restrict the interface to the shared plane with zero lift. These checks establish backing in the model. The attachment method remains uncertain.

```sh
python scripts/moonwatch/evidence/chrono_bridge.py
python scripts/moonwatch/evidence/chrono_states.py
```

## Which end travels with the case?

The uncased movement in [DTK 0](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/bd/8c/j/o1080086415760513221.jpg) and DTK 2, 4 and 6 retains the broad input ends. The background is clear beyond them. Earlier the uncased groups extended another 1.82 model mm at the upper end and 0.51 at the lower end. The broad faces now terminate 102 and 100. The narrow shafts remain with the moving case buttons 101 and 099. The angled face in 056 is still part of the lower input.

With the case fitted, the buttons and inputs retain their common displacement. The hidden joint is modeled as a 0.370 insertion into a blind seat in the broad end. Neither its construction nor the button retention and sealing arrangement can be read from these views. The [socket check](evidence/button_sockets.py) measures both the bare silhouette and the fitted joint in the export. It exercises Start, Stop, Restart, Stop and Reset with the sleeves and case in place.

### Do the hidden joints stop or return the buttons?

**In the model**, the button and input share a prescribed translation through 0.90 (upper) or 1.19 (lower) model mm. Their relative position never changes. The GLB leaves 0.009 between the shaft tip and socket floor and the same gap at the shoulder. The minimum radial clearance bound from the tessellated bore is 0.01419. No push force crosses those gaps in the simulation.

The offline check moves one part independently, using only triangles of 101/102 or 099/100. Moving the button inward or the input outward by 0.008 leaves about 0.001. At 0.010, separate intersection points must occur at the shoulder and the floor. Offsetting the shaft by ±0.014 across the watch or through its thickness still clears the bore. At ±0.020 it must strike the corresponding wall. Reversing the axial motion is different. Withdrawal samples through 0.380 clear the joint, including a position beyond its entire insertion depth.

These controls test the modeled fit. They do not locate a real travel stop, demonstrate retention or identify the source of return force. To resolve those questions, inspect both buttons from inside the empty case, record the release order and photograph each removed button, shaft and sleeve from the side and end. Compare rest, full press and release against a fixed case landmark with the movement removed and then installed. A stop needs an identifiable contact at the travel limit. A return mechanism needs a visible load path and evidence of what restores the cap when released. The present teardown leaves those identities and the sealing arrangement open.

```sh
python scripts/moonwatch/evidence/button_sockets.py > /tmp/button_sockets.csv
```

### Which motion should the bridge clearance check use?

The minute jumper rotates and the minute leaf remains clamped. The viewer deforms the blade with the jumper angle. Testing the leaf as a rigid part at its single mounting angle omitted every change in shape. [The bridge test](evidence/chrono_bridge.py) now calls the same bending function before applying the mounting angle. It requires more than 50 distinct blade shapes in addition to more than 50 distinct driver angles.

The 1,052 poses include 145 jumper angles and 143 distinct deformed shapes. Minimum clearance to the deck is 0.419216 for the jumper and 0.381141 for the blade. Extending the west pin through the deck still intersects the jumper at all 145 angles. Freezing the blade at a single shape fails the shape count.
