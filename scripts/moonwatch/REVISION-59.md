# Revision 59 · The spring beside the reset hammer

## Read the disassembly in order

Find the slotted screw and follow the outer edge of the movement. In the [assembled 3861](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/0b/f7/j/o1080086415760513234.jpg) a thin arc emerges from under the operating yoke. It is still there [after the hammer comes off](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/86/2b/j/o1080086415760513243.jpg). Removing the [yoke](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/47/47/j/o1080086415760513245.jpg) exposes a broad mounting eye and a short hooked end. The [loose spring](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/5b/a9/j/o1080060715760513248.jpg) is at lower right. These are stages of [one service](https://ameblo.jp/t-watch-blog/entry-12959707282.html). A [second watch at 119 s](https://www.bilibili.com/video/BV1dUZ4B2EYr/?t=119) also shows the return curve beside the rim.

Revision 58 drew the loop as straight wire segments with exposed ends. The revised blade follows the rim, with both ends under the yoke. Four eye or post positions put the mount near (−6.90, −9.38) in movement coordinates. The bridge insert and mounting post share that axis. The wide foot, curved span and hidden terminals are visible in the service sequence. The post construction, leaf thickness and loaded contact are inferred. Rotation about the foot approximates bending. Removing the yoke in the viewer keeps the modeled rest pose. The exposed hook differs from the unloaded outline in the photograph.

Six marks on the spring give two different results. Registration by the center and fourth wheel changes the RMS error from 7.37 to 18.11 pixels. Registration by six nearby centers changes it from 15.23 to 3.94 pixels. Omitting each nearby center in turn gives 3.76 to 4.34 pixels for the revision. The historical comparison keeps all six measurements, including the two new errors over 20 pixels. The companion review includes the original coordinates, both projections and the assembly sequence.

## Other changes and limits

- The [operating sequence](https://www.youtube.com/watch?v=j0BzS9nggaw&t=239s) supports a longer stroke for the upper pusher. The cap, rod and blade now travel 0.90 model mm. Blade travel before cam rotation differs between Start and Stop. Across seven fitted frames, error at matched cam positions falls from 6.09 to 0.46 pixels. The recess clears the plunger shoulder by at least 0.057 model mm. The masked pawl face and actual pickup timing remain open.
- The central runner spring lifts over the brake post in the service pose after the runner is removed. The installed pose remains in operation. The unloaded height and tine outlines need a side view.
- The central sweep counterweight ends at 55 dial units. The hand diagram shares the outline. A separate reflection treatment distinguishes the polished hands and applied markers from the luminous inserts. The extra crown disc used to cover part of the raised mark. Removing it exposes 0.175 model mm of relief. The photographs constrain the appearance more closely than the relief height.
- The winding ring retains 42 modeled gaps pending a second clear count. The strip near the hour hammer projects onto the heel first on 451 of 648 paths in the preferred registration. The other 197 paths do not establish an order. A different alignment can put the slide first. The final hammer and slide return remain unresolved.

## Recheck the export

Use the companion review's validation page and tools/verify59.py with the unpacked review. Its source archive contains the module, movement generator, tests and generated asset for the site checkout. The mechanism hash starts with 5e329f24 and the movement hash with abd026a1.

All 114 mechanism tests and 24 browser tests passed. Seventeen nearby pairs were sampled at 1 ms through 1,743 Start, Stop and resume positions. A separate timing study covered 141 cases and 72,375 states. The only zero distances in its working-face checks were the 2,867 approved minute hammer seats. The 39 camera captures replayed identically. The 166 records describe groups, fittings and gear pairs in 22 states. They do not establish a factory parts count or verify concealed contact forces.
