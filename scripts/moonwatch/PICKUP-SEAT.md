# Minute pickup beneath the chronograph runner

## What the teardown resolves

[DTK 18](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/36/bd/j/o1080086415760513397.jpg) shows the runner and transfer installed. The edge under the central cam is only a candidate for the pickup. [DTK 19](https://stat.ameba.jp/user_images/20260314/20/t-watch-blog/76/02/j/o1080060715760513400.jpg) shows the thin rim, stepped central assembly and long shaft obliquely. The [remaining friction spring](REVISION-57.md) has two tips at that axis. The views do not resolve the underside attachment, the contact faces or how the minute pickup gives on reset. Part 035 remains a functional approximation.

## Model change

In the model the fork under the runner steadies the rotating assembly. The finger collar intervenes between the fork and the runner backing. Its upper face had nearly five times the clearance of its lower face. To represent that axial load path consistently, both interfaces now use the same small separation as the existing spring guard. This closes 0.011 model mm of excess space without adding hardware. The clearance is a numerical convention. Actual preload, friction, axial play and torque transmission remain unknown.

| Height or clearance in model mm | Before | After |
| ------------------------------- | -----: | ----: |
| Spring tips                     |  2.257 | 2.257 |
| Collar bottom                   |  2.260 | 2.260 |
| Collar top                      |  2.460 | 2.471 |
| Runner backing underside        |  2.474 | 2.474 |
| Spring to collar                |  0.003 | 0.003 |
| Collar to backing               |  0.014 | 0.003 |

The existing bar, nose, staff, pivots, minute ratios and motion stay unchanged. The brief recoil during forward drive and the modeled radial retreat during reset are different actions. During recoil the nose backs off the incoming tooth while the counter holds its position. During reset the entire pickup can move inward by up to 0.019 as the two hearts return independently. These motions remain inferred.

## Checks

Run from the repository root in the assembly evidence environment.

```sh
python scripts/moonwatch/evidence/pickup_seat.py
python scripts/moonwatch/evidence/pickup.py > /tmp/pickup.csv
```

- [The seat check](evidence/pickup_seat.py) resolves the backing, staff, fork, collar, bar and transfer teeth separately. At full radial travel, 181 directions keep 0.003 to each axial face and at least 0.00403 to the stationary staff sample. Accounting for the largest chord across the bore gives a conservative 0.00397 radial lower bound at any orientation. Moving the collar axially by 0.004 in either direction hits a face. Moving it radially by 0.030 hits the staff. Passing the previous GLB as an argument fails the upper clearance check.
- On seven loaded beats the nose backs away, the transfer, counter and jumper hold, and the counter resumes advancing. Adding 0.002 radians of forward travel against each held tooth causes interference. Five resets span both sides of the minute return boundary. All 1,005 poses clear. Suppressing radial retreat at the 31 poses exceeding 0.018 causes interference in every case.
- [The longer stroke sweep](evidence/pickup.py) checks 330 resets plus a natural crossing. The 1,772 loaded samples give 0.000259–0.000537 mm tip clearance. These near-zero distances are mesh measurements. The generic assembly and all-pairs checks no longer exempt the runner and finger from collision failures.
