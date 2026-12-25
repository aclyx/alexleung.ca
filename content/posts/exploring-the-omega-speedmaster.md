---
title: "Exploring the Omega Speedmaster"
date: "2026-12-25"
excerpt: "The Speedmaster is my first mechanical watch. I built a 3D model of its movement to see what happens when I wind it and how the chronograph hands find their way back to zero."
coverImage: "/assets/blog/exploring-the-omega-speedmaster/cover.webp"
coverAlt: "The 3D model of the Omega Speedmaster, with the black dial and three white subdials on the left and the calibre 3861 movement on the right."
tags:
  - "Lifestyle"
draft: false
---

I’ve worn a Fitbit, an Apple Watch, and a Garmin over the years, so I’m used to having something rugged and geared toward fitness on my wrist. For a while, though, I’d wanted something a little nicer for everyday wear, just to tell me the time. I figured I could keep using my other watches to track my workouts and sleep.

I originally had my eye on a Rolex, but it looked like I’d have a long wait. That gave me time to look at other watches and read up on the different kinds of movements and complications. Watchmakers call anything a watch does beyond telling the time a _complication_. Even displaying the date counts.

I settled on an Omega Speedmaster Professional for my first mechanical watch. It has a built-in stopwatch, or chronograph. On my Apple Watch, the stopwatch is an app. On the Speedmaster, it takes a whole set of gears, levers, and springs to do the same thing.

The Speedmaster got its nickname, the Moonwatch, from the Apollo missions. NASA issued one to each member of the Apollo 11 crew. [Buzz Aldrin wore his on the Moon](https://www.swatchgroup.com/en/services/archive/2009/omega-speedmaster-professional-moonwatch), while Neil Armstrong left his in the lunar module as a backup for a faulty timer.

On Apollo 13, the crew relied on the chronograph to make a course correction on the way home. They’d shut down the lunar module’s clocks to conserve power after an oxygen tank exploded. Now they needed to fire its descent engine for [14 seconds](https://www.nasa.gov/wp-content/uploads/static/history/SP-4029/Apollo_13g_Transearth_Phase.htm) to adjust the angle at which they’d reenter Earth’s atmosphere. While Jim Lovell kept the spacecraft aligned, [Jack Swigert timed the burn on his Speedmaster](https://timeandtidewatches.com/time-celebrated-omega-speedmaster-houston-texas/).

One of the things I’ve come to enjoy about my own Speedmaster is winding it by hand. An automatic watch winds itself as you move your wrist. To wind mine, I turn the crown, the little knob between the two chronograph buttons.

It’ll run for about 50 hours on a full wind, so I could skip a day. I like the daily ritual, though.

## The calibre 3861 movement

A lot of my interest in the movement comes from my engineering background. Once I’ve wound the watch, for instance, what keeps the spring from unwinding all at once?

To see how the parts work together, I used Astra 6.3 to help me build an [interactive 3D model of the Speedmaster](/experimental/moonwatch/). The clips below are from the model, which lets me take the movement apart while it’s running.

The mainspring is a long, thin strip of steel coiled inside a drum called the barrel. When you [wind the watch](/experimental/moonwatch/?detail=mainspring), the inner end of the spring wraps around a shaft. As the spring unwinds, the outer end turns the barrel. Teeth around the rim drive a series of gears called the gear train.

[![The coils of the mainspring tighten around the shaft as the watch winds.](/assets/blog/exploring-the-omega-speedmaster/winding.webp)](/assets/video/moonwatch-winding.mp4)

At the other end of the gear train, a mechanism called the escapement holds the gears still between beats. That’s what keeps the mainspring from unwinding all at once.

A wheel called the balance swings back and forth on a fine spring. Each time the balance swings through the center, it unlocks the escapement just long enough for the gears to advance a little. In the process, the escapement gives the balance a push to keep it going.

I’ve slowed the balance and [escapement](/experimental/moonwatch/?detail=escapement) down to a tenth of their normal speed here. Watch the green wheel on the right take one step for each swing of the balance on the left.

[![The balance wheel swings back and forth as the escapement releases the green wheel one step at a time, shown at one-tenth speed.](/assets/blog/exploring-the-omega-speedmaster/beat.webp)](/assets/video/moonwatch-beat.mp4)

At normal speed, the balance in the calibre 3861 makes three full trips back and forth every second. That gives you six beats per second. You can see them in the little steps the seconds hand takes on the subdial at nine o’clock.

The long seconds hand in the middle of the watch belongs to the chronograph. Pressing the top button engages a clutch that connects it to the same gear train. Press it again and the long hand stops while the little one keeps going.

How does the long hand find its way back to zero from wherever it happens to stop?

In this clip, the chronograph has stopped at 3 hours, 8 minutes, and 18 seconds. The two gold pieces are heart-shaped cams. One turns with the chronograph’s minute hand and the other with its seconds hand. Watch where the two white dots end up as the hands reset in slow motion.

[![A forked hammer turns the minute and seconds cams until the white dots on both point straight up.](/assets/blog/exploring-the-omega-speedmaster/reset.webp)](/assets/video/moonwatch-reset.mp4)

Pressing the lower button releases a forked hammer. Each tip pushes against the curved side of a cam, turning it until the tip rests against the flat spot. With both dots pointing straight up, the two hands are back at zero. A [separate hammer under the dial](/experimental/moonwatch/?detail=hearts&side=hours) resets the hour counter.

## Building the interactive model

One of the harder parts of building the model from photos and videos was figuring out which pieces actually touched. In a photo taken straight on, two gears can look like they mesh even if one sits above the other.

In an early version of the [exploded view](/experimental/moonwatch/?detail=layers&layer=all), I’d put some wheels on the wrong side of their supports. [Photos of a 3861 being serviced](https://ameblo.jp/t-watch-blog/entry-12959707282.html) let me see what stayed in place as the watchmaker took each support off. I traced the shafts through their bearings to figure out which pieces belonged together.

![The model with the layers of the watch separated, from the case back at the upper left to the dial and crystal at the lower right.](/assets/blog/exploring-the-omega-speedmaster/assembly.webp)

I had to estimate some of the clearances because the gaps were too small to see in photos. For the escapement, I borrowed a test from [Omega’s service instructions for earlier movements](https://www.cousinsuk.com/PDF/categories/8649_WI_54_E.CHECKING%20THE%20CO-AXIAL%20ESCAPEMENT%20FUNCTIONSpdf.pdf). I checked each tooth on the green wheel to see if it touched the jewel that was supposed to hold the wheel still between beats.

In my model, the tooth stopped just short of the jewel. When I closed the gap, the tooth jammed as the jewel moved out of the way. I had to let the wheel back up ever so slightly for the tooth to clear.

For the chronograph, I went through [a video of the back of the watch](https://www.youtube.com/watch?v=j0BzS9nggaw&t=241s) frame by frame. An edge I’d drawn as part of the hammer stayed put when the hammer moved, so I [redrew the fork](/experimental/moonwatch/notes/).

I’d also made the reset too slow. In [a recording of the dial](https://www.youtube.com/watch?v=UFBDXrpmQWQ&t=667s), the long hand was at about 55½ seconds in one frame. In the next frame, 33 milliseconds later, it was back at zero.

I sped up the reset in the simulation, though the timing of the hammer is still an estimate. With the [reset slider](/experimental/moonwatch/?detail=hearts), I can stop the hammer just as it touches one of the cams.

![My Omega Speedmaster on my wrist, with luminous hands and three white subdials against the black dial.](/assets/blog/exploring-the-omega-speedmaster/wrist.webp)

I enjoy winding my watch a little more now that I’ve built the model. When I turn the crown each day, I can picture one end of the mainspring winding tighter while the other keeps the little seconds hand moving.
