# Revision 40 · The pallet fork and the curved bridge

The upper bridge, intermediate wheel, drive wheel, smaller support, lever and plate appear in different stages of a 3861 service. The screenshot with the balance removed can be checked most directly against [DTK 23](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/7f/30/j/o1080086415760513412.jpg). The camera, screw population and state of disassembly matter. The loose part photographs show openings and contours that disappear when the movement is assembled.

## Two fixed posts

[DTK 28](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/69/80/j/o1080086415760513429.jpg) shows two dark circles beside the pallet bearing. They survive removal of the fork and bridge. The [second service](https://www.bilibili.com/video/BV1dUZ4B2EYr/?t=344) shows the raised posts next to the tail before the bridge goes on. The strongest interpretation is a pair of banking pins that limit the swing of the fork. The contacts are too small to resolve in motion.

[Bank registration](evidence/bank_registration.py) projects the exported posts into DTK 28, 31, 34, 36 and 46 and the frames at 344 and 346 seconds. Use the 1080-pixel DTK files and the 898 × 505 player captures. At each seed, fit the radial contrast on 120 rays. The two jewel centres and two screw seats control a local affine map. Repeat with the balance axis. Neither fit uses the post centres as inputs to the camera. The reconstructions use these measurements, so they measure agreement with the design sources.

With four controls the spacing ranges from 1.134 to 1.224 model mm in the five stills and 1.191 to 1.199 in the two frames. The model uses 1.161. The ten still-image centre errors have a median of 1.60 pixels and a maximum of 2.84. For the second service the median is 4.92 and the maximum 6.11. Including the balance can increase the miss to 7.31 pixels. The apparent radii of the dark bases in the stills and the highlights in the video differ. The stepped top, 0.303 body radius, 0.238 cap radius and axial insertion are estimates.

The fork, pins and animation share a bank angle of 0.13 radians in either direction. This angle was already part of the animation. The projected tail width and pin spacing constrain the geometry at each limit. The stops do not determine motion dynamically. The roller drives the animation and the poses clamp at the bank. In [the exported mesh check](evidence/banking.py), each pin approaches within 0.0012 model mm at its bank and the other remains over 0.30 away. The positive gap prevents interpenetration. At 2.5% overtravel the triangles must intersect the corresponding pin. Repeat over the 721 live poses and 521 evenly spaced fork angles.

## Loose fork

[DTK 27](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/80/56/j/o1080074715760513427.jpg) shows the fork beside two loose wheels. The fork has one arm from the staff towards the roller, a wider waist between the stones, and a step down to the tail. The model retains the three existing working tips. The heel joins the arm to the horns on a lower level. Its underside is inferred. [The connectivity test](evidence/well_supports.py) checks that the fork forms a single assembly.

[The projection test](evidence/fork_projection.py) registers the pivot and three stone tips and compares a mask of the entire fork with the triangles. At a grey threshold of 195 and zero depth correction, silhouette intersection divided by union rose from 33.59% to 70.87%. The control residual is 1.64 pixels. The distal tail alone lost overlap, falling from 38.16% to 20.58% in a fixed region below row 546 and left of column 810. The end misses by 14.54 pixels. The tail moves between the installed stops, while the loose projection still shows a different angle. The script retains both possible depth signs and three thresholds. A second loose view with the same face exposed is needed to separate foreshortening from error in the shape.

## Apertures and working heights

[DTK 24](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/b2/7c/j/o1080060715760513417.jpg) shows the upper rim and the light passing through each opening. Their centres differ. Across five central scans of the last round bore, the dark band spans 20.3 to 21.9 pixels. The model uses the rim centre at (882, 270.75) in that image. Its end wall is 0.475 model mm deep. The web above the fork is 0.294 deep, up from 0.044. The working levels of the intermediate rim, the escape wheel and pinion, the lever and the balance roller moved together by 0.25 towards the mainplate. Staff bearings, pinion angles and the upper face of the bridge stayed put. This is one fit that allows the parts to pass. No service dimension establishes the height.

In the detached projection, using the original camera and threshold 213, the outside silhouette overlap rose from 88.79% to 93.61%. The bright opening at the end moved from 16.8 to 5.55 pixels off centre. Its projected span is 57 × 38 against 54 × 37 in the photo. The smaller central opening now has a more accurate height but worse overlap. The slot still projects nine pixels too wide. The two round mouths and slot retain their original centres, which differ by 2.03 to 3.29 pixels in the [installed service view](https://www.bilibili.com/video/BV1dUZ4B2EYr/?t=354). The service camera hides the end bore. Exact underside cuts, thread geometry, the orientation of the forked spring near the centre and the full pattern of unoccupied holes remain open.

## Replay

Build with yarn moonwatch:build and run node scripts/moonwatch/verify.mjs. Use the [assembly environment](evidence/assembly.py) with Pillow and SciPy. The measurement scripts write CSV to standard output.

```sh
python scripts/moonwatch/evidence/bank_registration.py DTK FRAME_DIRECTORY
python scripts/moonwatch/evidence/fork_projection.py DTK/27.jpg fork.svg
python scripts/moonwatch/evidence/arch_service.py FRAME_DIRECTORY edges.csv
python scripts/moonwatch/evidence/banking.py
python scripts/moonwatch/evidence/regulator.py
python scripts/moonwatch/evidence/well_supports.py
python scripts/moonwatch/evidence/gears.py
python scripts/moonwatch/evidence/all_pairs.py
python scripts/moonwatch/evidence/assembly.py
```

The review archive also contains the unchanged loose-bridge comparison, camera presets, input hashes and prior renders. Use identical original JPEGs and player frames to reproduce pixel measurements. The reference files are listed by their original locations.
