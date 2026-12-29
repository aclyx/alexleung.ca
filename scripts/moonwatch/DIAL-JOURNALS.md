# Dial side journals and cover openings

The [dtK 3861 service](https://ameblo.jp/t-watch-blog/entry-12959707282.html)
shows the same movement at successive stages of disassembly. DTK numbers
here are sequence indices, starting at zero. The pixel picks refer to the
JPEGs embedded in the supplied PDF. Coordinates start at upper left.

| Loose part      | DTK | Image centre in px | Opening in px | Model bore Ø in mm | Support                   |
| --------------- | --- | ------------------ | ------------- | ------------------ | ------------------------- |
| 063 hour lock   | 3   | 559,264            | 45 × 37       | 1.212              | Stationary screw shoulder |
| 064 hour switch | 3   | 288,117            | 26 × 20       | 1.004              | Stationary screw shoulder |
| 065 spring heel | 3   | 166,174            | 22 × 14       | 0.682              | Stationary screw shoulder |
| 068 shelf       | 38  | 80,175             | 20 × 19       | 0.594              | Post on 007               |
| 081 yoke        | 43  | 570,113            | 23 × 16       | 0.468              | Post on 007               |
| 069 cap         | 41  | 477,153            | 25 × 18       | 0.496              | Same yoke post            |

The image extent is the bounding box of the bright connected region
containing the centre, with grayscale above 190 on a 0–255 scale.
Obliquity, shadow and the near wall reduce apparent openings. The
local registration centres on each hole. Other features give direction
and approximate scale, including the lock tail, switch end, heel ends,
cover seats and yoke toe. The photo sizes document **open topology**.
They cannot establish a running clearance.

DTK 2–3 separates the pierced heel and its two marks from the additional
loose leaf in DTK 1. The three heads in the model have shoulders passing
through their respective blanks. Narrow threaded pilots enter annular
seats on 007. The switch has a continuous opening through its raised land
and web. The two locating marks and full thickness at the spring heel stay
fixed. A short overlap retains continuity where the span flexes. This
represents a single leaf with a moving span. The two marks are drawn as
studs. Their exact construction is unclear.

The assembly sweep counter-rotates the fixed hardware of 063–065 before
applying each moving group’s transform. The screw shoulders and heel
therefore stay with the plate during operation. The lock test checks both
journal gaps and the joint between the free span and the heel at each of
1,304 samples across start, stop, restart and the teaching cycle.

The small post still visible after 068 lifts in DTK 38–39 passes through
the adjacent relief of 063. The analogous sequence in DTK 41–45 shows the
loose yoke, cover and uncovered plate. These sequences support keeping the
posts with the movement. Their assignment to 007, head shapes, thread
sizes, post heights and bearing fits are inferred. The model leaves
radial clearance around the pilots and omits the female thread.

The [hour switch study](HOUR-SWITCH.md) covers the updated rocker profile,
through-pin and passage while retaining the 064 journal.

## Reproduction

Run from the repository root after building the movement.

```sh
python scripts/moonwatch/evidence/dial_journals.py
python scripts/moonwatch/evidence/supports.py
python scripts/moonwatch/evidence/lock_return.py
python scripts/moonwatch/evidence/keyless_contact.py
```

The first script accepts a GLB path. The pre-change GLB fails at 063
with zero open radius. Measure the nearest projected triangle through
the **entire** loose blank to catch a hidden web. Then take 72 radial
sections through each assembled bearing, force contact in four lateral
directions, and check five depths on each threaded pilot and its shoulder
seat. The 0.002 mm section tolerance covers the 72-sided wall chord
error and GLB roundoff. Forced contact and the 0.005 mm axial gap are
model constraints.

The minimum openings in group order 063, 064, 065, 068, 081, 069 are
0.60541, 0.50152, 0.34067, 0.29671, 0.23378 and 0.24776 mm in radius.
The radial clearances are 0.01597, 0.01499, 0.01698, 0.03996, 0.01499 and
0.02898 mm. The stationary shelf post clears the moving lock relief by
0.06901–0.14580 mm across 30 distinct lock angles. The 063 and 064
shoulders keep 0.008 mm axial play in the 1,304 lock-return samples.
These are measurements of the educational assembly only.

## Outer wing of the hour bridge · 068

The loose bridge in DTK 38 has a broad, rounded lobe beyond the pivot
and screw next to the folded slide. The installed edge is harder to
distinguish from the underlying plate in DTK 37. The revised wing blends
into the outer arc tangentially. The six holes, adjoining saddle, bearing
depths and slide motion stay in place.

Run `python scripts/moonwatch/evidence/hour_wing.py` to measure the raw
GLB. An optional GLB path allows a regression check against an earlier
export. Fit each view independently to the two screw openings, recorder,
barrel, hammer and wing post. Compare the six installed and ten detached
boundary picks with the nearest projected exterior edge in native pixels.
Positive horizontal errors mean the model stops short of the right edge.

| DTK          | Control RMS | Mean edge error before → after | Right edge before → after |
| ------------ | ----------: | -----------------------------: | ------------------------: |
| 37 installed |        4.65 |                   11.74 → 5.30 |            +14.65 → −9.96 |
| 38 loose     |        6.45 |                  27.84 → 10.54 |            +46.41 → +8.71 |

The different signs matter. Extending the model to the loose extreme
would worsen the installed comparison. The perimeter was held out of
registration but informed the contour. One service, parallax and several
pixels of uncertainty at the installed edge limit the interpretation.

To catch a sharp join, the test also checks tangent changes at 0.3 mm
intervals around the nose. The exported wing clears the setting bridge by
0.13228 model mm and the folded slide by 0.03000 at all 18 sampled slide
positions. Those margins describe the reconstruction only.
