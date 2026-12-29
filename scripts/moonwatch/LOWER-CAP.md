# Could the loose pink setting belong to the lower balance bearing?

**Plausible, still unassigned.** [DTK 42](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/14/16/j/o1080086415760513646.jpg) shows a purple center between two retaining tongues. [DTK 44](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/25/ac/j/o1080060715760513648.jpg) shows a loose pink disc in a warm-colored rim beside the stem and pinions. In [DTK 45](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/6f/47/j/o1080086415760513649.jpg) the tongues are still visible and the center looks gray. The sequence covers one service. No frame shows the disc being lifted from this seat. Keep the existing endstone on group 001 and leave the loose item flagged as a candidate in the [photo index](PHOTO-INDEX-31.csv).

## What changed in the same location

All picks here use the 800 px PDF images, with the origin at top left. An affine fit from 42 to 45 uses the center, three purple bearings and fifteen fixed openings. The retainer at (442,143) maps within 1.22 px of the mark (461,146). Control RMS is 1.75 px. Using just the first four controls gives 2.84 px miss. The remaining fifteen give 1.27 px. Leaving out one point at a time gives 0.61–1.59 px.

The median of `(R + B) / 2 − G` in a 6 px radius falls from 33 to 2. The loose center at (566,352) reads 45. Shifting the marks by one pixel along either axis and using radii 4, 6 and 8 gives ranges 32–35, 1–3.5 and 44–46. At the three other bearings the same index rises from 28.5 to 45.5, 32.5 to 47.5 and 8.5 to 37.5. The change is local. Shadow, reflection, exposure or the underlying metal could affect the apparent color.

## Size and shape checks

Scale the plate views by the center-to-fourth distance in the export. The outer brightness transition is at radius 21 px in both. The modeled sleeve predicts 21.05 and 21.40 px. The central opening looks narrower than the model. On the marked row and the row above, the first brightness crossings at 60, 70 and 80 give 6.52–7.46 px in 42 and 4.86–7.10 px in 45. The model's 0.493 mm gap between the opposing tips projects to 11.29 and 11.48 px. A highlight can move these edges. This discrepancy warrants a better view of the tongues.

In 44 the loose rim spans 61.1–63.0 px at mean RGB thresholds of 165, 185 and 205. The median radial profile puts the inner pink boundary near radius 21 px. The table applies three alternative scales derived from other pieces in the same photograph. Dimensions are **model mm**.

| Scale reference in DTK 44  | Exported width | Loose outer diameter | Pink diameter |
| -------------------------- | -------------: | -------------------: | ------------: |
| Winding pinion across tips |          2.214 |          1.138–1.166 |   0.778–0.782 |
| Inner stem pilot           |          0.438 |          1.161–1.201 |   0.775–0.825 |
| Sliding pinion across body |          1.972 |          1.316–1.339 |   0.893–0.904 |

The exported endstone is 1.102 across, its brass collar 1.162, the sleeve 1.838 and the retaining tongues together 1.777. Two estimates are close to the collar. The third is larger and the apparent pink field is consistently smaller than the full modeled stone. A bezel may hide its edge. Unknown tilt, thickness, shading and the approximate pinion and stem shapes limit all three scales. This evidence cannot resolve the loose part's identity or justify adding another jewel.

## Replay

Run `python scripts/moonwatch/evidence/lower_cap.py PATH_TO_IMAGES` from the repository root with the dependencies for [the bridge checks](CHRONOGRAPH-AUDIT.md), Pillow and SciPy. Use the supplied PDF extractions `img-059.jpg`, `img-061.jpg`, `img-062.jpg`. Omitting the directory runs only registration and exported geometry checks. No assets, movement states or CI jobs change.
