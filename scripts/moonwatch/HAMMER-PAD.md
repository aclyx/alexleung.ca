# Hammer and spring in the 3861

[DTK 10](https://ameblo.jp/t-watch-blog/entry-12959707282.html) shows a dark red spot near the hammer pivot. The loose blade has a broad, turned end. In DTK 7 and 9 the spot appears near the end of the mounted blade. The model treats it as a spring pad. These pictures do not show the underside contact, pressure, or the height of the pad.

## Locate the pad without fitting to the spot

All coordinates use the original 800 px images from the same service. In 10, fix the pivot at (435, 117), withhold the nearest 70, 85 or 100 pixels around it and register the other arms against the silhouette in both directions. Use gray thresholds 185, 205 and 225 and both reflected similarity and affine fits. Across the 18 fits, the previous center missed (469, 87) by 18.81–19.60 px. Inverting the maps gives a median offset of (−1.401, −0.705) model mm from the pivot. Use that to reshape the short lobe and register the pad. This is a fit to a candidate feature.

The [pad check](evidence/hammer_pad.py) freezes the reflected similarity at 85 px and gray 205. For installed views fit the runner, fourth, minute counter, cam, brake, balance and hammer centers. Keep the previously selected hammer angles, based on the distant arm edges. Neither the spring nor the red mark sets the camera.

| Native pixel error | Previous | Revised |
| ------------------ | -------: | ------: |
| DTK 10, loose      |    19.46 |    1.02 |
| DTK 7, installed   |    14.37 |    0.48 |
| DTK 9, installed   |    16.56 |    3.01 |

## Refit the blade

The new pad center is 1.569 from the pivot, down from 2.150. The original toe radius from the clamp was 14.574. Even with unrestricted rotation it could not reach the revised pad. The new span of 13.985, the curve of the leaf and the broadened tip are a joint fit. A shorter trial at 13.618 hit the plate-mounted pad with the back of the blade. Through #457 the model approximated flexure by rotating the free span.

Run the pad check from the repository root with optional `--before path/to/previous.glb` for the stale-radius control. Over 86 distinct transform combinations the full blade and its working end both clear the hammer by 0.006014–0.006273 model mm. The pad has 0.174 of metal beyond its footprint. The two working faces and the pivot stay in place.

Run [the spring test](evidence/chronograph_fit.py) with `--photos` and the DTK JPEG directory. At gray 210 the loose spring overlap rises from 0.323 to 0.411. The 95th percentile boundary miss is still 29 px. The blade remains narrower than the loose example and the inferred clamp location remains uncertain. A working gap in this model does not establish the force or timing of a real reset.

## Hold the shared clamp through start, stop and reset

The model fixes each heel to the plate. Turning the entire free strip about the screw let material slide through that fixed heel. Keep the original toe paths and bend each strip between its heel and the broadened head. The two cubic edges give a centreline and a local width. Use two bending modes from in-plane unit loads at the toe, weighting curvature by moment arm and inverse width cubed for a blade of constant thickness. Solve for the two amplitudes at each toe position while preserving centreline chord lengths. The head turns with the end of the strip. The viewer and clearance checks use the same deformation.

[The clamp check](evidence/rear_blades.py) samples start, stop, resume, stop and two reset strokes at 1 ms intervals, including returns. For each cap triangle, intersect its rest projection with the fixed heel. Interpolate material displacement to every vertex of the intersection, including points inside long faces. The maximum occurs at one of those vertices. Across 2,806 poses the largest displacement in model mm falls as follows.

| Blade             | Distinct angles | Lap area (mm²) | Rigid strip |  Bent strip | Signed face area ratio | Max edge length change |
| ----------------- | --------------: | -------------: | ----------: | ----------: | ---------------------: | ---------------------: |
| 051 cam jumper    |             153 |        0.14232 |    0.025708 | <0.00000014 |          0.9971–1.0031 |                 0.322% |
| 052 hammer spring |             185 |        0.10553 |    0.072286 | <0.00000014 |          0.9811–1.0224 |                 0.627% |

Bending the old triangles directly collapses one cam jumper face to 0.23% of its area and reverses a hammer spring face (signed ratio −0.379). Triangulating across the span keeps both faces of the blade oriented. The round toes and adjacent steel follow one rigid transformation to within 0.0000006 model mm per coordinate. The old rigid gaps were 0.005128–0.006075 for 051 and 0.006009–0.006266 for 052. See [the revised gap measurements](SERVICE-FIT.md#chronograph-controls).

Run these checks from the repository root with the assembly dependencies. The last two checks are negative controls and should fail.

```sh
python scripts/moonwatch/evidence/rear_blades.py
python scripts/moonwatch/evidence/chronograph_fit.py
python scripts/moonwatch/evidence/hammer_support.py
git show 0b91e7f:public/assets/moonwatch/movement.glb > /tmp/spring-457.glb
python scripts/moonwatch/evidence/rear_blades.py --rigid
python scripts/moonwatch/evidence/rear_blades.py --model /tmp/spring-457.glb
```

These are geometric tests of a prescribed motion. The section model supplies an inferred bend, with the toe position imposed in both coordinates. The edge lengths check mesh distortion. They cannot establish actual stress, spring preload, tangential restraint at the pad or enough torque to reset the hands. Those require loaded and relaxed profiles, a section through the fixing and a force measurement.
