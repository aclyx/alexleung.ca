# The hour hammer, its bearings and the lower setting screw

## What to look for

Open Chronograph, then Hour lock & reset. Stop the chronograph with elapsed time on the dial and press Reset. The lower pusher moves the folded slide. The slide first takes up space beside the curled heel. The heel turns the hammer on a post under the hour bridge. A second pin near the head pushes the lock aside before the flat reaches the heart on the hour recorder. The return leaf brings the lock back as the slide withdraws.

The hour hand at six and its heart share an axis. The timing hand at the center and the minute counter at three use the rear hammer. The elapsed-hour mechanism has its own hammer. In the reconstruction the barrel can continue turning under the slipping drive while the stopped recorder is held. Loads, hidden contacts and the order within a press still need direct observation.

## What the source shows

The [DTK repair](https://ameblo.jp/t-watch-blog/entry-12959707282.html) and the [3861 film](https://www.youtube.com/watch?v=gJDGvSYPijA&t=271s) show the same service sequence. Count them once. Inspect [the installed hammer](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/4a/0d/j/o1080086415760513641.jpg) and [the loose parts](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/7b/a5/j/o1080060715760513642.jpg) together. The latter shows the post, bent neck, short lip and pin. The [next removal](https://www.youtube.com/watch?v=gJDGvSYPijA&t=291s) locates the plate relative to the winding and setting wheels. These are disassembly views. They do not establish the reset speed, spring force or hidden section.

## What changed

- The old pivot was at (−9.18, −5.45). The round feature in the bridge was at (−8.09, −6.23). Their centers differed by 1.34 model mm. The new hammer, upper bushing and lower plate bearing use the same (−8.45, −5.97) axis. The polished end belongs to the rotating part. The two bearing walls belong to the bridge and the dial plate.
- The lower fixing moves from (−10.12, −1.71) to (−9.85, −2.32). Its hole, head, shank, marker and plate boss move together. The folded strip remains 1.64 model mm wide. Its center now runs 0.39 model mm to one side of the pusher axis. Only the driving flat below it contacts the heel. Both callouts follow the new geometry.
- The hammer neck bends around the recorder and carries a lip above the raised pin. The model uses a working normal of −49 degrees for both the head and the heart. The pin drives a ramp inclined by 0.221 radians. The pin center runs between 6.22 and 7.93 in the local frame of the ramp. The working face spans 5.89 to 8.04. These choices preserve the available travel, lift and bearing support. They are estimates.
- A first trial using −43 degrees cleared the screw but lifted the brake too far. Reducing the ramp lift alone left only 0.131 model mm before motion from six elapsed hours. The final pair restores the original clearance checks. A second problem appeared only on disassembly. Trimming the unused end of the ramp clears the hour bridge during axial removal.

## What changed in the measurements

The kit checks the bytes of DTK 0, 39, 40 and 42 against the source manifest. It fits similarity and affine cameras from register and setting axes, holding both revised centers out. The 18 fits are correlated. The same frames informed the reconstruction. The four additional rim fits check sensitivity to inclination. Lower error is better for points. Higher intersection over union is better for outlines.

| Measurement                           |    v23 |    v24 |
| ------------------------------------- | -----: | -----: |
| Pivot, 18 fits, mean px               |  37.87 |  12.38 |
| Lower fixing, 18 fits, mean px        |  24.56 |   7.39 |
| Pivot, four rim fits, model mm        |  0.944 |  0.204 |
| Lower fixing, four rim fits, model mm |  0.625 |  0.226 |
| Installed hammer, eight masks         | 43.50% | 70.72% |
| Installed slide, eight masks          | 17.45% | 59.85% |
| Loose hammer, 27 masks                | 46.44% | 76.75% |

All of these paired comparisons improve. The independent variables in the loose-part fits are the degree of foreshortening, post pick and threshold. The original setting study gives 26.22 to 7.08 px on the lower fixing with the same six-axis registration. The upper fixing remains at 4.48 px. The older three-axis slide fit drops from 77.90% to 74.46%. The five-axis fit rises from 71.77% to 76.31%. Those two fits use the hammer as a camera anchor.

Keep the original landmark register. Its 4:31 pivot error rises from 3.54 to 15.49 px. Five slide picks and the 4:19 plate pick worsen as well. One 4:32 slide pick now exceeds 20 px. A fresh second movement, a view normal to the plate and a continuous stroke with the bridge lifted would distinguish a camera error from a remaining error in the fold.

## Regression checks

Run from the repository root with the versions in the README. Use an empty output directory. The validation kit includes the additional photograph, section, removal and browser tools.

```sh
RUN=$(mktemp -d)
node scripts/moonwatch/build.mjs
node scripts/moonwatch/verify.mjs
yarn jest --watchman=false --runInBand src/features/moonwatch
python3 scripts/moonwatch/evidence/reset.py > "$RUN/reset.csv"
python3 scripts/moonwatch/evidence/lock_return.py > "$RUN/lock-return.csv"
python3 scripts/moonwatch/evidence/assembly.py > "$RUN/assembly.log"
python3 scripts/moonwatch/evidence/all_pairs.py > "$RUN/all-pairs.log"
```

The 1,800 radial probes sample two bridge levels and three plate levels. The fold gauge samples both exposed margins of the steel strip, separate from the lower driver. The analytic test uses the circumscribed heart to bound every starting angle at 2,001 hammer openings. The mesh test checks 19 initial readings through 201 steps. The closest lock-to-recorder distance must exceed 0.15 model mm at both ends of every moving interval.

The collision check now reads the normal and seat distance from the same motion export. A closed float32 pair can have a tiny positive gap. In this case both closest points must be on the working plane within 0.00002 model mm and within the heart height. Every intersecting pair still receives the triangle test. Any unrelated intersection fails. The slide, shaft and lock dimensions are reconstruction values. A test pass gives no manufacturing tolerance.
