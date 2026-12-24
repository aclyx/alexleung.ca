# Checking the 17 marks against the disassembly

[Previous movement](REVISION-28.md) · [Validation](README.md)

The watch remains on model v28. The first comparison preserved 17 marks at least 20 pixels from the projection among 288 measurements on a 584 × 475 crop. Eleven remained above that threshold through 25 changes in the reference points. Several observations refer to the same screw. The second comparison changes the camera, the parts present and, where removal clarifies the identity, the target. Keep both records.

## Which parts did we measure?

At [1:50](https://www.youtube.com/watch?v=gJDGvSYPijA&t=110s) and 1:51, the repair film shows [the plate after the levers came off](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/2f/27/j/o1080086415760513251.jpg). An earlier camera study used photo 12. Photo 14 matches both frames. The three largest misses refer to a slotted screw, wire bend and catch pin shoulder. The [second teardown](https://www.bilibili.com/video/BV1dUZ4B2EYr/?t=129) locates them within 3.32 pixels of the original marks. At [7:22](https://www.bilibili.com/video/BV1dUZ4B2EYr/?t=442) the jumper and its mounting point are visible separately. The independent comparison supports changing the labels. The screw’s function and the pin’s full travel remain uncertain.

The corner near the upper pusher stays with the lower ledge when the chronograph bridge comes off. At [4:31](https://www.youtube.com/watch?v=gJDGvSYPijA&t=271s) the barrel is gone. Its old mark belongs to an opening in the plate. At 4:32 the next mark is along the side of the folded slide. Translating that slide to the old mark makes it intersect the plate. The rod gap grows from 0.0071 to 0.7406 model mm.

## What happens at Stop?

The [operating sequence](https://www.youtube.com/watch?v=j0BzS9nggaw&t=243s) shows a small clockwise shift of the raised rear hammer. Using 241 s as the running reference, 12 registrations give 1.02–1.14° at 244.40 s. The current poses are identical. Rotating the stopped hammer one degree hits the bolt and brings the hammer feet into the brake. Raising the running hammer one degree leaves 0.0530 model mm between the hammer and cam, exceeding the modeled 0.008 start limit. Both trials preserve the hammer pivot. They test two isolated angle changes. They do not establish the cam face or prove which part causes the motion.

## Reproduce

Use the Python and Node setup in the validation notes. The first two commands use the saved points and the current movement. The third uses the 967 × 544 public player observations from revision 28. The last uses the numbered service photos and the verified SHA-256 manifest in the review archive.

```sh
python3 scripts/moonwatch/evidence/wire_crosscheck.py > wire.csv
python3 scripts/moonwatch/evidence/hammer_trial.py > hammer-trial.csv
python3 scripts/moonwatch/evidence/hammer_settle.py /path/to/operating-captures > hammer_settle.csv
python3 scripts/moonwatch/evidence/front_pair.py /path/to/photos /path/to/verified-sources.json
```

## When to finish

Keep one model for the operating watch, exploded view and all five detail views. Accept a visible correction after checking the same service stage, an independent angle or removal sequence, physical clearance and the reference renders. Record conflicting evidence and leave the part in place if a correction breaks another view or contact. Final review covers the screw sockets, the lifted hammer through Stop and restart, and a full replay of the chosen build. The concealed Start drive, the last 0.09 radians of hour hammer return and unmeasured dimensions need new evidence. A simulation test cannot establish their actual geometry.
