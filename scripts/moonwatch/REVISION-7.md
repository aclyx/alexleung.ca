# The hour lock and its return spring

Turn on the chronograph and choose **Power flow → Elapsed hours**. The gold spring transfers power by friction. The blue leaf returns the red lock to the hour wheel. Only the gold spring slips on the drive. The leaf has a fixed mount, a narrow span and a hook. A point on the lock moves against that hook.

## What is visible

These dial-side photographs follow one 3861 service. They establish a removal sequence and visible features. They cannot show how hard the leaf presses or what happens under the plate during a pusher stroke.

- The [installed view](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/bd/8c/j/o1080086415760513221.jpg?caw=800) and [view without the dial support](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/e3/6c/j/o1080086415760513225.jpg?caw=800) show a pivot head, a second opening and a pale circle on the tail.
- The [loose lock and leaf](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/d6/71/j/o1080060715760513226.jpg?caw=800) show an opening through the arm, a raised pin and a hook. The heel has a screw and two locating features. The switch screw travels on a separate lever.
- The [bridge with lock removed](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/78/83/j/o1080086415760513636.jpg?caw=800) and [loose bridge](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/bb/e3/j/o1080086415760513638.jpg?caw=800) show a post, a scallop and a diagonal step. The model puts the post through the small opening. The upper foot and the lower pivot seat now join at that step. In the full exploded stack the dial support lifts first, followed by the lock and spring, the bridge and the recorder mechanism.
- The [seven-second frame](https://www.youtube.com/watch?v=gJDGvSYPijA&t=7s) and [twenty-five-second frame](https://www.youtube.com/watch?v=gJDGvSYPijA&t=25s) give installed reference points. Treat this montage and these service photographs as related evidence. Do not infer velocity from a dissolve.

## What the clock computes

At Start the switch end screw lifts the lock. At Stop that screw withdraws. The modeled blue leaf then biases the lock toward the recorder. During reset the hammer pin lifts the lock independently of the switch. The switch and hammer constrain the lock angle. The tail pin turns about the lock pivot at local coordinates (−0.32, −2.87). The hook follows the moving pin by a tangent-circle construction about the fixed spring screw. The drawing and the GLB share this angle, the pin, the leaf profile and the two locating studs. The drawing exaggerates colors for legibility.

This is a kinematic approximation. The spring follows the constraint. No force solver computes flexure or return torque. The applied flank, clearance of the post, shape below the seat, contact with the teeth, shoulder heights and below-plate contacts remain inferred. The five supports end about 0.005 model mm from the spring mount, switch pivot, lock pivot and both bridge feet. This rendering allowance has no basis as a service tolerance.

## Where it still misses

Keep the 288 original observations unchanged. The frozen feature score takes the nearest projected mesh vertex. On the bridge corner the old error of 14.84 px fell to 4.43, compared with 6.10 in v1. For the lock tail the error fell from 27.60 to 0.92. The nearer outline of the whole lock still lies 8.52 px away. The two stud features now miss by 0.25 and 0.50 px, but the mounting screw feature got worse, from 0.28 to 3.18. The hook-side mark improved from 8.16 to 5.01. The far lock feature still misses by 16.20.

The dedicated axis check uses the dial center and recorder only, with the recorder at (0, −6.777). Read the photographs at 800 pixels wide and the video in the 584 × 475 center crop. The lock-tail center misses by 3.75 px in the video and 6.49–6.84 px in the photographs. The screw center misses by 6.70 px in the video and 8.96 px in the exposed photograph. The spring mount balances the two registrations. The focal plane and the exact pixel under a slotted head remain uncertain. These additional readings overlap the original targets.

In the uncovered bridge photo, the two-axis projection misses the post by 22.97 px. A second fit uses the marked foot, wing, recorder, barrel, guide and outside port on the bridge, with the lock pivot and post excluded. The resulting misses are 13.84 px at the pivot and 8.99 px at the post. The pivot and post remain open. A scaled square-on shot with the same holes visible before and after removal would distinguish camera error from a misplaced hole. An oblique view during real operation is needed to see the contact flank.

## Repeat the model check

From the project root, with Node 24, NumPy, trimesh and python-fcl installed, run the following after generating the GLB.

```sh
node scripts/moonwatch/build.mjs
node scripts/moonwatch/verify.mjs
python3 scripts/moonwatch/evidence/lock_return.py > lock-return.csv
python3 scripts/moonwatch/evidence/all_pairs.py
```

The return check runs 301 samples each at Start, Stop and restart, plus 401 points of the presentation sequence through reset. For all 1,304 samples the gap between the moving hook and lock is 0.0049998–0.0052109 model mm. The shelf and lock remain separated. The individual bosses meet the plate and each support gap is within 0.00001 of the 0.005 allowance. The test also checks that the five assemblies are internally connected. It cannot establish preload, manufacturing dimensions or continuous contact between samples.
