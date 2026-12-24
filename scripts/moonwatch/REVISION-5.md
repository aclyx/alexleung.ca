# Loose wheels and the winding seat

The [3861 laid out for inspection](https://post.smzdm.com/p/az667xpr/) adds a view of the parts after removal. The [dial in this set](https://qna.smzdm.com/202212/30/63aec53d82a2e2814.png_e1080.jpg) is the regular black version. Use it for the shared movement only. Use the [3861 disassembly](https://www.youtube.com/watch?v=gJDGvSYPijA&t=128s) to check where the wheels appear in place. A loose wheel alone cannot identify its pivot, preload or direction of rotation.

## How much can one arc establish?

I picked successive tips along three visible arcs. The raw local coordinates live in `scripts/moonwatch/evidence/arc.py`. The two register crops are different sizes. To repeat the fit, keep the displayed orientation, select the same arc and align its first and last picks. Absolute crop origins do not enter the free fit. The vertical center sensitivity uses the coordinates of the winding crop.

For each candidate count N, assign tip i the phase 2πi/N. Fit each image coordinate to a constant, a cosine and a sine. This allows tilt, shift, rotation and unequal scales. Omit each tip in turn and predict its position from the others. Compare root mean squared distances in local image pixels. All fits assume consecutive, correctly identified tips and locally affine projection. Foreshortening, an omitted tooth or the wrong identification can change the answer. The held-out tips come from the same photograph.

| Loose part                                                                                    | Tip picks | Counts tried | Result and decision                                                                                                                             |
| --------------------------------------------------------------------------------------------- | --------: | ------------ | ----------------------------------------------------------------------------------------------------------------------------------------------- |
| [Small solid wheel](https://qna.smzdm.com/202212/30/63aec545a4d1f2667.png_e1080.jpg)          |        11 | 16–24        | 20 gives 0.883 px against 3.285 at 18 and 1.307 at 21. Use 20 for the candidate transfer.                                                       |
| [Pierced register](https://qna.smzdm.com/202212/30/63aec545a4d1f2667.png_e1080.jpg)           |        16 | 26–34        | 30 gives 1.043 px. Retain the 30 divisions and one tooth per minute.                                                                            |
| [Open ring near the balance](https://qna.smzdm.com/202212/30/63aec5470d1ab9543.png_e1080.jpg) |        22 | 38–50        | 45 gives 1.118 px against 1.208 for 44 and 3.994 for 40. The free fit puts the center for 45 about five pixels below the estimated bore center. |

Fixing the winding center to (145,149) favors 44 at 1.163 px RMS. Moving the center up three pixels favors 43. Moving it down three pixels puts 44 and 45 within 0.06 px of each other. Those are fitted distances with a fixed center. Compare them within each column. **44 remains a working choice.** The [second perspective](https://qna.smzdm.com/202212/30/63aec54d624988488.png_e1080.jpg) separates the disc and ring. The stem pinion is concealed. I used 22 leaves to retain the prior 2 to 1 pinion to ring speed ratio with a viable generated tooth flank. The earlier [ratchet estimate](SERVICE-REVIEW.md) remains 60.

## What turns together?

The annulus turns around the four-port disc in this reconstruction. The disc, pipe and shoulders stay still. Fixing the disc is an inference. A witness mark on a winding 3861 would test it. The minute recorder shaft turns independently through the center. One simulated stem turn rotates the annulus half a turn and the ratchet 22/60 of a turn. With four hours per barrel turn this adds 88 minutes up to the limit of 50 hours. Only the assumed stem and ratchet counts determine this net ratio. The free ring count cancels out. This simulation needs about 34.09 turns from empty. The photographs cannot measure the real reserve gained per turn.

The runner finger advances the 20-tooth transfer by 18° per minute. The register turns 12° in the other direction. Its jumper sits in the adjacent gap after the revised phasing. Both the wheel and raised web have two sectors and a smaller hole. Each rear heart has an eccentric opening. Their clocking and dimensions are inferred. These apertures have no role in driving the elapsed-hour hand. That hand has its own barrel drive, lock, slide and heart on the dial side. The software derives the fraction of a step from the runner’s final beat. Elastic finger loading and tooth impact remain unresolved.

### Inspect the last release

Start the chronograph and choose **Power flow → Elapsed minutes → Pause on the next minute step**. The watch spends the intervening reserve, pauses with the toe raised and keeps the readout on the last completed beat. **Finish the step** settles the jumper, moves the hand to the mark and completes the minute. The counter, heart and hand all read the same angle. Stopping the recorder before a release completes holds the last counted beat. An empty spring cannot advance the inspection.

The old test of a whole lap compared only its endpoints. At six beats per second the illustrative release occupies the final 4% of a beat, about 6.67 ms at normal speed. The transfer now travels with the runner over that interval. At the midpoint the counter has turned 6° and the transfer has turned 9° in the opposite direction. The jumper has moved off its seat. Playback can skip the entire event between frames. Pausing works at every playback speed.

The section generator checks 513 positions within that release on each build. The revised jumper stays 0.00600–0.00702 model mm from the tooth surface. The finger gap varies from 0.00191 to 0.16223 during the same release. The discrepancy rules out a rigid finger pushing continuously along the whole path as currently drawn. The runner drives the software phase. Neither the assumed duration nor the force path is verified. A full view of the finger, transfer and jumper together during the minute change is needed to distinguish flexure, impact and spring-assisted completion.

The [carrier and lever photograph](https://qna.smzdm.com/202212/30/63aec54f001687171.png_e1080.jpg) shows the detached outlines. It cannot settle the underside restraint of the pawl or the travel of the hour reset slide. The [spread](https://qna.smzdm.com/202212/30/63aec5300365c5795.png_e1080.jpg) and [controls](https://qna.smzdm.com/202212/30/63aec536fe9ed6868.png_e1080.jpg) do not establish the installed pusher projection.

## A missed collision

The support and annulus have the same parent. Pairwise assembly checks alone missed a 0.01705 model mm overlap in the first export. The inscribed chords of the 16-sided opening cut across the stationary support. The revised gear uses a 96-segment opening. The smallest projected radius of the moving assembly now exceeds the largest radius of the support by 0.01389. The recorder staff has at least 0.07562 radial clearance in the pipe. Both bounds hold through any relative rotation about the common axis. The test also projects the four ports, three wheel openings and both eccentric holes through the full thickness. These values describe the export. The physical clearances remain unknown.

## Repeat

Follow the [previous revision](REVISION-4.md) and run these additional checks in the project root.

```sh
python3 scripts/moonwatch/evidence/arc.py > arc.csv
yarn moonwatch:build
node scripts/moonwatch/verify.mjs
python3 scripts/moonwatch/evidence/openings.py > openings.csv
python3 scripts/moonwatch/evidence/supports.py > supports.csv
python3 scripts/moonwatch/evidence/gears.py
python3 scripts/moonwatch/evidence/assembly.py
python3 scripts/moonwatch/evidence/all_pairs.py
```

Inspect the failed cases as well as the successful ones. At [128 seconds](https://www.youtube.com/watch?v=gJDGvSYPijA&t=128s), the minute counter radius improves from 6.61 to 4.71 px while the transfer radius moves from 1.60 to 3.30 px away. At [219 seconds](https://www.youtube.com/watch?v=gJDGvSYPijA&t=219s) the ratchet error rises from 0.45 to 2.61 px relative to the previous candidate. The same fixed pivot spacing and compatible pitch circles constrain both pairs. Recover a complete, calibrated circumference before adjusting the radius independently of the pitch or replacing the estimate with a measured count.
