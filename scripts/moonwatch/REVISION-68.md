# Revision 68 · Reset at zero

Press Reset when the chronograph is stopped or already at zero. At zero, the lower pusher and stem move the retaining bolt. The deeper stroke presses the hour hammer against its heart again. The rear hammer stays down, the brake stays clear and all three chronograph hands stay at zero. The transfer wheel keeps its index. One more press can wait for the cap to return.

The [3861 manual, page 3](https://media.omegawatches.com/documents/manuals/31030425001002_User_Manual_EN.pdf#page=3) restricts reset to a stopped chronograph. [A watchmaker’s demonstration](https://omegaforums.net/threads/speedmaster-861-chronograph-wont-reset.172566/) describes the separate deeper stroke for the hour recorder. The model estimates the linkage travel during a repeat press.

## Real-time stroke

In the [3861 caseback footage](https://www.youtube.com/watch?v=j0BzS9nggaw&t=246s) the rear hammer changes by about 14° and the visible sector of the central chronograph wheel changes from stopped to zero between samples requested at 246.26 and 246.30 seconds. Those seeks are 40 ms apart. [Checking the displayed frames](REVISION-70.md) reveals an intervening frame and a 67 ms span between the two clear poses. The lower cap is outside the crop.

At 1× the simulated rear hammer starts to fall after 40 ms and seats at 72 ms. The hour hammer reaches the heart’s zero position at 112 ms. The cap starts back at 140 ms and returns fully at 240 ms. These times illustrate the sequence. The previous model spread the rear drop over 284 ms. The 0.1× setting slows the stroke and the separate inspection slider still follows the same geometric path.

## Checks

Run the movement unit tests and browser checks, then replay both hammer support cases and the minute pickup. Check the zero position before the first start, after a stop, after a half turn of the transfer wheel, and while the upper button is still returning.

```sh
node scripts/moonwatch/evidence/retrigger.mjs
python3 scripts/moonwatch/evidence/hammer_support.py
python3 scripts/moonwatch/evidence/hammer_support.py --overlap
python3 scripts/moonwatch/evidence/pickup.py
```
