# Operating lever and coupling yoke

## The forked lever

Follow the continuous face of the [loose lever](https://qna.smzdm.com/202212/30/63aec54f001687171.png_e1080.jpg) past both guide slots to the two prongs. Compare it with the [loose pawl](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/5b/a9/j/o1080060715760513248.jpg?caw=800). The raised pin belongs to the pawl. The stud at the pusher end of the lever connects the blade to the shoe in the model. The [1861 guide, pages 12 and 14](https://mccawcompany.com/wp-content/uploads/2020/04/omega_1861_updated.pdf#page=12) gives family context only.

The prongs flank the pawl. The model adds a socket below them to reach the rounded end of the pawl, which can turn independently. During a press the blade slides and turns under the two fixed guide heads. The shoe moves with the lever. In **Exploded → Operating lever**, the stud and socket lift with the blade while the shoe and its link stay at train bridge level.

![The operating lever and exposed guide seats before and after revision 72](evidence/72-operating-lever.png)

### Looking into the guide slots

Tilt the isolated lever and look along the far wall of the inner slot. The original export showed the background through the metal. Both guide slots and the round bore had triangles facing into the metal. The viewer draws only the front of each triangle.

![The background shows through the far wall on the left. The same view on the right shows the steel wall and bevel.](evidence/72-lever-walls.png)

The follow-up reverses 912 triangles and their shading normals after extrusion. Reversing the paths before extrusion would narrow the inner slot from 1.62050 to 1.52374 model mm at mid-height. The exported vertex positions, bevels and pivot centers stay unchanged.

The comparison uses the Moonwatch finish at 49° from the face normal with the surrounding assemblies hidden. The standalone verifier checks 120 directions inside each opening at mid-height and from 45° above and below. All 1,080 one-sided rays must reach the first wall seen by a two-sided reference.

## Comparing the ends

One quick image check uses a line through the inner guide slot toward the notch. Divide the width of the metal from the near edge of the slot to the notch root by the length of the slot along that same line. The center is in pixels from the top left. Angles run from positive X toward positive image Y. The middle grayscale threshold gives the nominal reading.

| View                                                                                   | Center         | Angle | Thresholds (0–255) | Metal / slot, px | Ratio | Sensitivity |
| -------------------------------------------------------------------------------------- | -------------- | ----: | ------------------ | ---------------- | ----: | ----------- |
| [SMZDM 9](https://qna.smzdm.com/202212/30/63aec54f001687171.png_e1080.jpg), 1000 × 784 | 696.4, 398.8   |  123° | 95/135/175         | 4.7 / 18.6       |  0.25 | 0.17–0.40   |
| [SMZDM 4](https://qna.smzdm.com/202212/30/63aec54182eb66153.png_e1080.jpg), 748 × 1000 | 285.05, 393.45 |   24° | 45/65/85           | 4.6 / 10.9       |  0.42 | 0.34–0.62   |
| [R72 after panel](evidence/72-operating-lever.png), 1200 × 911                         | 778.2, 265.4   |  178° | 95/135/165         | 22.4 / 50.7      |  0.44 | 0.41–0.49   |

The two photo readings come from the revision audit. [The line sampler](evidence/lever_strip.py) reproduces the panel reading and accepts the original photos with `--smzdm9 PATH --smzdm4 PATH`. It samples grayscale bilinearly, varying the angle by ±3°, the transverse offset by ±1 px and the threshold as shown. The ranges describe sensitivity only. Pose, glare and the visible inside walls can shift an edge by a substantial fraction of the narrow strip.

The views disagree enough to leave the contour unchanged. Before revising it, fit each view on features away from the tips, such as the round bore, the pusher stud and the bend. Include scale references independent of the modeled slot sizes. Hold out the entire notch and both ends. Report their separate outline errors in source pixels across multiple views and repeat with different control points and edge thresholds.

## The split end of the coupling yoke

The [installed yoke](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/47/47/j/o1080086415760513245.jpg?caw=800), [detached yoke](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/57/1f/j/o1080060715760513403.jpg?caw=800) and [open bridge](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/41/94/j/o1080086415760513406.jpg?caw=800) are three stages of one DTK service. The slotted fitting remains in the detached split eye beside the balance. Its exact attachment, axial height and rotation during operation remain uncertain.

In **Exploded → Cam and clutch**, the fitting lifts with the yoke and exposes a round bore. During operation the model holds the fitting still while the yoke turns around it. The larger retaining screw at the other end stays on the fixed lever support. The [banking eccentric](REVISION-38.md) is a third part. It stays on the train bridge as the nose of the arm approaches it on Start.

![Split end and round pivot seat before and after revision 72](evidence/72-coupling-yoke.png)

## The bridge by the balance

The striped surface now extends from the circular side port to the pivot seat. The edge follows the curve of the balance well. Removing the overlapping strips eliminates the raised step and the small angular cut beside the port.

![Forked tip and bridge edge before and after revision 72](evidence/72-prongs-and-bridge.png)

## Rechecking the model

The comparisons use the same camera for each pair of views of revisions 71 and 72. The dimensions below are regression targets in model mm. No factory measurements establish these heights.

- Both polished flats are at 2.370, recessed 0.013 below the brushed eye at 2.383. The black groove floor at 2.283 gives a slot depth of 0.087.
- The stud spans 0.852–2.530 from the shoe link to the blade. The socket spans 2.168–2.543 and overlaps the pawl web (2.191–2.446) in height. The blade clears the web by 0.084. Excluding the raised pin, the socket-to-web distance is 0.0088911–0.0088916 over 144 distinct transform pairs in 1,052 samples.
- The verifier measures the mid-thickness fork profile in the inner-guide-to-pawl frame. The slot-to-notch strip there is 0.73869. The profile records the exported outline independently of the generator. It cannot establish the real prong shape.

The original whole-arm check fell below 0.005 at the last four of 401 angles. All 183 shoulder sections still use the original limits. Only the tagged nose against the eccentric can approach within 0.005, and even that gap must stay positive.

| Surfaces                                | Closest features                 | Minimum, model mm |   Arm angle |
| --------------------------------------- | -------------------------------- | ----------------: | ----------: |
| Arm excluding nose against whole bridge | Brushed eye and dark shoulder    |        0.01099141 | −0.0139037° |
| Nose against bridge excluding eccentric | Brushed nose and silver deck     |        0.33400011 |   0° (tied) |
| Nose against eccentric                  | Brushed nose and offset cylinder |        0.00238197 | −1.1122934° |

Run from the repository root against the checked-in export. The negative controls add an unrelated ledge in memory and run the verifier on temporary copies with raised flats, a shortened stud, a raised socket floor or shortened tips, including each tip alone.

```sh
yarn moonwatch:verify
python3 scripts/moonwatch/evidence/shoulder.py
python3 scripts/moonwatch/evidence/carrier.py
python3 scripts/moonwatch/evidence/test_shoulder.py
python3 scripts/moonwatch/evidence/operating_guides.py
python3 scripts/moonwatch/evidence/operating_defects.py
python3 scripts/moonwatch/evidence/lever_strip.py
python3 scripts/moonwatch/evidence/cam_flanks.py /tmp/tooth.csv /tmp/follower.csv
python3 scripts/moonwatch/evidence/assembly.py
python3 scripts/moonwatch/evidence/axial_stack.py
```
