# The power train, nested shafts and reverse settings

The [DTK 3861 service](https://ameblo.jp/t-watch-blog/entry-12959707282.html) shows the assembled plate, loose wheels and the underside. The following comparisons use JPEGs embedded in its PDF print. Views 19, 27, 33 and 45 are print objects 035, 044, 050 and 062. They come from one service. The numbers in **pixels** describe these frames. All **mm**, tooth forms, depths and running fits below describe this reconstruction.

The tables below record the shaft and tooth-profile revision. See [the subsequent joint bearing fit](TRAIN-BEARINGS.md) for the new intermediate, escape and fork axes, wheel radii and running gaps.

## What changes in the images

[train_photo.py](evidence/train_photo.py) projects the exported triangles of the earlier and current meshes in red onto each image. Loose objects have independent poses and scales. A silhouette can test relative proportions, with no absolute calibration. Widths are transverse to the shaft. Areas use intersection over union (IoU). The same controls are applied to both exports.

| Frame and control              | Held-out feature                         | Photo, px | Before, px |    Now, px |
| ------------------------------ | ---------------------------------------- | --------: | ---------: | ---------: |
| 19, shaft ends and wheel width | Runner at 53% from upper pivot           | 16.1–19.6 |        7.9 |       17.1 |
| 19, shaft ends and wheel width | Runner at 89%                            | 10.1–14.8 |        7.9 |       10.8 |
| 19, shaft ends and wheel width | Minute counter at 51%                    | 18.1–22.1 |       10.8 |       18.5 |
| 33, ellipse through outer rim  | Center pipe at −152 px                   |      26.9 |       11.3 |       26.6 |
| 33, same rim                   | Center pinion at −38 px                  |      61.7 |       18.4 |       63.1 |
| 33, same rim                   | Center transition at −52 px              |      30.4 |       18.3 |       63.0 |
| 33, fourth rim                 | Fourth journal at +54 px                 |      27.9 |       12.1 |       17.1 |
| 45, seven axes and six seats   | Third and fourth setting radii           | 13.8–14.5 |       12.1 | 13.9, 14.1 |
| 45, same scale                 | Intermediate, escape, fork setting radii |  9.8–10.7 |       12.1 |       10.1 |

- **19.** The loose arbors have broad shanks, then narrow hand ends. Sample brightness thresholds 115, 150, 180 and 210 of 255. Use the end-to-end distance for axial fractions and the maximum transverse wheel extent for scale. The plate and heart positions along the shafts remain uncertain. The underside of the hand and the unseen bearing depths constrain where each step can go.
- **33.** Fit the rim away from the central shaft, correct for projected wheel thickness and hold the spoke rotation fixed. Stations are signed distances from the rim center, positive toward the caseback. The table uses gray 185. Across 150, 185 and 220, the center shaft IoU in a 68 px strip from −182 to −27 px rises from 0.472–0.491 to 0.701–0.714. **The pinion remains too long** and the −52 px section gets worse. Lifting its lower end to Z +0.85 alone would leave a 0.78 mm axial gap above the barrel teeth. Moving the complete drive requires a joint refit of barrel wall, spring, wheels and supports. The fourth wheel's broader upper journal still projects too narrow. The comparison does not establish the exact end lengths.
- **45.** Use the mean of the two affine scales and re-center on each observed setting. Measure the outermost dark radius in the median of 360 radial traces at thresholds 105, 125 and 145. This compares size only. The two larger faces and three smaller ones are visible. The stepped pockets and retaining rims below their surfaces are inferred. Group 007 carries these reverse faces in the exploded view. Its separation from 001 is for display. The five faces do not establish five additional physical jewels.

## Connected fits

The runner (026) now steps from radius 0.210 to 0.133 to 0.097 through the hollow center arbor (013) and minute hand. The center arbor itself changes section through the plate bushing and inside the cannon pinion (058). The 0.3836 radius land overlaps the 0.384 bore by 0.60 axially. Its minimum clearance over 193 sampled relative phases is 0.000194 mm, consistent with a lower bound from the inscribed bore. This represents a fitted interface visually. No friction or torque is simulated. The minute counter (027) now steps from 0.222 to 0.129 through the enlarged fixed winding sleeve and the two levels of the plate bearing. The enlarged jewel has a flat annulus opposite the fixed sleeve. The gap is 0.003. An earlier bevel left 0.00707, beyond the 0.005 seat limit. Forcing the sleeve 0.004 into the new seat produces interference. The hand seats and pivot locations are unchanged.

The [section checks](evidence/train_sections.py) measure gaps of 0.01778 and 0.01792 between the two runner steps and the center tube. The runner clears the minute hand by 0.02959 and the minute counter clears the winding sleeve by 0.06772. Extending either runner shoulder into the next bore causes interference. So does offsetting the fitted center arbor by 0.001. The reverse settings pass through the display skin and sit inside five counterbores with 0.006 clearance to the floors. Each rim meets both the face and the surrounding skin. Moving each setting 0.010 deeper strikes the plate. Only the fourth staff passes through to this side.

## Teeth and axial overlap

The barrel rim moves toward the caseback while remaining on the drum. The longer center pinion now covers the full 0.210 of that rim. The fourth and intermediate wheels and both driven pinions are fitted together at fixed centers and speeds. [The previous fit](TRAIN-MESH.md) describes the uncalibrated same-staff radius measurements and the ideal working-path calculation.

| Model pair                  | Illustrative pressure angle |     Tip radii, mm | Axial overlap, mm | Ideal path / base pitch | Clearance, 481 phases, mm |
| --------------------------- | --------------------------: | ----------------: | ----------------: | ----------------------: | ------------------------: |
| Fourth 60 / intermediate 16 |                         14° | 2.89600 / 0.81630 |             0.150 |                   1.085 |         0.002214–0.002371 |
| Intermediate 78 / escape 13 |                         17° | 3.14238 / 0.56063 |             0.097 |                   1.061 |         0.001662–0.001883 |

The ratios on the intermediate and escape staffs are 0.25977 and 0.30187 against 0.2581–0.2612 and 0.30164 in DTK 27. The fitted involutes provide positive running clearance with flank engagement on either side of the play. Shortening the rims alone, shifting the phase or removing axial overlap fails [power_path.py](evidence/power_path.py).

**The absolute size disagreement remains.** Conditional installed estimates put the fourth and intermediate tips at 2.646–2.749 and 2.797–2.947 mm in model coordinates. Both upper limits are inside the model pitch circles. None of 88 plate registrations in [train_fit.py](evidence/train_fit.py) puts both matched pairs in the historical bands. An independent view of the axes and a better constraint on counts are needed before inferring a new layout.

## Co-axial wheel and lever

In DTK 27, register the eight long tips and hold out the arms and the pinion. The new return flank narrows the long arms while retaining the working tips. At gray 220 the outer annulus IoU rises from 0.526 to 0.590 for the view with the pinion projecting upward in the image. Moving the pinion face from Z −0.160 to +0.221 reduces the projected center error from 10.97 to 3.20 px in this pose. Reversing the depth sign **increases** this error from 23.79 to 33.80 px. The planar result is 17.33 px in both models. The photo supports the direction much better than the exact height.

Fit the fork using its staff and three stones. The swept neck improves planar IoU from 0.650 to 0.665 at gray 195. The free end still misses by 10–15 px across three depth signs and thresholds 175–215. The two banking lands stay in place because the [installed controls](evidence/bank_registration.py) constrain their posts. The two minimum approach gaps in [banking.py](evidence/banking.py) are 0.001089 and 0.001100. The long and short levels, three stones, pivot centers and motion are preserved. A swept geometry test bounds sampled gaps. Real lock, impulse and draw under load remain unresolved.

## Replay

Run at the repository root with the assembly evidence environment, Pillow, SciPy and Shapely. The last command additionally needs the user-provided print extracted with `pdfimages -j PRINT.pdf DIR/img`, the earlier GLB and a destination directory. The script checks all four image hashes. These standalone checks add no CI job.

```sh
python scripts/moonwatch/evidence/train_sections.py
python scripts/moonwatch/evidence/train_profiles.py
python scripts/moonwatch/evidence/train_clearance.py
python scripts/moonwatch/evidence/power_path.py
python scripts/moonwatch/evidence/openings.py
python scripts/moonwatch/evidence/test_fork.py
python scripts/moonwatch/evidence/banking.py
python scripts/moonwatch/evidence/train_fit.py DIR
python scripts/moonwatch/evidence/train_photo.py DIR before.glb public/assets/moonwatch/movement.glb outlines > comparison.csv
```

## Previous fourth journal and center trial, DTK 33

The following trial used a circular shoulder. The [joint fit below](#joint-fit-of-the-fourth-pinion-jewel-and-drive) supersedes the shoulder and the exposed end of 013.

The visible shoulder of 015 now continues from the pinion to just under the split drive. Keep the plate journal and projecting drive seat on their original axis. Widen the upper jewel bore in 002 to radius 0.340 for the new 0.322 shoulder. The bearing has 0.261 axial overlap and 0.01799 surface clearance. The shoulder ends 0.020 below the drive. [The exported sections](evidence/train_sections.py) reject an extra 0.021 of reach or a 0.019 radial shift. The shape of the transition through the jewel is inferred. The photograph does not tell us where the flutes stop.

The third rises past the fourth in the caseback explosion. A first fit of radius 0.416 gave a close match to the loose photo at 28.80 px but struck a tooth of 014 after just 0.0485 of lift. The pivot spacing is 3.37542 and the third's maximum tooth radius is 3.04661. Keeping both fixed leaves 0.32881 for a circular journal with zero margin. The revised profile clears that envelope by at least 0.0068 for every phase and axial displacement. The test repeats the failed fit at three lift heights. The installed running gap and original explosion offsets stay intact.

In [the rim-based comparison](evidence/train_photo.py) at +54 px, raster width at gray 185 changes from 17.1 to 23.6 px against 27.9 observed. Across thresholds 150, 185 and 220 the range is now 23.0–23.6 against 26.7–32.5. Using continuous projected edges with bilinear gray sampling at the middle setting gives 15.85 → 22.29 against 28.65. The shoulder still looks narrow. The continuous widths at +63 and +85 px stay at 11.97 against 12.6 and 11.7. The shaft still looks too short toward +113 px. The installed drive and uncertain pose limit the use of this view for setting the end height.

For 013 the narrow pipe should begin closer to the web. Holding the web rim fixed in the camera, the outer lanes 19–25 px either side of the axis leave the pinion around 43 px below the center in the photo and 72 px below it in the model. Moving the center web down 0.866 in model Z to bring the two closer strikes the underside of 004 in the exported pose. Raising the pinion instead loses barrel engagement. A trial shortening the pinion to Z +0.095 and continuing with a smooth 0.466-radius pipe drops the gray-185 shaft overlap from 0.707 to 0.681. A wide upper shoulder could recover silhouette area but would leave two broad bands where DTK shows one. The trial retained 013 and the surrounding gears pending a joint solution. No result here establishes tooth counts, manufacturing fits or actual depths.

## Joint fit of the fourth pinion, jewel and drive

**Observation.** In DTK 33 the flutes extend to a narrow pivot. In DTK 29 and 30 only a small spot of light comes through the fourth jewel. In DTK 26 the two loose drive faces show an opening above a stepped hub and a split tube on the opposite side. The photos do not expose an assembled cross section.

**Registration.** [The offline comparison](evidence/shaft_registration.py) fits each loose rim independently at grayscale thresholds 150, 185 and 220. The ellipse determines scale and foreshortening under an orthographic projection with the exported rim radius and web thickness. At 185 the three DTK 33 scales for 013, 014 and 015 are 33.01, 32.85 and 34.62 px per model mm. Their tilt cosines are 0.167, 0.517 and 0.407. The shafts do not enter the rim fit. These are conditional estimates from one service. The threshold ranges measure sensitivity.

| DTK 33 at gray 185, px from rim center |  Photo | Previous GLB | Revised GLB |
| -------------------------------------- | -----: | -----------: | ----------: |
| 013 lower reach                        | 174.74 |       180.96 |      176.15 |
| 014 lower reach                        |  65.52 |        66.34 |       66.34 |
| 015 width at +54                       |   27.9 |         23.6 |        27.3 |
| 015 upper reach                        | 127.65 |        99.32 |      114.86 |
| 015 lower reach                        | 101.62 |       119.59 |      119.59 |

The 015 silhouette IoU within 22 px of the axis from +42 to +126 increases from 0.558–0.588 to 0.702–0.744. The upper tip is still about 13 px short. Moving it farther would leave it proud of 022. The other end still projects too far in this view and retains its seat in the running seconds hand. The upper pivot of 014 is hidden by its rim, so the lower agreement alone cannot settle the loose wheel identity.

**Independent limits on the upper stack.** Locate each DTK 26 opening from the dark edge, excluding rays that run through the split. Across three edge thresholds and three rim thresholds the apparent reach from the web is 0.901–0.980 on the cap face and 0.733–0.757 on the split face in model mm. The revised cap extends 0.925 instead of 0.430. Its projected error along the shaft drops from 11.04–12.56 to 0.07–1.26 px. The split foot extends 0.712 instead of 0.887, leaving room for the bearing. Its error drops from 3.41–4.20 to 0.58–1.17 px. The split reach still falls slightly outside the estimates. The visible hole to stone diameter ratios in DTK 29 and 30 are 0.134–0.164 and 0.198–0.219. Shadow and the bore wall can obscure the opening. The geometric ratio decreases from 0.651 to 0.366. Neither view fixes the bore or seat depth.

**Mechanical inference.** Extend the ten leaves to Z 1.595 so 014 can rise through their gaps. Carry a radius 0.173 journal through the jewel of 002 and the split drive 022. The jewel spans Z 1.615–1.876 with 0.020 clearance at either end and 0.01799 radial clearance in the exported pose. The drive wheel rim, all pivots, tooth phases and lift offsets stay fixed. [The section checks](evidence/train_sections.py) measure a gap of 0.001699–0.001787 through 65 phases at each of four lift heights. Advancing the driven tooth by 0.12 pitch collides at every tested height. The 0.416 round shoulder still blocks separation. Offsetting the pivot by 0.019 or bringing either end 0.021 closer to the jewel also collides.

**Center pipe.** Shorten only the free end of 013 by 0.150. At all three thresholds the lower reach discrepancy falls below 2 px. The 0.600 friction land remains intact. As a cross-check, transfer the apparent end of the cannon pinion in DTK 4 to DTK 6 after removal, omitting two of twelve fixed landmarks per trial. The exposed pipe end appears 7.06–8.06 px lower with an affine fit, or 6.25–7.54 px lower with a similarity fit. Full-fit RMS errors are 1.40 and 2.86 px. This supports a recessed end but cannot distinguish 0.74 from 0.89 model mm of recess. The oversized length of the broad pinion remains unresolved under the barrel and 004 constraints above.

To replay with the extracted PDF images and optionally compare a saved earlier export, run the following from the repository root. No service images are bundled.

```sh
python scripts/moonwatch/evidence/shaft_registration.py DIR before.glb
python scripts/moonwatch/evidence/train_sections.py
```
