# Runner, staff and minute pickup

## What the teardown resolves

[DTK 18](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/36/bd/j/o1080086415760513397.jpg) shows the installed runner and transfer. The outer wall of the large opening turns inward near its far end. Register the 800 px print at the staff (408,272) and round port (440,245). The gold edge turns in by about 7.4–7.8 px near 172° clockwise from the port. This compares the local minimum radius with the shoulders at 148–158° and 183–186° using three red-minus-blue thresholds. The inside strip turns gold again near 193–196°. Glare and small changes in the center shift these estimates. The model gives the tongue 0.325 of inward reach and continues the opening to 194.5°. Cutting this profile through the full web is an inference. The dark area could include a shallow recess or shadow.

[DTK 19](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/76/02/j/o1080060715760513400.jpg) shows the thin rim, stepped center and long shaft obliquely. Orient the long shaft horizontally to the right. With the port, near wall and rib provisionally identified, the simulated pickup projects above the shaft while the extra gray shoulder projects below it. The [friction spring](REVISION-57.md) has two tips at that axis. Neither view resolves the pickup's shape, fastening, preload or release on reset. Both views come from one service.

## One possible drive interface

The previous web and backing were solid through the staff. They intersected it even when the display applied a different angle to the fine teeth. Below them, the pickup could rotate freely around a circular staff through a complete turn. The new model cuts two flats into the existing staff. They run parallel to the pickup bar. The web fits over the staff with enough angular room for the model's tooth alignment correction. The pierced backing now has a raised center seated against the web. The pickup collar fits the same flats more closely, with room to slide radially along them. These are inferred surfaces in existing solids. There is no new pin, key or separate clutch.

| Interface                            | Modeled fit in mm                                                |
| ------------------------------------ | ---------------------------------------------------------------- |
| Staff                                | Radius 0.320, 0.528 across opposing flats                        |
| Web                                  | Radius 0.3215, 0.5428 across flats, Z 2.678–2.780                |
| Backing                              | Circular bore radius 0.3215, Z 2.474–2.525, hub reaches 2.678    |
| Collar                               | Rounded ends at radius 0.345, 0.5286 across flats, Z 2.260–2.471 |
| Fork to collar and collar to backing | 0.003 each                                                       |

Relative rotation now has geometric stops in both directions. Motion is still prescribed. The simulation does not calculate friction, backlash under load, elastic return or contact force. A running gap does not prove torque transmission. Part 035 remains a functional approximation pending a clear view of the concealed face.

The original nose, pivots, minute ratios, timing and hand positions are unchanged. During forward recoil the nose backs off the tooth while the counter holds. During reset the entire pickup can move inward by up to 0.019 as the two hearts return independently.

## Offline checks

Run from the repository root in the assembly evidence environment.

```sh
python scripts/moonwatch/evidence/pickup_seat.py
python scripts/moonwatch/evidence/pickup.py > /tmp/pickup.csv
```

- [The seat check](evidence/pickup_seat.py) resolves the staff by its motion tag. It checks the web and backing at the relative phases from operating, control and clutch poses, including partial reset. A separate ±2.25° sweep allows for arc sag between samples. The minimum web margin is 0.00050 and the backing margin is 0.00125. Forcing 2.5° of relative rotation hits the web in either direction.
- At 181 orientations and full withdrawal the collar retains both axial gaps and about 0.00030 at the drive flats. A 0.15° turn in either direction hits a flat with the pickup extended or withdrawn. Moving the collar axially by 0.004 hits a face. A 0.030 translation along the slot hits the staff. Passing the previous GLB as an argument fails the pierced-solid check.
- On seven loaded beats the nose backs away, the transfer, counter and jumper hold, and the counter resumes advancing. Adding 0.002 radians of forward travel against each held tooth causes interference. Five resets span both sides of the minute return boundary. All 1,005 poses clear. Suppressing radial retreat at the 31 poses exceeding 0.018 causes interference in every case.
- [The longer stroke sweep](evidence/pickup.py) checks 330 resets plus a natural crossing. The 1,772 loaded samples give 0.000259–0.000537 tip clearance. These distances describe the meshes only.
