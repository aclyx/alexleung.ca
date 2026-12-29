# Moonwatch 3861 · mechanical review

Start with the [103-group register](evidence/components.csv) and the [DTK photo index](PHOTO-INDEX-31.csv). Look up a numbered item by its **group name**. The first 102 numbers follow the original model inventory. The [follow-up](SERVICE-FIT.md) adds 103 for the curved dial blade and fixing in DTK 0–2. Node order can change. An item marked physical has an identifiable counterpart. Composite groups contain multiple elements, split groups represent part of another assembly and proxies stand for tentative mechanical interpretations. The only teaching-only group is 057 `resetScale`. Other cutaways expose proposed physical hardware. The controls, highlighted contacts, annotations and interchangeable views add no parts to the count.

The audit covers the export. It cannot establish a complete 3861 parts list. The reverse index from [component_coverage.py](evidence/component_coverage.py) maps 329 photo marks to 81 groups. Forty marks are candidates. Some locations mark an opening or the absence of a removed part. Multiple marks can describe a single item. Material batches, solid ranges, jewel-colored surfaces and selection IDs are also unsuitable for counting manufactured parts.

The other 22 groups have no dedicated mark in that index. The intermediate support 003 is visible in 23 and absent in 25. Its identity follows from the sequence. The drum hides 011. The separate slider 056 is a proposed interface and 057 is an overlay. For 070, 084–099 and 101 the [exterior review](EXTERIOR-AUDIT.md) and [chronograph review](CHRONOGRAPH-AUDIT.md) distinguish features seen in assembled photographs from hidden retaining details.

## Sources and scope

- Model baseline [1497e9d](https://github.com/aclyx/alexleung.ca/commit/1497e9dc5fcb37d7751b2ee5775ac5297c8db2ed), GLB Git blob `375207d65bbd27b745b030ab0f2c22e51660d62d`. [#400](https://github.com/aclyx/alexleung.ca/pull/400) adjusted the balance-cock lettering. [#401](https://github.com/aclyx/alexleung.ca/pull/401) closed a narrow joint at the center bridge port. Earlier trials on `bedce62` predate that port correction. The old PDF audit used `5cf296e`. Its numbering and leads are useful, but the measurements below use the current exports.
- The supplied internal report and [DTK’s service](https://ameblo.jp/t-watch-blog/entry-12959707282.html) prompted a new comparison. The 20-page offline print has 47 article photographs on pages 2–14. They are JPEGs at 800 × 640, 800 × 450 or 800 × 553. Page 7 includes both faces of the chronograph bridge and the uncovered runners. Page 14 includes the loose selector parts and both faces of the plate. The original index uses 1080-wide coordinates. The new image measurements use native pixels and top-left origin. The blog’s automatic-winding description conflicts with the [manual-winding specification](https://www.omegawatches.com/en-us/watch-omega-speedmaster-moonwatch-professional-co-axial-master-chronometer-chronograph-42-mm-31030425001002).
- The print, prior DTK photographs and edits of that sequence show **one service**. [Other 3861 views](CHRONOGRAPH-AUDIT.md) help locate exposed pivots. The [second service](REVISION-39.md) also constrains exposed bearings. None supplies calibrated buried dimensions. The 1861 guide provides no dimensions here.
- All lengths below are model mm. Positive Z points toward the caseback. Clearances and overtravel are regression measurements. The mechanism prescribes poses, including winding, coupling, reset and stopping. Geometric interference in a deliberately forced pose establishes a possible stop. It cannot establish torque, preload, timing or even which part drives the other in the actual watch.

## Barrel to escapement

DTK 31 shows the broad train bridge removed. On the back of the watch the center rim crosses above the third and the third above the fourth. DTK 33 shows differently stepped arbors, with the broad center wheel, short third and long fourth plausible assignments. The square aperture of the dark ratchet is clear. DTK 25 and 27 show the stepped pinion on top of the intermediate web and a steel pinion over the two star levels. These are useful constraints on the **order** of surfaces, with no common scale between loose objects.

In the model, winding loads 010 through the square in 075. The hooked 011 ribbon acts between 010 and 009. The drum teeth drive the center pinion. Center motion branches to 058–060 through the friction fit. The fourth carries small seconds and the chronograph drive. The escapement regulates the path through two distinct impulse routes. The barrel also carries the separate hour-recorder clutch. The train ratios imply 60 fourth turns per center turn and 22.5 escape turns per fourth turn. With eight teeth and two steps per tooth that gives six events per second. This is an internal timing constraint on the reconstruction.

| Driver → pinion | Exported counts | Shared Z | Closest tooth gap over one pitch |
| --------------- | --------------- | -------: | -------------------------------: |
| 009 → 013       | 86 / 12         |    0.210 |                0.003015–0.003378 |
| 013 → 014       | 80 / 10         |    0.120 |                0.002054–0.002247 |
| 014 → 015       | 75 / 10         |    0.150 |                0.001699–0.001787 |
| 015 → 016       | 60 / 16         |    0.150 |                0.002217–0.002367 |
| 016 → 017       | 78 / 13         |    0.097 |                0.001667–0.001877 |

[Power path](evidence/power_path.py) separates the actual extrusions by paired tip corners and tooth spacing. With shafts and bosses excluded, it brackets both flanks at 65 positions per mesh. The gap closes within 0.0070–0.0094 of a driven pitch. On each final mesh, shifting the pinion up 0.200 loses overlap, slipping phase by 0.12 pitch interferes, and reducing only the rim loses the flanks. [Whole-gear cycles](evidence/gears.py) complement this with a full recurrence of the modeled tooth combinations and checks on the animation.

### Relative scale of the hidden train

[Train fit](evidence/train_fit.py) remeasures red-minus-blue rim edges at 13, 18 and 23 on the original embedded pixels, with three gray thresholds for the plate boundary. The conditional radii use the model’s 13.48 plate radius. The three fractions are the inside rim, spoke half-width and hub relative to the apparent tip radius. The model uses five openings in each web.

| View and rim          | Photo fractions    | Model fractions  | Conditional optical radius | GLB radius |
| --------------------- | ------------------ | ---------------- | -------------------------: | ---------: |
| 31 center             | .800 / .061 / .322 | .80 / .060 / .32 |                3.910–4.050 |      3.924 |
| 31 third              | .750 / .084 / .352 | .75 / .060 / .36 |                3.103–3.245 |      3.047 |
| 31 fourth             | .772 / .065 / .264 | .77 / .065 / .27 |                2.646–2.749 |      2.896 |
| 25 intermediate       | .816 / .051 / .364 | .79 / .060 / .36 |                2.797–2.947 |      3.142 |
| 27 intermediate loose | .786 / .072 / .362 | .79 / .060 / .36 |                    unknown |      3.142 |

Overlapping wheels contaminate some spokes. Perspective and different Z planes affect apparent radius. The two intermediate views even disagree on web width. On the earlier optical upper bounds of 2.73 and 2.92, the rim-to-pinion envelopes would be separated by at least 0.05910 and 0.12914. Scaling each matched pair while preserving its count ratio and relative tooth form gives a maximum joined reach of 6.72575. The current fourth-to-escape span is 6.89295. Moving the middle axis alone cannot close that difference.

Fit DTK 34, 36, 45 and 46 using center, third, fork and balance axes plus six seats. Hold out fourth, intermediate and escape simultaneously. With affine and projective cameras and each control removed in turn, none of 88 fits puts both rims inside the earlier bands. The middle 80% of fitted radii spans 2.780–2.873 and 2.963–3.058. These are correlated sensitivity trials. The [current paired fit](TRAIN-SECTIONS.md) improves the two loose pinion ratios while preserving the original axes, counts and rates. Both wheel envelopes still exceed the mounted estimates.

## Structure and journals

[Bridge landmarks](evidence/bridge_landmarks.py) checks the detached and installed faces against the GLB. Pixel misses below are at 800 px image width.

- **001 and 007** represent the back and dial-side layers of one plate. DTK 45 and 46 show opposing setting faces, a large eccentric opening, nested recesses, an oblong window and many drilled seats. The stacked beds, blind backing and stepped pocket depths are approximate. The fourth staff passes through the plate. Four static polished discs at the third, intermediate, escape and fork axes falsely suggested exposed rotating ends. They were removed. The reverse faces now occupy five counterbores with a 0.006 axial gap. Only the fourth staff goes through to the dial. The cross section of a real bearing remains unresolved.
- **002 and 005** represent regions of one train bridge. The intermediate support **003** is distinct. In DTK 23 its screw and jewel sit beside the two-screw crescent. DTK 24 shows the loose crescent. By 25 the intermediate pinion is exposed and both small supports are gone. The broad train bridge remains. The exact removal order is unknown. DTK 28–30 shows the plate's broad face, three detached screws, stepped underside, pierced winding wheel, click and spring. Fitting five bearings, then adding four screw locations, gives a 10.46 and 5.66 px miss at the underside winding wheel. This leaves the shoulder geometry open. The apparently missing wedge by the cam follower still has no clear independent part identity.
- **Stem release**. DTK explicitly identifies the loose cylinder in 29. A static insert on 002 is a candidate. Holding it out gives misses of 2.42–3.70 px in 28, 13.68–14.09 in 29 and 9.42–20.88 in 30. In 29 the loose cylinder is about 31 px across with roughly 17 px of visible side wall. Even this foreshortened wall is proportionally deeper than the former 0.415-high cap on a 1.284 diameter. One turned insert now continues into the existing bridge bore. The upper rim stays in place. The lower diameter 1.162, step and total height 1.093 are fitted to the model. The previous cap cut into its own receiver. The new shoulder has 0.006 clearance. Forcing the insert 0.012 down or 0.022 sideways in four directions reaches the receiver. These are internal checks within 002. The insert centre is 0.553 from the 080 axis. Its projected line meets plate material from Z −1.000 to −2.050 and −2.052 to −2.090 before reaching the lever. The candidate remains static and the actual route is unresolved. The model has no working release actuator. The [loose pink setting](LOWER-CAP.md) in 44 is a candidate for the lower balance bearing. Its identity remains unresolved.
- **004** has the crescent, two recessed screw seats and two smaller jewel seats visible in 23–25. Registering by the large stepped openings leaves 4.76 and 3.64 px at the two jewels installed, 12.04 and 8.86 loose. The reverse and the endshake remain uncertain.
- **006 and 019–021**. DTK 21–22 shows a single arm supported by one screw and two projecting feet. A similarity fit to the balance and screw put the two feet 5.69 and 26.29 px away before the [pin and bore correction](BALANCE-FOOT.md). The second error drops to 21.55 px, with mixed results under alternative fits. The datum heights differ. The loose assembly confirms the broad roller table with two red features, four balance arms, inward masses, and spiral inside the rim. The safety relief, pin faces, precise masses, spring section and stud anchorage are inferred. The [upper endstone](BALANCE-CAP.md) now faces the staff through two open steel steps. The 0.019 guard is an estimate. The loose setting in DTK 44 remains unassigned.
- **009–012**. The drum has a pierced clutch leaf with two screws around the small pinion, and a much plainer opposite side in 32. Both sides and the square drive in 33 are represented. The inner hook, spring turns, wall catch and division between lid and floor are reconstruction choices. No photograph here exposes the spring inside the drum.

| Staff        | Lower / upper support | Shared Z lengths | Radial differences |
| ------------ | --------------------- | ---------------- | ------------------ |
| Barrel arbor | 068 / 002             | .106 / .325      | .025 / .025        |
| Center       | 001 / 005             | .197 / .059      | .016 / .018        |
| Third        | 001 / 005             | .169 / .066      | .018 / .018        |
| Fourth       | 001 / 002             | .197 / .261      | .016 / .018        |
| Intermediate | 001 / 003             | .169 / .027      | .018 / .019        |
| Escape       | 001 / 004             | .169 / .032      | .018 / .018        |
| Fork         | 001 / 004             | .169 / .032      | .018 / .018        |
| Balance      | 001 / 006             | 1.087 / .468     | .018 / .019        |

The bearing check requires a circumferential wall, an axial overlap and a positive triangle gap at both supports. Radial differences are vertex radii. The upper intermediate jewel has a short lip around a beveled pivot. Its actual closest distance is 0.02099. The adjacent dark ring lies closer. The tabulated lengths are bounding intervals, not estimates of the length carrying load.

## Further checks and missing geometry

- [Fork and escapement](FORK-AUDIT.md) covers 017–018. The former detached selection rejected every fork triangle. The [new projection](evidence/train_photo.py) also measures the revised waist and the three stones. The tail miss of 10.08–15.00 px on DTK 27 warrants another view before adjusting banking.
- [Dial and exterior](EXTERIOR-AUDIT.md) covers 007–008, 058–060 and 084–096. DTK 42, 43 and 45 resolve a missing minute-wheel bearing. The new fixed post, pierced web, pinion and sleeve leave at least 0.01166 radial margin through a turn. Axial restraint remains approximate.
- [Setting and winding](KEYLESS-AUDIT.md) covers 069–083. The yoke now approaches both groove shoulders. The old translating driver is gone. A forked stop lever pivots beside the stem. The short horn reaches farther than the loose photograph suggests. Its actuation is inferred. The yoke spring now flexes between the toe and a modeled reaction at the plate wall. The load is unknown.
- [Chronograph and recorders](CHRONOGRAPH-AUDIT.md) covers 022–057, 061–068 and 097–102. Two stepped lands now carry projections into the round hole and slot. Both post caps seat against the wider deck without a connecting strip. The post fastenings, [minute pickup attachment](PICKUP-SEAT.md), operating socket, bolt guides and pusher links need further evidence. The loose levers on DTK 3 and 13 cannot all be assigned individually from removal order.

## Reproduction

Use the Python environment for [assembly](evidence/assembly.py) with assertions enabled, SciPy, Pillow and Shapely. Run from the repository root. The dedicated evidence runs are offline and the CI workflows are unchanged.

```sh
yarn moonwatch:build
yarn moonwatch:verify
python scripts/moonwatch/evidence/dial_blade.py
python scripts/moonwatch/evidence/oscillator_fit.py
python scripts/moonwatch/evidence/dial_journals.py
python scripts/moonwatch/evidence/train_sections.py
python scripts/moonwatch/evidence/clutch_profile.py
python scripts/moonwatch/evidence/selector_outline.py
python scripts/moonwatch/evidence/chronograph_fit.py
python scripts/moonwatch/evidence/component_coverage.py --observations /tmp/3861-marks.csv
python scripts/moonwatch/evidence/power_path.py
python scripts/moonwatch/evidence/bridge_landmarks.py
python scripts/moonwatch/evidence/train_fit.py
python scripts/moonwatch/evidence/gears.py
python scripts/moonwatch/evidence/assembly.py
python scripts/moonwatch/evidence/all_pairs.py
python scripts/moonwatch/evidence/axial_stack.py
```

For the supplied print (SHA-256 `3554a311ea27c5f07842bfae4933b792018eafd8caeea9c709f4f84a7e86049e`), extract the embedded JPEGs with Poppler. Object numbers are specific to this print. Other prints can include different ads, resolution or cropping. The source images are not distributed with the model.

```sh
mkdir -p /tmp/dtk
pdfimages -j "$PDF" /tmp/dtk/img
python scripts/moonwatch/evidence/train_fit.py /tmp/dtk
python scripts/moonwatch/evidence/fork_projection.py /tmp/dtk/img-044.jpg /tmp/fork.svg
python scripts/moonwatch/evidence/keyless_registration.py --photos /tmp/dtk
```
