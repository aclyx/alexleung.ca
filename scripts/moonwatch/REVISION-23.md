# Revision 23 · What holds the crown in place?

Open [the setting spring](/experimental/moonwatch/?view=page&detail=detent) in the exported application. Pull the crown and watch the gold pin cross the ridge of the turquoise finger. Lift the spring, then push the crown in again. The lever bears on the side of the yoke. The wire on the opposite side returns the yoke. Switch to Hand setting or Balance stop to follow the same stem position. The two running hands can turn around a held center arbor because the cannon pinion can slip. Neither setting wheel slides sideways.

## Physical reconstruction

Compare the [installed cover](https://www.youtube.com/watch?v=gJDGvSYPijA&t=259s), [removed setting spring](https://www.youtube.com/watch?v=gJDGvSYPijA&t=291s) and [exposed works](https://www.youtube.com/watch?v=gJDGvSYPijA&t=292s) against [the service sequence](https://ameblo.jp/t-watch-blog/entry-12959707282.html). The video and these stills document the same service. The montage does not show a continuous measured pull.

- The upright pin is part of the setting lever. At opposite ends of the stroke it rests in different hollows. The spring finger alone moves relative to the bridge root. The plate, screws, pivot cap and two wheel posts stay still. During separation the finger and plate travel together.
- The lever pivots on the stem side. One end follows the stem groove, the outside flank pushes a yoke stud and a spur carries the balance stop. The yoke slides the pinion on the square stem. The wire biases the follower toward the flank. The old enclosed track obscured the wire and was absent on the loose part.
- The two 14-tooth setting wheels now have open centers. One turns around the minute recorder pipe. The other runs around a fixed shouldered stud. The crescent of visible brass in the first opening belongs to the stationary pipe. The minute recorder shaft can rotate independently within it.
- At the other end of the movement the lower reset slide passes under the setting cover. Both the hammer curl and the full stroke limit the position of the lower foot. A screw seated in the photographed position under a local six-axis fit intrudes into that path in the current model.

## Measurement record

DTK 41 shows a notch spacing of about 33.5 pixels. Scaling it by three mounted axes gives 0.661 model mm. Scaling it by the two wheel centers alone gives 0.740. The 0.666 mm stem stroke gives about 0.677 mm at the stud on the reconstructed lever. The 0.54 mm pinion travel stays unchanged. The working gap, spring deflection and transfer through the hidden stop arm are estimates. The finger pivots about an effective root with a smooth lift. This is a kinematic approximation of bending. No spring force, detent torque or actual watch tolerance has been measured.

Register DTK 41 to 39 using only the two screws and yoke post. The other holes miss the two installed centers by 4.0 and 3.6 px with an affine fit, or 4.8 and 6.9 px with a similarity fit. The three anchors fit exactly in the affine camera. They give no independent estimate of its quality. The two held-out holes provide that check. Register 0, 39 and 42 separately on the center, both setting wheels, minute wheel, yoke pivot and lever pivot.

| Feature                           |     v22 |     v23 | Reading                              |
| --------------------------------- | ------: | ------: | ------------------------------------ |
| Loose spring plate                |   49.9% |   83.0% | Mean silhouette overlap in 15 trials |
| Exposed lever                     |   33.5% |   70.7% | Mean overlap in 10 trials            |
| Upper screw                       | 29.9 px |  4.5 px | Six fitted center errors averaged    |
| Lower screw                       | 13.6 px | 26.2 px | Five of six fits worsen              |
| Second opening                    | 23.8 px |  9.5 px | Same six projections                 |
| Reset slide with three pivots     |   77.9% |   77.9% | Unchanged geometry                   |
| Reset slide including both screws |   28.3% |   71.8% | The registration changed             |

The offline review kit contains the full scores, unmodified v1 picks and image hashes. Its setting-fit.py checks the original bytes before fitting. The two silhouette studies use construction images. Excluding the screw heads and masking the hidden spur mean they cannot verify those details. Of 288 locked picks, four improved from v22, seven worsened and 277 tied at the recorded precision. Among the ten setting bridge marks alone, three improved and seven worsened. Keep the candidate under review. The lower fixing, hammer pivot and reset slide still need one common registration from a second movement.

## Reproducible checks

Run these commands from the repository root with the pinned Node and Yarn versions and Python with NumPy, trimesh and python-fcl. Use a fresh output folder.

```sh
RUN=$(mktemp -d)
node scripts/moonwatch/build.mjs
node scripts/moonwatch/verify.mjs
yarn jest --watchman=false --runInBand src/features/moonwatch
for name in assembly all_pairs solids gears selector openings fittings supports ribbon pickup reset lock_return regulator
do
  python3 "scripts/moonwatch/evidence/$name.py" > "$RUN/$name.txt" || exit 1
done
```

The verifier casts 1,440 wheel and post rays plus 360 screw-seat rays. The contact sweep measures the fixed cover separately from the moving finger. The fixed cover clears the lever by 0.0436–0.0457 mm. The finger-to-pin distance spans 0.0079–0.0101 mm. Over 33 samples each way, the balance pad opens to 0.412–0.415 mm and closes to 0.0054 mm. The previous minimum release of 0.75 mm described the old 1.24 mm stroke. The new check compares every sample with the projected arc, checks the middle and both ends and rejects penetration. It also checks that the oscillator stops and resumes. The five hour-lock supports are identified by mating axis so adding new posts at similar heights cannot substitute them.

All distances are in the model. The tests screen sampled geometry and state transitions. They do not determine whether an unobserved contact exists on the real movement.
