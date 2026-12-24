# Calibre 3861 · second reconstruction

The GLB digest begins with `803f0b05dbf1`. The [dial study](CONTROLS.md), [service review](SERVICE-REVIEW.md) and [tooth counts](TOOTH-COUNTS.md) identify the source scales. This revision changes the winding train, selector, pawl, hour reset and bearing seats. It supersedes earlier estimates where they disagree. Model distances use a case width of 42. They give no manufacturing tolerances.

## Changes and limits

- Use the [exposed train and loose bridge](https://ameblo.jp/t-watch-blog/entry-12959707282.html) and [independent teardown](https://www.bilibili.com/video/BV1dUZ4B2EYr/?t=118) together. The still sequence and [WatchRepair TI](https://www.youtube.com/watch?v=gJDGvSYPijA) describe one teardown. The upper post above the setting bridge is a poor match for its screw. Fit the forked ends, two holes and the separate yoke post instead. Keep the conflicting older picks in the record.
- The single four-port wheel and the elapsed-minute arbor have separate concentric bearings. The winding pinion now meets a 40-tooth wheel with 20 estimated leaves. The 60-tooth ratchet turns the arbor. The click restrains unwinding. The yoke follows the stud in the stem groove and traverses a neutral interval before setting. Turning the hands slips the cannon pinion relative to the stopped train.
- The cam-facing pawl edge follows the cam. The restraint behind its post is unresolved. The operating cam lifts the two-face rear hammer on first start. The hour switch and the third heart work on the dial side. With the recorder held, the barrel spring slips over its loose pinion. The pinion stays in mesh. The modeled shoe bears on the recorder teeth. The precise holding surface is inferred.
- Reset travel is 1.19. The projected length of the heel stroke is 0.61805 from the estimated 1.95 arm. The first 48.06% takes up the free travel. Then the slide drives the heel, the hammer pin lifts the shoe, and the hammer turns the third heart. On release the lock returns. The numbers follow the model geometry. The duration and hidden forces remain estimates. A 0.5% step scan exposed an overlap at 73% and 88% of the demonstration. The shared shoe arc now ends at 1.28 radians, clear of the hammer corner in both directions.
- The crown winds the arbor relative to the drum. One full wind is 37.5 crown turns for 12.5 barrel turns. The train releases 1,080,000 half teeth over 50 simulated hours. Wheel ratios and recording state drive the six hands. On reset the contact solver can rotate the hearts and back-drive the slipping pinion while the barrel keeps moving forward.
- Stored work is the integral of a linear torque estimate. For a fraction q of full reserve the torque is 0.65 + 0.70q. The train consumes 0.32 per turn and the recorder takes 0.125 when running or dissipates 0.035 in slip. The residual feeds the regulator, which needs an assumed minimum 0.16. The minimum running margin is 0.045. A 10% reduction in preload would move it to −0.020 near exhaustion. A 10% increase in the combined load leaves 0.0005. These are sensitivity calculations. Amplitude, friction, inertia, recoil, actual winding efficiency and the escapement impulse durations lack measured parameters. The integrator uses a prescribed beat while powered.

## Reproduce from the project root

Use the pinned Node and Yarn versions with the project installed. The Python audits need numpy, trimesh and python-fcl. Store CSV output outside the asset tree. Run the Node export when geometry changes.

```sh
node scripts/moonwatch/build.mjs
node scripts/moonwatch/verify.mjs
node scripts/moonwatch/evidence/registration.mjs > register.csv
node scripts/moonwatch/evidence/work.mjs > work.csv
python3 scripts/moonwatch/evidence/fittings.py > fittings.csv
python3 scripts/moonwatch/evidence/reset.py > reset.csv
python3 scripts/moonwatch/evidence/assembly.py
python3 scripts/moonwatch/evidence/all_pairs.py
python3 scripts/moonwatch/evidence/gears.py
python3 scripts/moonwatch/evidence/solids.py > solids.csv
yarn jest --watchman=false --runInBand src/features/moonwatch
```

The fitting probes measure material in the named parent and height interval. The last test screens sampled vertices of enclosed solids separately from surface contacts. Neither test verifies screw threads, unseen shoulders, hidden stones or the fabrication of a real watch. The 92 component IDs include a teaching overlay. The 1,109 construction spans include decorative surfaces and are not a production parts count.

## Independent reverse-panda angles

Run `python3 scripts/moonwatch/evidence/reverse_panda.py > reverse-panda.csv`. The [Xbiao review](https://www.youtube.com/watch?v=aXo58ITFG7c&t=222s) includes several other watches. The script uses five views of the steel dial and four caseback shots. The separately tagged 217-second insert is the 3861 half of a comparison illustration. Its independence is unknown. Read the player at 880 × 495. The displayed timestamps are rounded down. Use the 30% and 80% seeks, then the five-second arrows.

The dial check fits two directions to the three subdial centers. It compares the apparent white openings with the 62.65 catalogue-pixel cut and uses the visible cap for each hand. Try moving one register coordinate by two pixels. A reflection on the end of a hand and its height above the dial can produce a larger error. Avoid transferring a length correction from one shot.

The back check excludes the coupling and target heads from the initial camera fit. Compare a flat affine projection, an affine projection with height and a rigid pinhole fit. The last two columns test another pinhole fit with additional heads, always excluding the scored target and both screws at the fork. The five-control macro at 227 seconds is particularly sensitive to omissions. Keep its residuals visible without using it alone to move a bearing.
