# Intermediate bridge at the balance well

The intermediate wheel runs below the balance rim. Its striped support passes above the rim. The [first teardown](https://ameblo.jp/t-watch-blog/entry-12959707282.html) shows the opening beside the wheel. The [second service at 348 seconds](https://www.bilibili.com/video/BV1dUZ4B2EYr/?t=348) shows the support before the small adjoining bridge goes on. At 354 seconds both pieces are visible.

Revision 71 narrows the inside edge of the body, striped deck and bevel together. It keeps the seat, jewel, underside height and drive axes fixed. Across nine sections per image in four service views, the mean absolute distance from the measured edge fell from 19.34 to 2.96 image pixels. Both services informed the fit. The earlier camera based on two wheel centers misses the new edge by 9–13 pixels at the selected row and performs worse in three images. Even the separate upright check has an 8.2 pixel discrepancy at row 235. The contour remains a reconstruction.

The reference camera in verify.mjs now tests four points at y = 226. At x = 560 it sees the brass wheel, at 564 the plate, at 570 the polished edge and at 581 the striped land. Across three circles at radii 5.32, 5.40 and 5.48 mm, 64 of 1,080 rays hit the support, down from 81. At 5.40 mm the same 22 rays still hit. Its closest modeled distance from the swinging balance is 0.114 mm over 721 poses. The figure depends on the modeled heights.

## Rechecking the evidence

The companion review contains the measured sections, local and two-center fits, camera controls, player timestamps and both validation runs. The [service montage at 111 seconds](https://www.youtube.com/watch?v=gJDGvSYPijA&t=111s) still displays the photograph indexed as DTK 14 in the review. The guide screws and operating pivot have been removed. A bore, a fitted screw head and a post top sit at different heights in an oblique photograph. Preserve the original residuals when testing these alternatives.

Build with Node 24 and the installed project packages. For the clearance and contact checks use Python 3.12 with NumPy, SciPy, trimesh and python-fcl.

```sh
node scripts/moonwatch/build.mjs
node scripts/moonwatch/verify.mjs
python3 scripts/moonwatch/evidence/fittings.py
python3 scripts/moonwatch/evidence/assembly.py
python3 scripts/moonwatch/evidence/all_pairs.py
```

The [reset timing and repeat press](REVISION-70.md) are unchanged. The comparison against revision 69 uses the identical revision 70 model and poses. Ten camera images change around the support. The 288 archived landmark scores remain unchanged, including the 22 above 20 pixels.
