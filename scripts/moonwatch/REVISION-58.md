# Revision 58 · Chronograph timing, catch and bridge seat

## Start, Stop and restart

In revision 57 the going train could jump back at Stop if an impulse was already in progress. During a 60× Start the elapsed hour recorder could lead the sweep by 6.67 simulated seconds. The first attempt to index the departing rim modulo its pitch passed a clearance check but moved the visible eccentric web by about two degrees in one sample. That attempt was discarded.

The upper pusher still starts a visible 200 ms stroke. The model now finds the point at which the two tooth-tip circles first meet on the inward swing. This is 54.504% of the stroke, about 109 ms on Start or 91 ms after a Stop press. The clock splits a frame at this point, including after a queued press. The fourth wheel keeps turning. The sweep and its minute finger receive the actual transmitted travel, including any fraction of an impulse. The independent barrel branch uses that interval for the hour recorder and its work budget. Registration of the teeth happens gradually during approach.

A Stop can count another beat at 1×, 5.5 simulated seconds at 60× or 82 at 900× while the arm is still moving. The film does not establish a delay of this length on a real watch. At the crossing the closest sampled tooth faces are still about 0.017 mm apart. First load, brake force and the relative release of the hour lock are unresolved.

## What holds the catch

The [service photographs](https://ameblo.jp/t-watch-blog/entry-12959707282.html) show the nearby screw remaining with the train bridge. Previously the head was 0.257 model mm above the striped face. It now clears the plate by 0.005, with a shank extending into a blind seat. The two assembled images favor keeping the existing axis. Lowering the head slightly worsens the two camera residuals. The bore, depth and purpose remain uncertain.

The interactive viewer joins the moving strip continuously to the return. Its first 1.5 model mm bend, leaving a straight section at the pin. The free end moves to maintain length. The mesh file uses the original rigid leg for contact tests. The deformed ribbon has a separate sweep. The flex span and stiffness are unmeasured.

## Sources that changed the interpretation

In the [operating film](https://www.youtube.com/watch?v=j0BzS9nggaw&t=240s) movement beside the pawl begins between 240.17 and 240.21 s. The driving face is obscured. The [loose strip](https://www.bilibili.com/video/BV1dUZ4B2EYr/?t=271) can reach the hour hammer heel or folded slide in projection. It misses the long arm across 144 fits. The final 0.09 rad of hammer withdrawal and 0.572 model mm of slide return still need a force path.

The [second winding-side view](https://www.bilibili.com/video/BV1dUZ4B2EYr/?t=273) favors the retained openings when the perimeter constrains the fit. The provisional 42 teeth, click motion, hub and step depth need a closer view. Two film markers correspond more closely to the switch tail and the intermediate support. The marker on the open bevel remains unresolved. Preserve the 288 historical comparisons unchanged.

## Regression

The corrected timing passed 141 cases and 72,375 samples. A deliberate half-tooth shift failed the contact test. The false seating counter in the first report was corrected against the raw triangle results. The 2,867 zero gaps all lay at the seated minute hammer. The 257-step wire sweep kept the four join corners within 0.00000012 model mm of the bend. These are numerical tests of the illustration. They do not measure manufacturing tolerances.
