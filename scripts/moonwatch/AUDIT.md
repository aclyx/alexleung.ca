# Original clutch and movement audit

This page records the earlier 43-group model. Its inventory, interference list and recording timings are historical. See [the current audit](CONTROLS.md) for the 92-group build, including the revised escapement, hands, cam profiles, reset and housing.

This report records the original clutch study. See [the dial and controls study](CONTROLS.md) for the new sections, current group counts and their checks.

This is an independent teaching reconstruction of the [sapphire Moonwatch](https://www.omegawatches.com/media/pdf/watches/product-sheet/world/en-gb/31030425001002-en-gb.pdf). It is suitable for explaining the mechanism. It cannot establish a service dimension.

## What changed

Open **Chronograph → Clutch**. The driving wheel stays meshed with the coupling wheel, even at rest. The moving connection is between the coupling and the central runner. Amber dashes mark the open junction. A solid green circle marks engagement. **Teeth** shows that junction at 13.5× camera zoom. The runner changes from gray to green, and a text label follows the arm. The same state appears under the chronograph bridge.

This earlier model put the pivot on the driving wheel. The [revised carrier](CONTROLS.md#what-moves-around-the-split-head) turns on the split eye. Its travel rolls the coupling wheel. On Start, the driver and runner share the six-beat clock. The display waits until the modeled tips can reach each other, then catches up to the pusher time. To register the fine teeth, the illustrated runner rim can shift by up to half a tooth. The rim adjustment leaves the displayed reading unchanged. This is a rendering convention.

## What can be measured

The model uses a 0.028 radian swing, about 1.604°, over 0.2 seconds of display time. Its pivot moves by 0.533% of the window diameter. Both inputs are estimates. The two transitions at tooth level in the 14.58-second MP4 play at one sixth speed. The return to the wide clutch view runs at normal playback speed.

A separate check reads the rendered MP4. It fits the outer profiles of the drive and coupling from unobscured arcs and measures their center-to-center bearing in image coordinates. At the same camera setting, eight samples of each state give median bearings of 129.695° before Start, 131.296° engaged and 129.680° after Stop. The difference of the unrounded values gives a 1.600° swing and a −0.015° return difference. These results check the renderer only.

| Nearest exported surfaces | Disengaged, 4 samples | Engaged, 10 samples |
| ------------------------- | --------------------- | ------------------- |
| Coupling to runner        | 0.097425–0.103263     | 0.011463–0.013092   |
| Brake to runner           | 0.002049–0.005960     | 0.124475–0.130041   |

Units are relative to an aperture of 27 model units. The teeth interleave with a small visual clearance and the shoe approaches the runner. The engine prescribes angles and readings. It does not calculate force transmission, friction or backlash.

## Physical evidence

The real 3861 travel, elapsed time of engagement and brake timing remain unverified. The [first clip](https://raw.githubusercontent.com/sameersharmadev/speedmaster/33e88d0cd36bc135623b5820683cb6634f520078/img/herovid.mp4) and [second clip](https://raw.githubusercontent.com/BankimKamila185/ecommerce-/caa44c5917814287397aabaaba02b4f42ea834c4/media/video/ef60b1c7785f4c8496a5608a9851e1b7.mp4) showed dial views. The [third clip](https://raw.githubusercontent.com/DC-BSU-RAK/assessment-2-web-development-project-spring-2025-aneekamemon/1be12a36689f1356cdd2295827a3447388159b17/videos/speedmaster.mp4) showed a closed back. The [fourth clip](https://raw.githubusercontent.com/iamtamilore/iamtamilore.github.io/fa1c615f64bd2ff5d710c22311febabafd704711/products/channels/luxury_archive/ep_speedmaster.mp4) showed a calibre 321. None supplied a usable view of the clutch switching on a 3861.

| Photograph                                                                                                                                                                        | Points | RMS error as a fraction of window diameter |
| --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | -----: | -----------------------------------------: |
| [A, construction photo](https://github.com/BankimKamila185/ecommerce-/blob/caa44c5917814287397aabaaba02b4f42ea834c4/media/image/Banner-Omega-Speedmaster-3861-Caseback_1100x.png) |     14 |                                     0.241% |
| [B, second caseback](https://github.com/jheype/watchify/blob/98ce246cd10e6436cc06305bfea3277a13c24091/assets/speedmaster-back.webp)                                               |      8 |                                     2.160% |
| [C, uncased upper bridge](https://github.com/sameersharmadev/speedmaster/blob/33e88d0cd36bc135623b5820683cb6634f520078/img/calibre3861.png)                                       |      2 |                                     0.378% |
| C, lower plane                                                                                                                                                                    |      1 |                                     1.629% |

The coupling center alone differs by 0.429% in A and 2.614% in B. Neither photo establishes the pusher state. A is the construction reference. B's largest discrepancy is 3.895% near the intermediate screw. The photos establish visible landmarks only. The two [3861 timing recordings](https://github.com/peterhudson/timegrapher-corpus) support the beat rate. Audio cannot determine these clearances.

For calibration, use a continuous real 3861 macro take with a legible calibre identification, a stationary camera and repeated start–stop cycles. Register each frame to fixed screws in the same plane. Fit drive and coupling centers, check whether the carrier really turns about the drive, and compare the median angle in each stationary state across cycles. Track the runner to verify the state. Use the original frame timestamps for duration and report variability and registration error. A calibrated scale is needed for millimeters. Authenticated photographs taken after removing each bridge and the dial are still required to check concealed shapes.

## Layer review

The following inventory covers all 43 exported groups. Cutaways isolate related parts. Some groups contain several solids or share a pivot.

### Caseback and bridge outlines

The sapphire-back view puts the crown on the left. The model keeps the visible pivot locations and adds relief under the bridges so the balance, train and chronograph clear them. Screw heights and hidden pockets are estimated.

`rim`, `bridge`, `works`

### Clutch, brake and reset

This earlier version used the driving wheel as the carrier axis. The shoe lifts off the runner on Start. Stop holds elapsed time while the drive continues. The hammer clears the nearby screw. Reset sets the hands to zero in code. The heart cams do not physically drive the return.

`drive`, `arm`, `coupling`, `runner`, `brake`, `levers`, `cam`, `hammer`, `heart`, `minuteHeart`

### Minute counter

The finger and transfer now face a tooth space at the minute boundary. Each completed minute advances the counter 12°. The transfer pivot is inferred from a visible jewel. The finger still intersects the transfer at some sampled positions.

`finger`, `transfer`, `counter`

### Barrel and going train

The barrel and lid turn together. The third arbor clears the fourth wheel. An 8× increase followed by 7.5× gives the required 60× change from minutes to seconds. The mainspring illustrates stored energy. Torque and winding are not simulated.

`barrel`, `lid`, `center`, `third`, `fourth`

### Escapement and balance

The roller jewel now reaches the lower star and the fork faces the roller. Two timing recordings support six beats per second. The eight-tooth star and pivot layout are hypotheses. The three impulse and locking interfaces still need a contact model.

`intermediate`, `escape`, `fork`, `roller`, `balance`, `spring`

### Mainplate and bearings

The plate separates the going train from the dial works. Pivot seats line up with the proposed axes. Their outlines, drillings and depths need service photographs. The 26-jewel marking describes the watch. The model shows a subset of those bearings.

`plate`, `dialPlate`

### Motion works and hour recorder

The hour wheel clears the cannon pinion. Two reversals give a 12∶1 reduction. A separate recorder stops with the chronograph while ordinary time continues. Its barrel connection, idlers and clutch construction are inferred.

`cannon`, `motion`, `hourWheel`, `hourClutch`, `firstIdler`, `secondIdler`, `hourRecorder`

### Dial and six hands

The hand hubs sit at separate heights. Small seconds runs at nine. Elapsed seconds uses the central hand, with 30 minutes at three and 12 hours at six. All three stop, resume and reset together. The 50-hour limit is a nominal timer.

`dial`, `hour`, `minute`, `second`, `sweep`, `minutes`, `hours`

## Assembly checks

The 43 groups give 903 distinct pairs. The surface test uses 481 assembled poses, including 360 successive beats and sampled engagement, release, resume, reset, balance and hour positions. That gives 434,343 group-pair checks. The separate pitch test checks 12 gear pairs plus the fine runner. The sampled clutch and brake clearances change in opposite directions as intended.

Eight pairs have shared axes, bearings or rigid connections. Four additional pairs still intersect at approximate working interfaces. The escape wheel and lever intersect in 475 poses, the escape wheel and roller in 38, the fork and roller in 7 and the minute finger and transfer in 10. These local overlaps prevent a claim of physically exact operation. The test cannot rule out collisions between samples, full containment, or interference between solids inside a group. It excludes the intentionally separated display poses.

A second sweep tests drive–coupling, coupling–runner, runner–brake and heart–brake for nine starting tooth phases at 0.1×, 1× and 60×. All 2,214 additional poses cleared these four tests. At accelerated playback the last shared drive beat stays visible for the first part of release while the tooth tips still overlap radially. The clock and reserve continue during this brief hold. Immediate Reset finishes lifting the arm before returning the hands.

## Reproduction

Run the commands from the repository root with its pinned Node version. The geometry generator uses Three.js and polyclip-ts for the modeled bridge reliefs. For the optional checks, use a Python environment containing NumPy, SciPy, trimesh and python-fcl. Install FFmpeg for the recording check.

```sh
yarn moonwatch:build
node scripts/moonwatch/verify.mjs
python scripts/moonwatch/evidence/assembly.py
python scripts/moonwatch/evidence/render.py path/to/Clutch-3861.mp4
yarn jest --runInBand --watchman=false src/features/moonwatch
```

The video script uses the framing, colors and times of this specific simulated recording. A real caseback requires separate camera registration and calibration. See [the technical notes](README.md) for the image controls, rate checks, and source links.
