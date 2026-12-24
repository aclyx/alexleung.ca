# The hammer has three positions

[Earlier comparisons](REVISION-29.md) · [Validation](README.md)

The earlier model used 6.42° of travel. The hammer stayed at the same height while the chronograph ran and after it stopped. On the [operating 3861](https://www.youtube.com/watch?v=j0BzS9nggaw&t=238s), two patches on the hammer move about 15° from zero to running. At [Stop](https://www.youtube.com/watch?v=j0BzS9nggaw&t=243s) they move back about 1°. The hammer travels the rest of the way at [Reset](https://www.youtube.com/watch?v=j0BzS9nggaw&t=246s).

## Align the state before the outline

Seven stationary patches align the footage and five independent patches test the alignment. The inner arch at 238.55 s fits the running image at 15.13° with correlation 0.970. Holding the earlier angle gives −0.095. Two fits and two moving patches give 14.90–15.29°. A second registration gives 1.16–1.25° of return at 244.40 s. The earlier one gave 1.02–1.14°. The model uses 15.05° for the full movement and 1.12° for the return. These are choices within a spread of projected readings from one watch. They do not imply hundredth-degree accuracy.

The upright caseback photograph shows the cam pin near its returned position, with the hammer tip near its raised position. Treat it as a likely Stop reference. Using that outline for Reset put the hammer through the reset screw during Start. The raised plate, brake and spring pad are now registered at Stop. The feet meet the hearts at zero. The arm has relief beside the minute staff and the end of the seconds foot clears the transfer arbor.

## Which part holds the hammer?

On the first Start an eccentric on the upper cam lifts a flat on the underside of the hammer. The sloping hook slides past the catch. A wire returns the catch before the hammer lowers. The cam carries the load while running. As the cam turns back, the return spring lowers the hammer until the catch holds it. A restart lifts it just clear of the catch again. On Reset the lower lever withdraws the catch and the feet seat against the seconds and minute hearts. The enlarged diagram derives its cam profile from the same hammer angles.

This is a contact model. The underside, spring forces and exact drive through the Start pawl remain estimates. The footage shows a partial lift and a fast finish. The replay slows the strokes and does not measure their durations.

## Six screw seats

The outer bridge screw and five positions on the train bridge now withdraw from openings. Remove both guide screws, the brake screw, the switching cam screw and the reset screw. The guide rims, bearings and stepped reset foot remain with their support. [The independent service](https://www.bilibili.com/video/BV1dUZ4B2EYr/?t=340) confirms their arrangement. The photos disagree on some widths. The upper extent of the cam bearing and the depths of the holes remain estimates. Two uncertain positions in the earlier seventeen observations retain their original axes.

## The separate hour hammer

At six, the lower pusher advances a folded slide under the dial. It presses the heel of a second hammer. That hammer releases the lock and zeros the hour heart against the slipping drive. The contact can only push in the closing direction. In the release calculation the last 0.09 radians of hammer opening pushes the slide about 0.174 model mm. Another 0.572 model mm of slide travel remains. A [loose curved strip](https://www.bilibili.com/video/BV1dUZ4B2EYr/?t=271) reaches the region beneath the bridge in projection. A one-pixel shift changes which face it appears to touch. The model prescribes the return. The attachment, return torque and final slide drive are unconfirmed.

## Replay

Use the project root, the normal build and the Python dependencies in the validation guide. Keep the older source archive for the one-degree negative control. The live test checks 1,385 poses over Start, Stop, restart, a second Stop and Reset, including the internal connections of the cam, hammer and brake. The data files preserve the independent angle estimates and the limits of the image fits. Camera frames are optional inputs to the measurements and are kept outside the distribution.

```sh
yarn moonwatch:build
node scripts/moonwatch/verify.mjs
checks=scripts/moonwatch/evidence
python3 "$checks/hammer_support.py" > hammer-support.csv
python3 "$checks/seat_sections.py" > seat-sections.csv
python3 "$checks/seat_images.py" > seat-images.csv
python3 "$checks/hammer_states.py" > hammer_states.csv
python3 "$checks/hour_release.py" > release.csv 2> release.json
python3 "$checks/hammer_trial.py" "$KIT_ROOT" > old-trial.csv
python3 "$checks/hammer_lift.py" "$SWEEP" "$RESET_FRAMES" > hammer_lift.csv
python3 "$checks/tray_leaf.py" "$PHOTOS" "$MANIFEST" > tray.csv
```
