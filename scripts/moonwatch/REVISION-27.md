# When two parts move together

The [previous build](REVISION-26.md) seated the winding stem. This pass follows the load through the two pushers, the chronograph supports, all six hands and the ends of the mainspring. Values below use model coordinates. Clearances allow the surfaces to be inspected. They do not measure a watchmaker’s tolerances.

## What changed

- Each of the six hand hubs now has a sleeve. Five had an axial gap to their shafts and one met its shaft end to end. The revised shafts enter their sleeves by 0.044 to 0.143. On restart only the fine teeth take the engagement correction. The central chronograph shaft follows the hand and heart. Removing this correction fails the browser check on restart.
- Both button shafts receive their rods by 0.370. [The exposed lower head](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/bd/8c/j/o1080086415760513221.jpg) measures 1.863 to 2.118 across in the photograph survey. The new head measures 1.90 across, up from 0.926. This moves the original point at seven seconds from 0.35 to 3.59 pixels away. We retained the old target.
- [The hammer lifts off its post](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/86/2b/j/o1080086415760513243.jpg). A fixed post now stays with its support. The brake turns around a shoulder in a bore. The cam and shared reset pivot reach their deck. The loop spring has a foot under its root. The photographs show the exposed ends. Heights and hidden shoulders are estimates.
- The live ribbon and exported winding spring now have pierced ends. A hook on the arbor pulls the inner eye. The outer eye drives a catch on the barrel wall. Each demo installs its own initial wind. The inner hook then stays fixed to that arbor. The [barrel in the service still](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/83/5a/j/o1080060715760513631.jpg) is closed. The attachment follows the [general principle of a manual barrel](https://horopedia.org/barrel-3/). Both shapes are illustrative. The visible leaf on the barrel belongs to the separate hour drive.

## The open barrel changed the model

[An independent 3861 service at 2:30–35](https://www.bilibili.com/video/BV1dUZ4B2EYr/?t=150) shows twelve bright outer ridges on either side. Four frames give inner-to-outer diameter ratios from 0.7286 to 0.7340. At this revision the terminal-side **radius** ratio was 0.7315 over the eleven intervals. The [later diameter check](MAINSPRING.md) found that the opposite twelfth ridge fell into the free bend. The old spring at zero reserve had only 10.5 turns in total. The new reference state has 14.5 turns and a wider transition. That state is a calibration choice. The video does not establish remaining reserve, length, wind law or exact eccentricity of the loose inner turns.

At 2:34 and 2:37 the loose cover and leaf have paired holes. In the [side-by-side views of the detached barrel](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/83/5a/j/o1080060715760513631.jpg), the hour pinion has the peripheral joint on its side. The model now carries the toothed rim and wall with the brass floor on the ratchet side when the parts separate. The pierced backing stays with the hour-drive leaf. The internal identifier `lid` is preserved for saved camera positions. Its label identifies the drum. Screw spacing still follows the fitted hour-drive assembly. The ring contact, exact through depths and the central aperture under the installed drive require a section view.

## Where the motion is still prescribed

The closest cam face explains the direction of Stop in 32 moving samples. It fails all 32 on Start and all 32 on resume. At 100 ms the model gives the same geometry on Start and Stop with opposite velocities. The other flank would require moving through solid material. No force result follows from the collision sweep.

The lower button drives the hour slide and hammer. The inclined face can assist the return until the lock seats. The hammer has about 0.09 radians left, and the slide continues after leaving the heel. Dismantling photos show different hammer positions. They cannot establish the spring contact or elapsed time. The animation prescribes that last return.

## Reproduce the tests

From the checkout, build the GLB and follow the [movement checks](README.md). Use the Python environment for the assembly sweep, with SciPy and Pillow for the stills. The two photo tests require the original DTK numbered JPEGs and the supplied source hash inventory. Both reject altered inputs.

```sh
python3 scripts/moonwatch/evidence/anchors.py > anchors.csv
python3 scripts/moonwatch/evidence/button_sockets.py > sockets.csv
python3 scripts/moonwatch/evidence/hands.py > hands.csv
python3 scripts/moonwatch/evidence/lower_drive.py > stroke.csv
python3 scripts/moonwatch/evidence/rear_contacts.py rear-contacts.csv
python3 scripts/moonwatch/evidence/cam_flanks.py cam-flanks.csv cam-contacts.csv
python3 scripts/moonwatch/evidence/lower_width.py "$DTK" "$SOURCES" > widths.csv
python3 scripts/moonwatch/evidence/return_evidence.py "$DTK" "$SOURCES" > return-evidence.csv
```

The new strip check independently moves each lug a little farther in its working direction and requires the matching shoulder to intercept it. The reverse perturbation must pass freely. The full sweep measures clearance against the actual moving strip. The containment check also rebuilds the strip. Using the default 36-hour geometry at other reserves placed the hook inside a solid turn in nine test states.

## Replaying the winding sweep with a ratchet

The live mechanism settles at a complete tooth on release. Dividing a full wind into 200 identical isolated nudges asked for about 1.95 clicks each time. Each release retained one. The sweep reached only 51.08% and stopped before checking either eye.

The offline [anchor check](evidence/anchors.py) now rounds the cumulative request to complete clicks and sends only the increment since the previous release. The 200 winding samples increase strictly to 99.97% before 201 rundown samples return to empty. The test still checks the two positive clearances, deliberate interference in the loaded direction and freedom in reverse at every sampled pose. Neither winding behavior nor the spring geometry changes for this correction.
