# Revision 69 · Release at the locking jewels

## Geometry and motion

[DTK’s 3861 service](https://ameblo.jp/t-watch-blog/entry-12959707282.html) shows the two stars and three fork jewels. The camera cannot resolve their working flats. [Omega Work Instruction 54, pages 6 and 9](https://www.cousinsuk.com/PDF/categories/8649_WI_54_E.CHECKING%20THE%20CO-AXIAL%20ESCAPEMENT%20FUNCTIONSpdf.pdf) describes checking every long tooth against both locking faces on earlier calibres. The document predates the 3861. Use it for the test method only.

The previous model left a gap of 0.576 µm at the entry jewel and 0.249 µm at the exit jewel while locked. A constant forward correction jams the departing tooth as the jewel withdraws. The [draw check](evidence/draw.py) uses the thick walls of the exported solids to find a common seating angle at both banks. It finds the intersection for 41 lever angles on each face and fits the small retreat as a quadratic in fork displacement. All eight teeth are checked on each side. The angular fit is specific to this mesh.

Choose **Escapement → Lock → Unlock**. The leading corner follows the face until it clears the edge. The model keeps under 0.0000003 mm clearance in the sampled seated interval to avoid numerical intersections. At the sampled minimum, the retreat is about 0.00131° at entry and 0.01441° at exit. Those are reconstructed angles. The spring frequency and contact timing are prescribed. The impulse jewels and banking pins still have visible-model clearances. The simulation does not solve for the force of an impulse.

The rigid train transmits the signed angle back to the barrel and the engaged recorder. The tick display retains the last completed step. The minute finger can push the transfer wheel in one direction. During recoil it opens a gap. The model assumes the jumper holds the index until the finger advances again. The return to zero starts from that index, even during a partial change. Real play, elastic response and hand recoil remain unknown.

## Winding and the dial plate

A [published layout identified as 3861](https://post.smzdm.com/p/az667xpr/) shows the [loose crown wheel](https://qna.smzdm.com/202212/30/63aec54d624988488.png_e1080.jpg) beside the barrel. Its 43 bright tooth peaks confirm the count used for the geometry. The detached ratchet gives 56. The barrel shows 86 with weaker contrast. The original manufacturer file and parts provenance remain unverified.

Compare [the folded slide in place](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/4a/0d/j/o1080086415760513641.jpg) with [the exposed plate](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/14/16/j/o1080086415760513646.jpg). A 1.12 model mm cut interrupts the raised rim beneath the fold. Its width lies inside the common interval of the projected silhouettes. Only the modeled 0.14 mm lip height is removed. The inner corner radii and depth cannot be resolved. The stem axis and slide stroke are unchanged.

## Reproduction

From the repository root with Node 24, the project dependencies and the Python environment for the [assembly check](evidence/assembly.py), run the following commands.

```sh
yarn moonwatch:build
node scripts/moonwatch/verify.mjs
python3 scripts/moonwatch/evidence/draw.py
python3 scripts/moonwatch/evidence/lock.py --beats
python3 scripts/moonwatch/evidence/banking.py
python3 scripts/moonwatch/evidence/gears.py
python3 scripts/moonwatch/evidence/pickup.py
yarn jest --runInBand src/features/moonwatch/__tests__/mechanism.test.ts
```
