# Revision 67 · Winding, locking and the hour bridge

## Winding train

The intermediate wheel now has 43 teeth provisionally. In [DTK 30](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/19/5f/j/o1080060715760513824.jpg) seven bore walls constrain the viewing direction independently of tooth pitch. The 27 visible root positions fit 43 with 0.53 px RMS error, compared with 1.46 px for 42 and 0.81 for 44. With 43, the projected inner groove is also more circular after rectification. In the [second service](https://www.bilibili.com/video/BV1dUZ4B2EYr/?t=255), the root fits are tied at the recorded precision and the groove favours 43. Shadow contrast under the screw still favours 42. A count through the obscured sector or measured travel over a full turn could change the result.

At the left of the wheel, half a revolution from the first tooth, a 43-tooth rim presents a gap. Leaving the old pinion phase put the new pair in collision at all 9,632 samples. Shift the winding pinion by half its tooth pitch. The axial clutch dogs keep their own phase. A first trial cleared both meshes but failed to seat the click at the end of a full turn. Set the ratchet reference to 0.02693 rad at the minimum of the click lift curve and propagate it through both meshes. The test in [click.py](evidence/click.py) checks both directions of first contact at all 56 positions. A turn of the 14-leaf pinion moves the ring 14/43 of a turn and the 56-tooth ratchet a quarter turn. The overall ratio and reserve per wind stay the same.

### Release between teeth

The previous model could freeze the click 7.29° up a flank after winding from empty. The winding train now backs up together to the last complete ratchet tooth when the user releases the crown, pulls it out, or starts run down. The seat changes the arbor angle, spring charge and reserve. Energy returned through the winding train is accounted for separately. An exhausted spring cannot return work already spent on a beat.

The model reaches the 50-hour ceiling after 390.698 tooth pitches from empty. It can retain 390 complete pitches, about 49 hours and 55 minutes before running losses. [3861 owners report the crown reversing](https://omegaforums.net/threads/3861-winding.166286/) on release. The one-pitch bound follows from the reconstructed tooth geometry. The exact recoil and duration on a 3861 remain unmeasured. The model treats release as an instantaneous change of load.

## Escapement

The earlier long teeth could pass both outer rubies with the fork held at either illustrated banking angle. Checking clearance through an animated cycle missed this. With the revised faces the leading tooth corner meets each stone within 0.019° of extra wheel travel. The normal reaction pushes the lever toward its bank in each static test. Repeat with each of the eight teeth on both sides. At the illustrated resting position the model still leaves about 0.0006 mm clearance. Keeping the wheel fully advanced through unlocking causes interference. Recoil and actual impulse timing remain unverified.

[DTK 27](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/80/56/j/o1080074715760513427.jpg) resolves the three jewels. The fine locking facets are reconstructed. [Omega Work Instruction 54](https://www.cousinsuk.com/PDF/categories/8649_WI_54_E.CHECKING%20THE%20CO-AXIAL%20ESCAPEMENT%20FUNCTIONSpdf.pdf) describes checking every tooth at both banks on other co-axial movements. The document predates the 3861 and supplies no 3861 dimensions.

## Hour bridge

[DTK 38](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/bb/e3/j/o1080060715760513638.jpg) shows a filled circle beside the wing screw. The [underside at 204 seconds](https://www.bilibili.com/video/BV1dUZ4B2EYr/?t=204) has a projection there. In the [exposed plate](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/4a/0d/j/o1080086415760513641.jpg) the small screw hole and a larger opening are distinct. A flush head now lifts with the cover, with a post extending into its own bore. The exposed radius is estimated from the dark circumference. The hidden depth, fit and locating function are inferred. The outer arc is wider to restore metal beyond the seat. The hammer pivot and screw axes are unchanged. No return spring contact is established by this feature.

## Validation

From the app root, build the GLB before running the exported geometry checks. The Python environment is the one used for the assembly sweep.

```sh
yarn moonwatch:build
node scripts/moonwatch/verify.mjs
python3 scripts/moonwatch/evidence/gears.py
python3 scripts/moonwatch/evidence/click.py
python3 scripts/moonwatch/evidence/lock.py
python3 scripts/moonwatch/evidence/lock.py --beats
```

The lock test uses the exported fork and escape wheel and retains the former outline as a negative control. The normal gear sweep checks each repeating tooth pairing and displaces the driven wheel both ways to catch disconnected teeth. The bridge test checks the drilled plate on its own and the post from both sides after assembly.
