# The reset hammer and the spring behind it

[Previous measurements](REVISION-30.md) · [Validation](README.md)

## What the detached hammer shows

The [loose 3861 hammer](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/aa/10/j/o1080060715760513240.jpg) lies to the right of its spring. Follow each edge to the end. One arm flares and the other turns into a wedge. Both end in a straight face. Neither has a visible tab. The first model extended rectangular contact surfaces past the arms. Shortening them left little corners visible. Both versions added a feature to the silhouette that the photograph does not support.

I aligned the detached part to the stopped caseback using the pivot, spring stud, point beside the brake, heel and two corners on the catch side. The ends were excluded from this alignment. The six control points have a 4.1 pixel RMS error in a 730 pixel crop. Three thresholds on the original photograph put the projected end slopes at 34.2–34.5° for seconds and 23.0–23.4° for minutes. Those are the design inputs for the visible edges. Comparing the same photograph with the export measures the fit, without providing independent validation.

The fitted slopes agree much more closely than the positions. The centers of the sampled edge segments and model edges differ by roughly 9 and 10 crop pixels. The camera, the contact depth and the outline of the hearts all contribute uncertainty. There is no measurement of the hidden face angles. The model uses 30° and 41.5° for the contact normals at zero. The two working surfaces extend up into the arms and share their motion. There are no connector bars. Rays from the caseback check every contact vertex against the arm above. Separate checks cover 1,440 directions per heart.

The [uncovered wheels](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/36/bd/j/o1080086415760513397.jpg) show distinct cams. The model still uses one idealized curve for both. The [1861 service guide, figure 4](https://gleave.london/content/TECH/Omega%201861.pdf#page=8) specifies a little play on the minute side. Its 0.10 mm check concerns the jumper at the tooth. It gives no 3861 clearance dimension. The simulation currently seats both rear faces at zero. This remains an open mechanical question.

## Which part owns the loop

In the [running view](https://www.youtube.com/watch?v=j0BzS9nggaw&t=241s) the raised fork frames the parts below it. At [Stop](https://www.youtube.com/watch?v=j0BzS9nggaw&t=244s) the hammer settles about one degree. At [Reset](https://www.youtube.com/watch?v=j0BzS9nggaw&t=246s) the opening moves past the screw. A silver edge beneath the hammer previously made the fork look like a closed plate with a hole.

Compare [the installed yoke](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/86/2b/j/o1080086415760513243.jpg), [the empty screw seat](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/47/47/j/o1080086415760513245.jpg) and [the parts on the tray](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/5b/a9/j/o1080060715760513248.jpg). The loop remains when the short yoke comes away. It is a separate spring. The model now shows that spring once. I removed the duplicate loop and the second rocker that I had placed over the same screw. The screw retains the operating yoke. The upper pusher moves the connector and rocks the yoke on Start and Stop.

A [watchmaker describes the two stages of reset](https://omegaforums.net/threads/speedmaster-861-chronograph-wont-reset.172566/) and includes the 3861. The stem moves the retaining bolt aside before the hour mechanism operates. Compare the [slot and wire](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/2f/27/j/o1080086415760513251.jpg) with the [loose bolt and wire](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/99/bd/j/o1080060715760513386.jpg). The cutaway uses an estimated flat on the stem. A one-degree inclination provides 0.037 model units of clearance over the catch during a shallow press. The socket radius of 0.24 leaves the stem inside the case opening during separation. It translates with the lower pusher. Its rise determines bolt travel along the inclined slot. The gold face in the section uses the same displacement. The dial-side slide picks up the hour hammer later. The export keeps the historical ID `lowerLever` for the sliding end and `resetTrip` for the upper operating yoke.

## Validation order

Before changing a visible edge, identify the component in the loose parts and in the installed sequence. Check movement against a fixed neighbor in the operating video. Record the source, pose and any obscured region. A contact calculation can reject an impossible position. It cannot establish that an extra physical feature exists. Record competing interpretations before changing the model. Compare the affected projections and interfaces together before running the whole suite.

At normal speed one illustrated stroke lasts 580 milliseconds. Stop or Start can wait for the previous stroke to finish. After Stop the lower stroke can start at 350 milliseconds while the upper button returns. A trial at 340 milliseconds let the bolt touch the blade. The reserve and elapsed count use the time when an action takes effect. If a second action is queued in slow motion, the previous control finishes at normal speed. The train retains its selected rate. The controls accept one queued action. Reset remains blocked while running.

Run these from the project root after building the movement.

```sh
node scripts/moonwatch/verify.mjs
python3 scripts/moonwatch/evidence/hammer_outline.py "$DTK10"
node scripts/moonwatch/evidence/retrigger.mjs
python3 scripts/moonwatch/evidence/hammer_support.py
python3 scripts/moonwatch/evidence/hammer_support.py --overlap
```

The ray checks sample the open fork, contact outlines and the area cleared around the operating yoke. The input check compares 80 transformations immediately before and after a press at each millisecond from 0 to 580 across five sequences. The contact check uses exported triangles every millisecond during four cam throws and the complete reset. The second run starts Reset at the earliest permitted position.

## Limits of the comparison

The two DTK displays originate from one service. The loose-part angles, assembled outlines and video motion constrain different aspects of the model. Wear, specific spring forces and the unloaded minute clearance remain unknown. The timing limits describe the animation.
