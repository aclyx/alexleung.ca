# Minute counter and rear hearts

[DTK 18](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/36/bd/j/o1080086415760513397.jpg) shows the recorder in the movement. [DTK 19](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/76/02/j/o1080060715760513400.jpg) shows the loose wheel from below. Both photographs come from one Cal. 3861 service. Coordinates use the 800 px JPEGs in the supplied print, measured from the top left.

## The minute wheel, group 027

In 18 the gold field opposite the heart is continuous. The former small through port and broad upper left sector in the model exposed the gray plate. Two dark arcs remain near the heart. The model uses these to place two cuts in the raised deck and leaves the opposite field solid. Neither the hidden lengths of the arcs nor the depth of the cuts is resolved. Shadows could contribute to both dark areas.

Align the minute axis at (524,176) and turn the heart by the direction to its gray mark at (543,192). Use 23.7 px per model mm. Omit the heart and a 0.062 model mm border around it. Over radii 1.04–1.87, measure the area of intersection divided by union between the exposed deck openings and dark pixels. Vary the axis X by ±2 px, Y from −2 to +4 px, rotation by ±4°, scale by ±3%, vertical compression from 0 to 4% and green-channel cutoff among 65, 90 and 115.

| Model    | Exposed opening area (model mm²) | Overlap p10 | Median |   p90 |
| -------- | -------------------------------: | ----------: | -----: | ----: |
| Previous |                            1.808 |        1.1% |   5.4% | 10.4% |
| Revised  |                            0.153 |       10.3% |  32.2% | 55.2% |

This fits the same image used to locate the openings. Much of the gain comes from reducing their visible area. The lower arc remains too small against the photo. The existing hammer contact profile obscures it. The silhouette at the bottom of the seconds heart also looks rounder in the model. Neither contour has been retimed or reshaped here.

In 19, compare the span from (134,221) to (235,131) across the underside inset with the tooth envelope from (105,240) to (255,104). This gives about 0.67, or 0.65–0.69 when each span varies by two pixels. The lower wheel now has one broad inset, radius 1.620 against 2.415 to the tips. A continuous annular seat joins it to the existing deck at Z 2.460. The dark field may include shadow. Its depth is inferred. The exact phase of this loose wheel cannot be recovered from the shaft alone.

## The seconds and minute hearts, groups 031 and 032

In 18 take disks of radius 2, 3 and 4 px at each secondary mark. The median red minus blue value at (415,292) on the seconds heart is 1. At (543,192) on the minute heart it ranges from −2 to −1. Adjacent wheel samples at (391,233) and (516,152) give 76 and 113. The model previously showed gold through both holes. It now uses a shallow depression in each gray surface. A plug or shadow is also possible. No independent insert has been identified.

Both hearts and upper collars are pierced at the center and fitted directly to the existing shafts. The minute wheel carries a stepped shoulder from Z 2.795 to 2.880 within the 0.520 hammer flat. The upper collars have been narrowed from radius 0.410 to 0.360. These diameters approximate the small visible surrounds while retaining metal around the existing shafts. The larger modeled pivots still limit this fit. The shoulder, collars and their fastening remain interpretations. The dark index and luminous dot on each heart are teaching overlays.

## Replay

Use the Python environment for [chrono_bridge.py](evidence/chrono_bridge.py), plus Pillow and SciPy. Run at the repository root. The photo comparison takes a directory containing the original embedded img-033.jpg and img-035.jpg. Both recorder commands accept an optional final GLB path.

```sh
python scripts/moonwatch/evidence/recorder_faces.py
python scripts/moonwatch/evidence/recorder_comparison.py "$DTK"
python scripts/moonwatch/evidence/chrono_states.py
```

The first test measures the fitted bores, the underside opening, both axial bearing faces and the material beneath each secondary circle. Dimensions are in model mm. The last test samples mesh, braking, pickup, indexing and both directions of reset. Its clearance results apply to the model.
