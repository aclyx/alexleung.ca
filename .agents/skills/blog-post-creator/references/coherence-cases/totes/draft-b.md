On my first run at the wash tunnel, I counted 200 totes by hand and got 217 on the display. A photoelectric sensor seems like a simple way to count things, but a single object can interrupt the beam several times.

A common way to deal with this is debouncing. The idea is to give a signal time to settle before accepting another change. Set the delay too short and you can count an object twice. Set it too long and you can miss the next one.

I used a 24-millisecond delay in the controller. On the next run, the display and my hand tally both came to 200. It’s worth checking a counter against a hand tally while you still have the line set up for testing.
