# What sits under the chronograph seconds wheel

## Read the exposed bridge

Find the centre bore in [DTK 23](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/7f/30/j/o1080086415760513412.jpg). Its brown outer ring differs from the purple bearings to either side. The small slotted screw above it holds a thin spring. In this exposure the fork points to the left, toward the hollow brake post. The large toothed wheel at lower left still hides some of the train.

The [service photographs](https://ameblo.jp/t-watch-blog/entry-12959707282.html) show the spring in several positions. Photos 21, 23, 25 and 28 show the bridge on the plate. Photo 29 shows the bridge loose. The whole fork, eye and the path of a shallow recess are clearer in 29. The second service at [5:40](https://www.bilibili.com/video/BV1dUZ4B2EYr/?t=340) and [6:20](https://www.bilibili.com/video/BV1dUZ4B2EYr/?t=380) shows the spring back over the bushing. These frames expose the mounting arrangement. The installed runner hides the actual interface.

A [watchmaker describes the two press-fit centre wheel bushings](https://omegaforums.net/threads/3861-movement-broken-update-read-first-post.120071/page-14) in the mainplate and barrel bridge. [The same watchmaker discusses spring tension and tooth engagement](https://omegaforums.net/threads/speedmaster-3861-chronograph-issue.150321/) as possible causes of hand stutter. That supports the function of the spring. Neither account supplies a dimensioned section.

## What changed

Both fixed centre supports have a warm metallic finish. The bridge bearing has a stepped annulus. The adjacent third and transfer bearings retain their jewel finish. A single circular pocket with a narrower extension toward the fixing now crosses the two display meshes. The separate inspection layers represent one bridge.

One continuous leaf replaces the thick stem, two arms and two raised pads. Its eye rests on a post attached to the bridge. Both tips curve around the staff. The runner and its collar rotate together just above the leaf. The brake acts separately on the runner. The spring stays in its working orientation during start, stop and reset. The illustrated bend is static. Only the service cameras displace the leaf with the runner removed.

The model leaves 0.003 model units between both tips and the underside of the collar to prevent penetration. A physical spring under load needs contact. The drawing does not simulate spring force, drag or stutter. The underside contact, height, thickness, pocket depth, screw shank, material composition and preload remain estimates.

## Repeat the measurements

From the project root use the environment in the validation guide. The image pass also needs Pillow and SciPy. Use the original numbered JPEGs from the [index](evidence/verified-sources.json) and the four second-service PNGs named frame-340.png, frame-376.png, frame-378.png and frame-380.png.

```sh
node scripts/moonwatch/verify.mjs
python3 scripts/moonwatch/evidence/runner_leaf.py
python3 scripts/moonwatch/evidence/runner_leaf.py --stills STILLS --frames FRAMES
```

The image pass checks the DTK hashes. It measures the median colour of annuli sampled around the independently picked centres. In 23 the centre sample is RGB 83, 37, 38. The adjacent samples are 53, 6, 37 and 62, 17, 50. Colour helps distinguish the components under the same lighting. It cannot identify an alloy.

Across 16 unobscured sections at 5:40 and 11 at 6:20 the median dark band spans 18–19 and 14–15 pixels respectively as the threshold changes. Both midlines fall 2.5 pixels to one side of the screw-to-centre line. These are apparent widths affected by shadow, bevel and projection. The screw-to-centre span gives approximately 34 and 35 pixels per model unit. The redesigned neck is roughly 0.42–0.45 wide including the bevel. The old stem was over 0.61 wide.

## A failed fit at the brake post

The image-plane angle from screw-to-centre to screw-to-fork is 56.33° in 23, 51.86° in 25 and 54.37° in 28. The points refer to the inside of the U. They do not locate the outer tips in three dimensions. Rectifying 23 onto 28 with five bearings and three screws changes the estimate to 57.41°. The same procedure changes the loose bridge from 107.84° to 113.77°.

A rigid turn at the installed height overlaps the brake post at every integer degree from 44 through 70. The comparison for 23, 25 and 28 uses 43°, the last clear sample on approach from zero. This leaves a visible discrepancy. Photo 21 and the detached pose clear at their sampled endpoints. The sweep does not establish a continuous path to those endpoints.

The [earlier registrations](evidence/train-bridge.csv) put the post around (−0.11, −5.31) in photos 23 and 28. The model uses (0.162, −4.86). The difference is about 0.53 model units. Resolve the height and centre of the post against another angle with the brake attached, then check the pivot, the cam follower and the shoe together. Moving the brake to clear a parked spring alone would give too little information about the assembled mechanism.

## Regression evidence

The new rays check one continuous leaf, both tips at six points, clearance around the staff in 72 directions, the pocket and surrounding surface, both bushings and the adjacent jewels. The seat check requires all spring-to-bridge contacts at 2.141. The assembly sweep retains its independent 0.005 upper bound at the collar. The six tip gaps are 0.003. Across the 39 saved views ten images changed. One of the 288 landmark scores changed, from 0.37 to 0.35 pixels on the bridge. A closer mesh vertex does not establish a corresponding physical improvement.

The [previous review](REVISION-43.md) records a conflicting retail image and residual bearing errors. Those discrepancies remain open.
