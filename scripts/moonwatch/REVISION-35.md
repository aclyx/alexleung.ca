# Revision 35 · Train bridge

The service images support the outline and some of the locations on the
exposed movement. They do not establish the dimensions of every component.
This revision changes the common 3D export. The existing clock, gear ratios,
clutch travel and timing remain unchanged.

## What stays on the plate

The [DTK service series](https://ameblo.jp/t-watch-blog/entry-12959707282.html)
and the [video sequence](https://www.youtube.com/watch?v=gJDGvSYPijA&t=166s)
show the same movement. The numbers follow the zero-based photo index.

- [Image 23](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/7f/30/j/o1080086415760513412.jpg)
  shows the drive, the small striped support, the pallet bridge and three
  slotted heads around the perimeter of the broad bridge. The fork has
  moved away from the central runner axis.
- [Image 28](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/69/80/j/o1080086415760513429.jpg)
  exposes the opening beside the fourth wheel. A short channel and a
  longer channel each have a recessed floor and an open end.
- [Image 29](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/86/27/j/o1080060715760513821.jpg)
  shows the vacant screw seats, three loose screws, a slender strip along
  the longer recess, a loose cylinder and a different angle of the fork.
  In [30](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/19/5f/j/o1080060715760513824.jpg)
  the winding mechanism and the stepped underside are visible.

The reconstruction uses a common pierced perimeter at several heights.
The center bearings share a face with the surrounding metal. The exploded
view still separates the upper bearing layer for inspection. The source
shows one bridge. The circular trim ends at the opening above the center
wheel. Previously it crossed the opening unsupported.

The rim screw near the curved slot was missing. The drive-side screw
formerly in the lever group now belongs to the bridge. The counter-side
screw moved to the mean of two mounted picks. The narrow seat beneath the
balance cock ends at the edge of the plate. The post bore follows the
winding click spring's own anchor through each layer. The first clearance
was 0.04396 model mm. The final minimum is 0.00399 across 360 control
samples, within the existing 0.006 upper limit. This is a model clearance.

The exposed review camera now retains the runner spring, eccentric and
adjacent head. It removes the split pivot fastener and two other screws
already lifted in the service. The model keeps the spring aligned with the
runner. The direction of the free fork after removal varies in the photos.
They cannot establish its operating preload, contact radius or flexure.

## Measurement

The [feature table](evidence/train-bridge.csv) records 38 image picks in
each of three views. The last column is the highest surface in the two
bridge groups at that location. Blank means the vertical ray passes
through. Other parts in the complete watch may occupy the same location.

Fit an affine transformation from the five model axes in the [camera
table](evidence/bridge-fit.csv) to each photo. In order, the axes are the
center, third, fourth, barrel and minute transfer. Their model coordinates
are (0, 0), (3.9, −2), (6.777, 0), (−2.94, −6.24) and (−3.468, 1.882).
The wider fit maps 23 or 29 into 28 by a planar projective transformation
using those five axes and three screw centers. Then use the inverse affine
transformation of 28. The wider fit cannot independently validate the
screws. The side-by-side viewer uses a separate similarity transformation
on 23, preserving the photograph's proportions.

Compare filled footprints at 0.025 model mm per sample. The mounted outline
has [54 marks](evidence/bridge-profiles.csv). The loose bridge has
[67 separate marks](evidence/detached-29.csv) on the upper edge. The loose
photo informed which openings were pierced. Its perimeter was digitized
after the first fit. Inspection of that overlay led to trimming the ring,
so the final comparison includes feedback from this view.

| Outer silhouette                                 | Revision 34 | Revision 35 | Median edge distance in model mm, 35 |
| ------------------------------------------------ | ----------: | ----------: | -----------------------------------: |
| Mounted 28, five bearings                        |      87.76% |      97.63% |                                0.056 |
| Detached 29, five bearings                       |      82.46% |      89.81% |                                0.351 |
| Detached 29, five bearings and three screw seats |      87.85% |      94.92% |                                0.182 |

The percentage is intersection area divided by union area. Both model
groups include their fittings for consistent comparison across releases.
Hiding the three pieces excluded in the exposed camera changes the last
two results to 89.57% and 94.63%. The three perimeter screws are still
installed in the model. A high score cannot establish thickness or drilling.

The seven small holes did not control the camera fits. With five bearings,
four centers in 23 and one in 29 pass through. With the wider fit, seven
and six pass through. The mark at (714, 210) in 29 still hits the wall.
Both channel floors register in all three views. The long channel's outer
opening misses under the five-axis fit of 29. The wider fit puts it inside.
Keep both results. Enlarging a bore to fit an uncertain projection would
also change the underside.

## Verification and remaining uncertainties

Run the [project checks](README.md). The export verifier probes 408 rays
at 17 features, 46 rays around the central trim, the cock seat, the bore
below the blade and the split pivot shelf. The full comparison kit includes
the two registrations, before and after contours, exposure checks and
golden images. The rear assemblies, operating watch and teaching views
all use the same geometry.

The original observation at (360, 266) in the 176-second frame moved from
3.41 to 4.54 pixels away. A nearest-vertex comparison is sensitive to the
triangulation. Keep this discrepancy open. Verify the profile of the plate
near the balance, the thread and post sizes, the underside steps, the
load on the slender strip and the loose cylinder against another 3861.
The drive diameter, both mesh distances and the yoke path need a joint fit.

## Wheel and edge measurement update

In the [uncased photograph](https://www.webchronos.net/features/66767/2/),
the earlier scan could count gold beyond the drive rim. Follow each ray
outward from the rim and take the first sustained loss of gold. Exclude
the cap and neighboring teeth. Four thresholds now give a diameter of
171.4–172.2 pixels against 169.2 projected. In [23](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/7f/30/j/o1080086415760513412.jpg)
and [25](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/ff/39/j/o1080086415760513421.jpg)
the model still projects 4.8–9.5% small. The wheel stands above the
bearings used to set the camera. Its true size remains open.

Fitting angular spacing across the exposed arcs gives 68 brightness
peaks on the drive and 33 on the coupling. In the uncased photograph
the strongest periodicity across three bands, three channels and four
thresholds supports 80 and 60 teeth. These reuse the same pixels. The
service photographs give weaker, inconsistent peaks. The second harmonic
cannot verify the modeled 120 and 160 fine teeth. Keep both current meshes.

At 176 seconds the distance to the sampled outer boundary at (360, 266)
also increases, from about 3.3 to 5.4 pixels. In photo 25 the upper edge
at (663, 479) gets farther away with two controls and closer with five
and eight. The face and underside of the bevel still need separate
measurements. See the review kit's tools/edge-176.py and
tools/wheel-registration.py with the reference images and raw results.
