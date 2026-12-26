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

I originally had my eye on a Rolex, but it looked like I’d have a long wait. That gave me some time to look at other watches and read up on the different kinds of movements and complications. Watchmakers call anything a watch does beyond telling the time a _complication_. Even displaying the date counts.

I ended up getting an Omega Speedmaster Professional as my first mechanical watch. It has a built-in stopwatch, or chronograph. On my Apple Watch, the stopwatch is an app. On the Speedmaster, it takes a whole set of gears, levers, and springs to do the same thing.

I also liked the history behind the watch. On Apollo 11, the Speedmaster became the [first watch worn on the Moon](https://www.swatchgroup.com/en/services/archive/2009/omega-speedmaster-professional-moonwatch). That’s how it got the nickname Moonwatch.

It came in handy on Apollo 13, too. The crew needed to make a course correction on the way home after an oxygen tank exploded. As Jim Lovell later recalled, he’d asked Jack Swigert to [use a Speedmaster](https://timeandtidewatches.com/time-celebrated-omega-speedmaster-houston-texas/) to time the [14-second engine burn](https://www.nasa.gov/wp-content/uploads/static/history/SP-4029/Apollo_13g_Transearth_Phase.htm).

One of the things I’ve come to enjoy about my own Speedmaster is winding it by hand. An automatic watch winds itself as you move your wrist. To wind mine, I turn the crown, the little knob between the two chronograph buttons.

It’ll run for about 50 hours on a full wind, so I could skip a day. I like the daily ritual, though.

## The calibre 3861 movement

Given my engineering background, I was curious about how the movement worked. Once I’ve wound the watch, for instance, what keeps the spring from unwinding all at once?

I used Astra 6.3 to help me build an [interactive 3D model of the Speedmaster](/experimental/moonwatch/) so I could take the movement apart while it’s running. The clips below are from that model.

The spring I’m winding is the mainspring. It’s a long, thin strip of steel coiled inside a little drum called the barrel.

When I [wind the watch](/experimental/moonwatch/?detail=mainspring), a shaft turns and the inner end of the spring wraps around it. As the spring unwinds, the shaft stays put. It’s the outer end of the spring that turns the barrel. The teeth around the rim drive a series of gears called the gear train.

[![The shaft turns to wind the mainspring. As the spring unwinds, the shaft stays still and the barrel turns.](/assets/blog/exploring-the-omega-speedmaster/winding.webp)](/assets/video/moonwatch-winding.mp4)

At the other end of the gear train, a mechanism called the escapement holds the gears still between beats. That’s what keeps the mainspring from unwinding all at once.

A wheel called the balance swings back and forth on a fine spring. Each time it swings through the center, it unlocks the escapement just long enough for the gears to advance a little. In return, the escapement gives the balance a push to keep it going.

I’ve slowed the balance and [escapement](/experimental/moonwatch/?detail=escapement) down to a tenth of their normal speed here. Watch how the green wheel on the right advances one step for each swing of the balance on the left.

[![The balance wheel swings back and forth as the escapement releases the green wheel one step at a time, shown at one-tenth speed.](/assets/blog/exploring-the-omega-speedmaster/beat.webp)](/assets/video/moonwatch-beat.mp4)

At normal speed, the balance in my Speedmaster makes three full trips back and forth every second. That works out to six beats per second. If you look closely at the little seconds hand on the subdial at nine o’clock, you can see it take those six steps.

The long seconds hand in the middle of the watch belongs to the chronograph. Pressing the top button engages a clutch that connects it to the same gear train. Press it again and the long hand stops while the little one keeps going.

What I found clever was how the long hand gets back to zero no matter where I’ve stopped it.

The two gold pieces in this clip are heart-shaped cams. One turns with the chronograph’s minute hand and the other with its seconds hand. Keep an eye on the two white dots as the hands reset in slow motion.

[![A forked hammer turns the minute and seconds cams until the white dots on both point straight up.](/assets/blog/exploring-the-omega-speedmaster/reset.webp)](/assets/video/moonwatch-reset.mp4)

When I press the lower button, it releases a forked hammer. Each tip pushes against the curved side of a cam, turning it until the tip rests against the flat spot.

Both white dots now point straight up, and the hands are back at zero. A [separate hammer under the dial](/experimental/moonwatch/?detail=hearts&side=hours) resets the hour counter.

## Building the interactive model

One of the harder parts of building the model from photos and videos was figuring out which pieces actually touched. In a photo taken straight on, two gears can look like they mesh even if one sits above the other.

In an early version of the [exploded view](/experimental/moonwatch/?detail=layers&layer=all), I’d put some of the wheels on the wrong side of their supports.

I found a series of [photos of a 3861 being serviced](https://ameblo.jp/t-watch-blog/entry-12959707282.html). As the watchmaker took each support off, I could see which wheels stayed in place. I traced the shafts through their bearings to figure out which pieces belonged together.

![The model with the layers of the watch separated, from the case back at the upper left to the dial and crystal at the lower right.](/assets/blog/exploring-the-omega-speedmaster/assembly.webp)

Some of the clearances were too small to make out in the photos, so I had to estimate them.

For the escapement, I borrowed a test from [Omega’s service instructions for earlier movements](https://www.cousinsuk.com/PDF/categories/8649_WI_54_E.CHECKING%20THE%20CO-AXIAL%20ESCAPEMENT%20FUNCTIONSpdf.pdf). I checked each tooth on that green wheel to see if it touched the jewel that was supposed to hold the wheel still between beats.

In my model, the tooth stopped just short of the jewel. I closed the gap, but then the tooth jammed as the jewel moved out of the way. I had to let the wheel back up ever so slightly for the tooth to clear.

For the chronograph, I went through [a video of the back of the watch](https://www.youtube.com/watch?v=j0BzS9nggaw&t=241s) frame by frame. An edge I’d drawn as part of the hammer stayed put when the hammer moved, so I [redrew the fork](/experimental/moonwatch/notes/).

I also had to speed up the reset. In [this video of the dial](https://www.youtube.com/watch?v=UFBDXrpmQWQ&t=667s), the long hand is at about 55½ seconds in one frame and back at zero in the next. In the model, I can use the [reset slider](/experimental/moonwatch/?detail=hearts) to stop the hammer just as it touches one of the cams.

![My Omega Speedmaster on my wrist, with luminous hands and three white subdials against the black dial.](/assets/blog/exploring-the-omega-speedmaster/wrist.webp)

I enjoy winding my watch a little more now that I’ve built the model. When I turn the crown each day, I can picture one end of the mainspring winding tighter while the other keeps the little seconds hand moving.
