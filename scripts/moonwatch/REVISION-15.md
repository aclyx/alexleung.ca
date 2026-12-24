# Long hands and the minute recorder

Open `/experimental/moonwatch/?view=page&detail=runner` from the local static export. In Power flow, open Elapsed minutes and choose Finger. Pause on a minute step, then choose Look under the runner. Compare Underneath, Runner lifted and Caseback. The lifted view hides the wheel for inspection. It does not pull a part off a running movement. Finish the step or return to the wider trace. The selected hand, clock, crown and chronograph stay in the same state while changing the camera.

The minute recorder takes one step when the finger pushes the transfer wheel. The two fork tips under the finger collar represent an axial spring. Its shape under load and bearing face remain estimates. The separate brake stops the chronograph. Lifting the runner for inspection has no effect on brake engagement.

## Why the tips turn down

[Time and Watches on steel 310.30.42.50.01.004](https://www.timeandwatches.com/2026/07/omega-speedmaster-moonwatch-black-and-white-review.html) describes the curved minute and central seconds tips. [WebChronos, 3861 and predecessor](https://www.webchronos.net/features/66767/2/) shows the change obliquely. No scale or perpendicular profile is supplied. The working approximation begins at 150 dial pixels. It reaches 0.24 model mm on the minute pointer and 0.32 on the central chronograph seconds pointer. The hourly hand, register hands, central seconds tail, hub heights, XY outlines and transmission remain unchanged.

The exporter splits the metal faces, bevels and luminous insert at common stations before changing their heights. The final geometry shares the same angular state in every view. The front diagram is a projection, so those outlines stay unchanged. The small end bevel of the insert remains present.

## Reproduce the checks

Use the project Node and Yarn versions and the setup in [README](README.md). Run these commands in the checkout.

```sh
node scripts/moonwatch/build.mjs
node scripts/moonwatch/verify.mjs
yarn jest --watchman=false --runInBand src/features/moonwatch
yarn build
```

Serve `out` on loopback port 3861. Run the following command with the same URL for chromium-smoke, mobile-chromium-smoke, webkit-smoke and mobile-webkit-smoke.

```sh
PLAYWRIGHT_BASE_URL=http://127.0.0.1:3861 yarn playwright test playwright/tests/smoke/moonwatch.spec.ts --project=chromium-smoke
```

A single bounding box for each hand can mistakenly compare the low end of one pointer to a hub that never reaches that radius. The verifier places each exported triangle's entire height in every 0.04 mm radial band it may touch. The nearest point on its projected box and the farthest vertex give conservative limits. Positive separation in every shared band covers any relative rotation of the three central hands at their assembled heights. The register and dial checks use full axial envelopes. The checks exclude deflection, runout, assembly error and manufacturing tolerances.

The separate validation kit includes tools/blades.py for 884 transverse cuts, tools/hub-depth.cjs for six cameras across 22 poses and tools/uncased-transfer.py for a camera sensitivity check. Keep the previous references intact. Do not promote an internally consistent fit to physical proof.
